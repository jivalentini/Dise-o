"""Interfaz CU001 - Autenticar usuario."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dto.dtos import LoginCandidatoDTO, LoginConsultorDTO, SesionDTO
from app.entidades.modelos import TipoDocumento
from app.gestores.gestor_autenticacion import GestorAutenticacion

router = APIRouter(prefix="/api/auth", tags=["CU001 Autenticación"])


@router.post("/consultor", response_model=SesionDTO)
def ingresar_consultor(datos: LoginConsultorDTO, db: Session = Depends(get_db)):
    return GestorAutenticacion(db).autenticar_consultor(datos)


@router.post("/candidato", response_model=SesionDTO)
def ingresar_candidato(datos: LoginCandidatoDTO, db: Session = Depends(get_db)):
    return GestorAutenticacion(db).autenticar_candidato(datos)


@router.get("/tipos-documento", response_model=list[str])
def tipos_documento():
    return [t.value for t in TipoDocumento]
