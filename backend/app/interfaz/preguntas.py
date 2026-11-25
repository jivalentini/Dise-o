"""Interfaz CU020 Gestionar Preguntas (+ CU021 alta, CU022 modificación, CU023 baja)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dto.dtos import (
    CompetenciaDTO,
    FactorDTO,
    OpcionRespuestaDTO,
    PreguntaAltaDTO,
    PreguntaCriteriosDTO,
    PreguntaDetalleDTO,
    PreguntaDTO,
)
from app.gestores.gestor_catalogos import GestorCompetencias, GestorFactores, GestorOpcionesRespuesta
from app.gestores.gestor_preguntas import GestorPreguntas
from app.seguridad import UsuarioSesion, consultor_actual

router = APIRouter(prefix="/api", tags=["CU020-CU023 Preguntas"], dependencies=[Depends(consultor_actual)])


@router.get("/competencias", response_model=list[CompetenciaDTO])
def listar_competencias(db: Session = Depends(get_db)):
    return GestorCompetencias(db).listar_competencias()


@router.get("/competencias/{competencia_id}/factores", response_model=list[FactorDTO])
def listar_factores(competencia_id: int, db: Session = Depends(get_db)):
    return GestorFactores(db).listar_factores(competencia_id)


@router.get("/opciones-respuesta", response_model=list[OpcionRespuestaDTO])
def listar_opciones(db: Session = Depends(get_db)):
    return GestorOpcionesRespuesta(db).listar_opciones()


@router.get("/preguntas", response_model=list[PreguntaDTO])
def buscar_preguntas(
    competencia_id: int | None = None, factor_id: int | None = None, nombre: str | None = None, db: Session = Depends(get_db)
):
    criterios = PreguntaCriteriosDTO(competencia_id=competencia_id, factor_id=factor_id, nombre=nombre)
    return GestorPreguntas(db).buscar_pregunta(criterios)


@router.get("/preguntas/{pregunta_id}", response_model=PreguntaDetalleDTO)
def obtener_pregunta(pregunta_id: int, db: Session = Depends(get_db)):
    return GestorPreguntas(db).obtener_pregunta(pregunta_id)


@router.post("/preguntas", response_model=PreguntaDetalleDTO, status_code=201)
def dar_alta_pregunta(datos: PreguntaAltaDTO, db: Session = Depends(get_db)):
    return GestorPreguntas(db).dar_alta_pregunta(datos)


@router.put("/preguntas/{pregunta_id}", response_model=PreguntaDetalleDTO)
def modificar_pregunta(pregunta_id: int, datos: PreguntaAltaDTO, db: Session = Depends(get_db)):
    return GestorPreguntas(db).modificar_pregunta(pregunta_id, datos)


@router.delete("/preguntas/{pregunta_id}")
def dar_baja_pregunta(pregunta_id: int, db: Session = Depends(get_db), usuario: UsuarioSesion = Depends(consultor_actual)):
    nombre = GestorPreguntas(db).dar_baja_pregunta(pregunta_id, usuario.sub)
    return {"mensaje": f"Los datos de la pregunta {nombre} han sido eliminados del sistema."}
