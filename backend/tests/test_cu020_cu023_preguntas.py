def _ids(cliente, h):
    comp = next(c for c in cliente.get("/api/competencias", headers=h).json() if c["nombre"] == "PROGRAMACIÓN BACKEND")
    factor = cliente.get(f"/api/competencias/{comp['id']}/factores", headers=h).json()[0]
    opcion = next(o for o in cliente.get("/api/opciones-respuesta", headers=h).json() if o["nombre"] == "VERDADERO / FALSO")
    return comp, factor, opcion


def test_cu020_sin_criterios_da_error(cliente, consultor):
    r = cliente.get("/api/preguntas", headers=consultor)
    assert r.status_code == 400 and r.json()["codigo"] == "CriteriosVacios"


def test_cu020_busqueda_contiene(cliente, consultor):
    r = cliente.get("/api/preguntas", params={"nombre": "acid"}, headers=consultor)
    assert r.status_code == 200
    filas = r.json()
    assert len(filas) == 1 and filas[0]["factor"] == "BASES DE DATOS"


def test_cu021_omisiones_se_informan_todas(cliente, consultor):
    r = cliente.post("/api/preguntas", json={}, headers=consultor)
    assert r.status_code == 400
    assert r.json()["detalles"] == ["Competencia", "Factor", "Nombre de pregunta", "Pregunta", "Respuesta"]


def test_cu021_ponderaciones_deben_sumar_10(cliente, consultor):
    comp, factor, opcion = _ids(cliente, consultor)
    datos = {
        "competencia_id": comp["id"], "factor_id": factor["id"], "nombre": "nueva", "texto": "¿texto nuevo?",
        "opcion_respuesta_id": opcion["id"],
        "ponderaciones": [{"item_opcion_id": i["id"], "ponderacion": 3} for i in opcion["items"]],
    }
    r = cliente.post("/api/preguntas", json=datos, headers=consultor)
    assert r.status_code == 400 and r.json()["codigo"] == "PonderacionInvalida"


def test_cu021_alta_ok_y_duplicada(cliente, consultor):
    comp, factor, opcion = _ids(cliente, consultor)
    datos = {
        "competencia_id": comp["id"], "factor_id": factor["id"], "nombre": "claves foráneas", "texto": "¿una FK referencia a una PK?",
        "opcion_respuesta_id": opcion["id"],
        "ponderaciones": [{"item_opcion_id": i["id"], "ponderacion": 10 if i["orden"] == 1 else 0} for i in opcion["items"]],
    }
    r = cliente.post("/api/preguntas", json=datos, headers=consultor)
    assert r.status_code == 201, r.text
    assert r.json()["nombre"] == "CLAVES FORÁNEAS"  # mayúsculas
    r2 = cliente.post("/api/preguntas", json=datos, headers=consultor)
    assert r2.status_code == 400 and r2.json()["codigo"] == "PreguntaExistente"
    assert r2.json()["detalles"] == ["Nombre de la pregunta", "Pregunta"]


def test_cu023_baja_logica_y_auditoria(cliente, consultor):
    from app.database import SessionLocal
    from app.entidades.modelos import Pregunta, RegistroAuditoria

    fila = cliente.get("/api/preguntas", params={"nombre": "claves foráneas"}, headers=consultor).json()[0]
    r = cliente.delete(f"/api/preguntas/{fila['id']}", headers=consultor)
    assert r.status_code == 200
    assert "han sido eliminados del sistema" in r.json()["mensaje"]
    assert cliente.get("/api/preguntas", params={"nombre": "claves foráneas"}, headers=consultor).json() == []
    db = SessionLocal()
    assert db.get(Pregunta, fila["id"]).activa is False  # el registro sigue existiendo
    reg = db.query(RegistroAuditoria).filter_by(entidad_id=fila["id"], accion="BAJA_PREGUNTA").one()
    assert reg.usuario == "CONSULTOR" and reg.fecha_hora is not None
    db.close()
