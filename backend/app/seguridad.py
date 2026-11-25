"""Token de sesión (PyJWT) y dependencias de autorización por perfil."""
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.config import get_settings

PERFIL_CONSULTOR = "CONSULTOR"
PERFIL_CANDIDATO = "CANDIDATO"

_bearer = HTTPBearer(auto_error=False)


class UsuarioSesion(BaseModel):
    sub: str  # usuario LDAP (consultor) o id de candidato
    perfil: str
    cuestionario_id: int | None = None


def crear_token(sub: str, perfil: str, cuestionario_id: int | None = None) -> str:
    s = get_settings()
    payload = {
        "sub": sub,
        "perfil": perfil,
        "cuestionario_id": cuestionario_id,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=s.jwt_minutos_expiracion),
    }
    return jwt.encode(payload, s.jwt_secret, algorithm=s.jwt_algoritmo)


def _usuario_actual(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> UsuarioSesion:
    if cred is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, {"codigo": "SinSesion", "mensaje": "Debe iniciar sesión."})
    s = get_settings()
    try:
        datos = jwt.decode(cred.credentials, s.jwt_secret, algorithms=[s.jwt_algoritmo])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, {"codigo": "SesionInvalida", "mensaje": "La sesión expiró o es inválida."})
    return UsuarioSesion(**datos)


def consultor_actual(u: UsuarioSesion = Depends(_usuario_actual)) -> UsuarioSesion:
    if u.perfil != PERFIL_CONSULTOR:
        raise HTTPException(status.HTTP_403_FORBIDDEN, {"codigo": "SinPermiso", "mensaje": "Opción habilitada sólo para consultores."})
    return u


def candidato_actual(u: UsuarioSesion = Depends(_usuario_actual)) -> UsuarioSesion:
    if u.perfil != PERFIL_CANDIDATO:
        raise HTTPException(status.HTTP_403_FORBIDDEN, {"codigo": "SinPermiso", "mensaje": "Opción habilitada sólo para candidatos."})
    return u
