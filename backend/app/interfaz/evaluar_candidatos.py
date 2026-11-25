"""Interfaz CU025 - Evaluar a candidatos."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dto.dtos import (
    CandidatoCriteriosDTO,
    CandidatoDTO,
    CompetenciaDTO,
    CrearEvaluacionDTO,
    EvaluacionCreadaDTO,
    PuestoCriteriosDTO,
    PuestoDTO,
    VerificarCandidatosDTO,
)
from app.gestores.gestor_candidatos import GestorCandidatos
from app.gestores.gestor_evaluaciones import GestorEvaluaciones
from app.gestores.gestor_puestos import GestorPuestos
from app.seguridad import UsuarioSesion, consultor_actual

router = APIRouter(prefix="/api", tags=["CU025 Evaluar candidatos"], dependencies=[Depends(consultor_actual)])


@router.get("/candidatos", response_model=list[CandidatoDTO])
def buscar_candidatos(
    apellido: str | None = None, nombre: str | None = None, nro_candidato: int | None = None, db: Session = Depends(get_db)
):
    return GestorCandidatos(db).buscar_candidato(CandidatoCriteriosDTO(apellido=apellido, nombre=nombre, nro_candidato=nro_candidato))


@router.post("/evaluaciones/verificar-candidatos", response_model=list[CandidatoDTO])
def verificar_candidatos(datos: VerificarCandidatosDTO, db: Session = Depends(get_db)):
    """Devuelve los candidatos que ya tienen un cuestionario activo o en proceso (6.A)."""
    return GestorEvaluaciones(db).verificar_candidatos(datos.candidato_ids)


@router.get("/puestos", response_model=list[PuestoDTO])
def buscar_puestos(codigo: str | None = None, nombre: str | None = None, empresa: str | None = None, db: Session = Depends(get_db)):
    return GestorPuestos(db).buscar_puesto(PuestoCriteriosDTO(codigo=codigo, nombre=nombre, empresa=empresa))


@router.get("/puestos/{puesto_id}/competencias-no-evaluables", response_model=list[CompetenciaDTO])
def competencias_no_evaluables(puesto_id: int, db: Session = Depends(get_db)):
    return GestorEvaluaciones(db).competencias_no_evaluables(puesto_id)


@router.post("/evaluaciones", response_model=EvaluacionCreadaDTO, status_code=201)
def crear_evaluacion(datos: CrearEvaluacionDTO, db: Session = Depends(get_db), usuario: UsuarioSesion = Depends(consultor_actual)):
    return GestorEvaluaciones(db).crear_evaluacion(datos.puesto_id, datos.candidato_ids, usuario.sub)


@router.get("/evaluaciones/{evaluacion_id}/claves", response_model=EvaluacionCreadaDTO)
def exportar_claves(evaluacion_id: int, db: Session = Depends(get_db)):
    return GestorEvaluaciones(db).exportar_claves(evaluacion_id)
