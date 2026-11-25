from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import Competencia


class CompetenciaDAO(BaseDAO):
    def listar_activas(self) -> list[Competencia]:
        return list(self.db.scalars(select(Competencia).where(Competencia.activa.is_(True)).order_by(Competencia.nombre)))

    def obtener(self, competencia_id: int) -> Competencia | None:
        return self.db.get(Competencia, competencia_id)
