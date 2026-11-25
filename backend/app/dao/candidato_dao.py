from sqlalchemy import func, select

from app.dao.base_dao import BaseDAO
from app.dto.dtos import CandidatoCriteriosDTO
from app.entidades.modelos import Candidato, TipoDocumento


class CandidatoDAO(BaseDAO):
    def buscar(self, criterios: CandidatoCriteriosDTO) -> list[Candidato]:
        consulta = select(Candidato)
        if criterios.apellido and criterios.apellido.strip():
            consulta = consulta.where(func.upper(Candidato.apellido).like(f"%{criterios.apellido.strip().upper()}%"))
        if criterios.nombre and criterios.nombre.strip():
            consulta = consulta.where(func.upper(Candidato.nombre).like(f"%{criterios.nombre.strip().upper()}%"))
        if criterios.nro_candidato is not None:
            consulta = consulta.where(Candidato.nro_candidato == criterios.nro_candidato)
        return list(self.db.scalars(consulta.order_by(Candidato.apellido, Candidato.nombre)))

    def obtener_varios(self, ids: list[int]) -> list[Candidato]:
        if not ids:
            return []
        return list(self.db.scalars(select(Candidato).where(Candidato.id.in_(ids))))

    def obtener_por_documento(self, tipo: str, nro: str) -> Candidato | None:
        try:
            tipo_doc = TipoDocumento(tipo.upper())
        except ValueError:
            return None
        consulta = select(Candidato).where(Candidato.tipo_documento == tipo_doc, Candidato.nro_documento == nro.strip())
        return self.db.scalar(consulta)
