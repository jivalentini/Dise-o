"""Interfaz CU028 - Emitir orden de mérito."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dto.dtos import EvaluacionDTO, OrdenDeMeritoDTO, OrdenMeritoSolicitudDTO, PuestoCriteriosDTO, PuestoResumenDTO
from app.gestores.gestor_evaluaciones import GestorEvaluaciones
from app.gestores.gestor_puestos import GestorPuestos
from app.seguridad import consultor_actual

router = APIRouter(prefix="/api/orden-merito", tags=["CU028 Orden de mérito"], dependencies=[Depends(consultor_actual)])


@router.get("/puestos", response_model=list[PuestoResumenDTO])
def buscar_puestos(codigo: str | None = None, nombre: str | None = None, empresa: str | None = None, db: Session = Depends(get_db)):
    return GestorPuestos(db).buscar_puesto_con_resumen(PuestoCriteriosDTO(codigo=codigo, nombre=nombre, empresa=empresa))


@router.get("/puestos/{puesto_id}/evaluaciones", response_model=list[EvaluacionDTO])
def evaluaciones_del_puesto(puesto_id: int, db: Session = Depends(get_db)):
    return GestorEvaluaciones(db).obtener_evaluaciones_puesto(puesto_id)


@router.post("", response_model=OrdenDeMeritoDTO)
def emitir_orden_merito(solicitud: OrdenMeritoSolicitudDTO, db: Session = Depends(get_db)):
    return GestorEvaluaciones(db).generar_orden_merito(solicitud)
