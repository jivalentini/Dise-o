from datetime import datetime, timedelta

from app.database import SessionLocal
from app.entidades.modelos import Candidato, Cuestionario, EstadoCuestionario, RespuestaCandidato
from tests.conftest import login_candidato


def _h(cliente, dni, clave):
    r = login_candidato(cliente, dni, clave)
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_flujo_completo_hasta_estado_completo(cliente):
    h = _h(cliente, "30111222", "DEMO2026")
    estado = cliente.get("/api/cuestionario", headers=h).json()
    assert estado["paso"] == "INSTRUCCIONES" and estado["instrucciones"]

    bloque = cliente.post("/api/cuestionario/iniciar", headers=h).json()
    # PM-02: 3 competencias; 2 preguntas por cada factor con >= 2 preguntas -> 7 factores = 14 preguntas
    assert bloque["nro_bloque"] == 1 and bloque["total_bloques"] == 4

    # 6.A: no respondió todas
    r = cliente.post("/api/cuestionario/bloques", json={"nro_bloque": 1, "respuestas": []}, headers=h)
    assert r.status_code == 422 and r.json()["codigo"] == "PreguntasSinResponder"

    # 1.C: si sale y vuelve, se posiciona en el bloque pendiente
    h = _h(cliente, "30111222", "DEMO2026")
    estado = cliente.get("/api/cuestionario", headers=h).json()
    assert estado["paso"] == "BLOQUE" and estado["bloque"]["nro_bloque"] == 1

    db = SessionLocal()
    while True:
        resp = []
        for p in bloque["preguntas"]:
            r = db.get(RespuestaCandidato, p["respuesta_id"])
            mejor = max(r.pregunta.ponderaciones, key=lambda x: x.ponderacion)
            resp.append({"respuesta_id": p["respuesta_id"], "item_opcion_id": mejor.item_opcion_id})
        r = cliente.post("/api/cuestionario/bloques", json={"nro_bloque": bloque["nro_bloque"], "respuestas": resp}, headers=h).json()
        if r["completo"]:
            break
        bloque = r["siguiente_bloque"]
    db.close()

    db = SessionLocal()
    cand = db.query(Candidato).filter_by(nro_documento="30111222").one()
    q = db.query(Cuestionario).filter_by(candidato_id=cand.id).one()
    assert q.estado == EstadoCuestionario.COMPLETO and q.fecha_fin is not None
    # Obs. (3): factor = suma de ponderaciones elegidas / 2 ; competencia = promedio de factores
    esperado_factor = {}
    for b in q.bloques:
        for r in b.respuestas:
            pond = next(p.ponderacion for p in r.pregunta.ponderaciones if p.item_opcion_id == r.item_opcion_id)
            esperado_factor[r.pregunta.factor_id] = esperado_factor.get(r.pregunta.factor_id, 0) + pond / 2
    assert {p.factor_id: p.puntaje for p in q.puntajes_factor} == esperado_factor
    assert len(q.puntajes_competencia) == 3
    for pc in q.puntajes_competencia:
        valores = [p.puntaje for p in q.puntajes_factor if p.factor.competencia_id == pc.competencia_id]
        assert pc.puntaje == round(sum(valores) / len(valores), 2)
    db.close()
    # ya no puede volver a ingresar
    assert login_candidato(cliente, "30111222", "DEMO2026").status_code == 401


def test_1A_tiempo_maximo_superado(cliente):
    h = _h(cliente, "30222333", "PROC2026")
    db = SessionLocal()
    cand = db.query(Candidato).filter_by(nro_documento="30222333").one()
    q = db.query(Cuestionario).filter_by(candidato_id=cand.id, estado=EstadoCuestionario.EN_PROCESO).one()
    q.fecha_inicio = datetime.now() - timedelta(hours=5)
    db.commit()
    db.close()
    r = cliente.get("/api/cuestionario", headers=h)
    assert r.status_code == 409 and r.json()["codigo"] == "TiempoMaximoSuperado"
    db = SessionLocal()
    assert db.get(Cuestionario, q.id).estado == EstadoCuestionario.INCOMPLETO
    db.close()


def test_1B_tiempo_activo_superado(cliente):
    db = SessionLocal()
    cand = db.query(Candidato).filter_by(nro_documento="37999000").one()
    q = db.query(Cuestionario).filter_by(candidato_id=cand.id, estado=EstadoCuestionario.ACTIVO).one()
    clave = q.clave_ingreso
    q.fecha_creacion = datetime.now() - timedelta(days=10)
    db.commit()
    db.close()
    h = _h(cliente, "37999000", clave)
    r = cliente.get("/api/cuestionario", headers=h)
    assert r.status_code == 409 and r.json()["codigo"] == "TiempoActivoSuperado"
    db = SessionLocal()
    assert db.get(Cuestionario, q.id).estado == EstadoCuestionario.SIN_CONTESTAR
    db.close()
