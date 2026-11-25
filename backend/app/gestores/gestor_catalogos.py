"""Gestores de soporte que usa la pantalla de preguntas (corrección etapa 5, CU021):
la carga de competencias, factores y opciones de respuesta se hace a través de
sus gestores y éstos acceden a sus DAOs."""
from sqlalchemy.orm import Session

from app.dao.competencia_dao import CompetenciaDAO
from app.dao.factor_dao import FactorDAO
from app.dao.opcion_respuesta_dao import OpcionRespuestaDAO
from app.dto.dtos import CompetenciaDTO, FactorDTO, ItemOpcionDTO, OpcionRespuestaDTO


class GestorCompetencias:
    def __init__(self, db: Session):
        self.competencia_dao = CompetenciaDAO(db)

    def listar_competencias(self) -> list[CompetenciaDTO]:
        return [CompetenciaDTO(id=c.id, nombre=c.nombre) for c in self.competencia_dao.listar_activas()]


class GestorFactores:
    def __init__(self, db: Session):
        self.factor_dao = FactorDAO(db)

    def listar_factores(self, competencia_id: int) -> list[FactorDTO]:
        return [FactorDTO(id=f.id, nombre=f.nombre, competencia_id=f.competencia_id) for f in self.factor_dao.buscar(competencia_id)]


class GestorOpcionesRespuesta:
    def __init__(self, db: Session):
        self.opcion_dao = OpcionRespuestaDAO(db)

    def listar_opciones(self) -> list[OpcionRespuestaDTO]:
        return [
            OpcionRespuestaDTO(
                id=o.id,
                nombre=o.nombre,
                items=[ItemOpcionDTO(id=i.id, orden=i.orden, descripcion=i.descripcion) for i in o.items],
            )
            for o in self.opcion_dao.listar()
        ]
