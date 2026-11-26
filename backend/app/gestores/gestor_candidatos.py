"""CU025 (pasos 2-3): búsqueda de candidatos."""
from sqlalchemy.orm import Session

from app.dao.candidato_dao import CandidatoDAO
from app.dto.dtos import CandidatoCriteriosDTO, CandidatoDTO
from app.entidades.modelos import Candidato


def a_candidato_dto(c: Candidato) -> CandidatoDTO:
    return CandidatoDTO(
        id=c.id,
        nro_candidato=c.nro_candidato,
        apellido=c.apellido,
        nombre=c.nombre,
        tipo_documento=c.tipo_documento.value,
        nro_documento=c.nro_documento,
        email=c.email,
    )


class GestorCandidatos:
    def __init__(self, db: Session):
        self.candidato_dao = CandidatoDAO(db)

    def buscar_candidato(self, criterios: CandidatoCriteriosDTO) -> list[CandidatoDTO]:
        return [a_candidato_dto(c) for c in self.candidato_dao.buscar(criterios)]
