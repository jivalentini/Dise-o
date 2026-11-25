from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import Factor


class FactorDAO(BaseDAO):
    def buscar(self, competencia_id: int) -> list[Factor]:
        """buscar(criterios: FactorCriteriosDTO) — factores activos de una competencia."""
        consulta = (
            select(Factor)
            .where(Factor.competencia_id == competencia_id, Factor.activo.is_(True))
            .order_by(Factor.nro_orden, Factor.nombre)
        )
        return list(self.db.scalars(consulta))

    def obtener(self, factor_id: int) -> Factor | None:
        return self.db.get(Factor, factor_id)
