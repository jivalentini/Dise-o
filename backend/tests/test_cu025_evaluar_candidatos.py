import re

from tests.conftest import login_candidato


def _puesto(cliente, h, codigo):
    return next(p for p in cliente.get("/api/puestos", params={"codigo": codigo}, headers=h).json() if p["codigo"] == codigo)


def test_6A_candidatos_con_cuestionario_activo(cliente, consultor):
    gomez = cliente.get("/api/candidatos", params={"apellido": "gómez"}, headers=consultor).json()[0]
    r = cliente.post("/api/evaluaciones/verificar-candidatos", json={"candidato_ids": [gomez["id"]]}, headers=consultor)
    assert [c["apellido"] for c in r.json()] == ["GÓMEZ"]


def test_4A_sin_candidatos(cliente, consultor):
    r = cliente.post("/api/evaluaciones/verificar-candidatos", json={"candidato_ids": []}, headers=consultor)
    assert r.status_code == 400 and r.json()["codigo"] == "SinCandidatos"


def test_9A_competencias_no_evaluables(cliente, consultor):
    pm01 = _puesto(cliente, consultor, "PM-01")
    r = cliente.get(f"/api/puestos/{pm01['id']}/competencias-no-evaluables", headers=consultor)
    assert [c["nombre"] for c in r.json()] == ["LIDERAZGO"]


def test_crear_evaluacion_genera_cuestionarios_activos_con_clave(cliente, consultor):
    qa = _puesto(cliente, consultor, "QA-01")
    ruiz = cliente.get("/api/candidatos", params={"apellido": "ruiz"}, headers=consultor).json()[0]
    r = cliente.post("/api/evaluaciones", json={"puesto_id": qa["id"], "candidato_ids": [ruiz["id"]]}, headers=consultor)
    assert r.status_code == 201, r.text
    clave = r.json()["claves"][0]["clave"]
    assert re.fullmatch(r"[A-Z0-9]{8}", clave) and re.search(r"\d", clave) and re.search(r"[A-Z]", clave)
    # el candidato ya no puede evaluarse nuevamente
    r2 = cliente.post("/api/evaluaciones", json={"puesto_id": qa["id"], "candidato_ids": [ruiz["id"]]}, headers=consultor)
    assert r2.status_code == 400 and r2.json()["codigo"] == "CandidatosConCuestionarioActivo"
    # y puede ingresar con su clave
    assert login_candidato(cliente, ruiz["nro_documento"], clave).status_code == 200


def test_10A_sin_puesto(cliente, consultor):
    r = cliente.post("/api/evaluaciones", json={"puesto_id": None, "candidato_ids": [1]}, headers=consultor)
    assert r.status_code in (400, 422)
