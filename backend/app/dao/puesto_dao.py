from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.dao.base_dao import BaseDAO
from app.dto.dtos import PuestoCriteriosDTO
from app.entidades.modelos import CaracteristicaPuesto, Puesto


class PuestoDAO(BaseDAO):
    def buscar(self, criterios: PuestoCriteriosDTO) -> list[Puesto]:
        consulta = (
            select(Puesto)
            .where(Puesto.activo.is_(True))
            .options(selectinload(Puesto.caracteristicas).joinedload(CaracteristicaPuesto.competencia))
        )
        for campo, valor in (("codigo", criterios.codigo), ("nombre", criterios.nombre), ("empresa", criterios.empresa)):
            if valor and valor.strip():
                consulta = consulta.where(func.upper(getattr(Puesto, campo)).like(f"%{valor.strip().upper()}%"))
        return list(self.db.scalars(consulta.order_by(Puesto.nombre)))

    def obtener(self, puesto_id: int) -> Puesto | None:
        return self.db.get(Puesto, puesto_id)

    def obtener_caracteristicas(self, puesto: Puesto) -> list[CaracteristicaPuesto]:
        consulta = (
            select(CaracteristicaPuesto)
            .where(CaracteristicaPuesto.puesto_id == puesto.id)
            .options(selectinload(CaracteristicaPuesto.competencia))
        )
        return list(self.db.scalars(consulta))
