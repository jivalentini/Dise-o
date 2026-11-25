from tests.conftest import login_candidato


def test_consultor_usuario_en_minusculas_se_pasa_a_mayusculas(cliente):
    r = cliente.post("/api/auth/consultor", json={"usuario": "consultor", "contrasena": "consultor123"})
    assert r.status_code == 200
    assert r.json()["nombre"] == "CONSULTOR"


def test_consultor_invalido_5A(cliente):
    r = cliente.post("/api/auth/consultor", json={"usuario": "CONSULTOR", "contrasena": "mal"})
    assert r.status_code == 401
    assert r.json()["mensaje"] == "El usuario o la contraseña no son válidos"


def test_candidato_clave_invalida_3A21(cliente):
    r = login_candidato(cliente, "30111222", "XXXX0000")
    assert r.status_code == 401
    assert "no existe un cuestionario" in r.json()["mensaje"]


def test_candidato_sin_permiso_de_consultor(cliente):
    token = login_candidato(cliente, "30111222", "DEMO2026").json()["token"]
    r = cliente.get("/api/competencias", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403
