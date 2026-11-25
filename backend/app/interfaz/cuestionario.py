"""Interfaz CU026 - Completar cuestionario (actor: Candidato)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dto.dtos import BloqueDTO, BloqueRespuestasDTO, EstadoCuestionarioDTO, ResultadoBloqueDTO
from app.gestores.gestor_evaluaciones import GestorEvaluaciones
from app.seguridad import UsuarioSesion, candidato_actual

router = APIRouter(prefix="/api/cuestionario", tags=["CU026 Completar cuestionario"])


@router.get("", response_model=EstadoCuestionarioDTO)
def obtener_cuestionario(db: Session = Depends(get_db), u: UsuarioSesion = Depends(candidato_actual)):
    return GestorEvaluaciones(db).obtener_cuestionario_para_completar(int(u.sub))


@router.post("/iniciar", response_model=BloqueDTO)
def iniciar_cuestionario(db: Session = Depends(get_db), u: UsuarioSesion = Depends(candidato_actual)):
    return GestorEvaluaciones(db).armar_cuestionario(int(u.sub))


@router.post("/bloques", response_model=ResultadoBloqueDTO)
def responder_bloque(datos: BloqueRespuestasDTO, db: Session = Depends(get_db), u: UsuarioSesion = Depends(candidato_actual)):
    return GestorEvaluaciones(db).registrar_respuesta_bloque(int(u.sub), datos)
