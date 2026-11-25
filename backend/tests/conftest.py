"""Las pruebas usan una base SQLite temporal (no requieren PostgreSQL)."""
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
_tmp = Path(tempfile.mkdtemp()) / "pruebas.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}"
os.environ["LDAP_MODO"] = "mock"
os.environ["CARGAR_DATOS_EJEMPLO"] = "true"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def cliente():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def consultor(cliente):
    r = cliente.post("/api/auth/consultor", json={"usuario": "consultor", "contrasena": "consultor123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def login_candidato(cliente, dni, clave):
    return cliente.post("/api/auth/candidato", json={"tipo_documento": "DNI", "nro_documento": dni, "clave": clave})
