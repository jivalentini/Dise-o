"""Punto de entrada del backend (FastAPI + Uvicorn).

Arquitectura en capas (diagrama de despliegue, etapa 6):
  interfaz/  -> controladores REST (capa de interfaz)
  gestores/  -> lógica de negocio (Gestores de los diagramas de secuencia)
  dao/       -> acceso a datos (DAOs)
  entidades/ -> clases del dominio mapeadas con SQLAlchemy
  dto/       -> objetos de transferencia entre capas
  infraestructura/ -> clientes de sistemas externos (LDAP, IA, Candidatos, Impresora)
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import crear_tablas
from app.gestores.errores import ErrorNegocio
from app.interfaz import autenticacion, cuestionario, evaluar_candidatos, orden_merito, preguntas


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    crear_tablas()
    if get_settings().cargar_datos_ejemplo:
        from app.seed import cargar_datos_ejemplo

        cargar_datos_ejemplo()
    yield


app = FastAPI(
    title="Capit@l Humano - Gestión de Evaluaciones de Perfiles",
    description="TP Diseño de Sistemas de Información 2026 - UTN FRSF. CU 020, 021, 022, 023, 025, 026 y 028.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().cors_origenes.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ErrorNegocio)
async def manejar_error_negocio(_: Request, exc: ErrorNegocio):
    return JSONResponse(status_code=exc.status, content={"codigo": exc.codigo, "mensaje": exc.mensaje, "detalles": exc.detalles})


@app.exception_handler(HTTPException)
async def manejar_http(_: Request, exc: HTTPException):
    contenido = exc.detail if isinstance(exc.detail, dict) else {"codigo": "Error", "mensaje": str(exc.detail)}
    return JSONResponse(status_code=exc.status_code, content=contenido)


for modulo in (autenticacion, preguntas, evaluar_candidatos, cuestionario, orden_merito):
    app.include_router(modulo.router)


@app.get("/api/salud", tags=["Sistema"])
def salud():
    return {"estado": "ok"}
