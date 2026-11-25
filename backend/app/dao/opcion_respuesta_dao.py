from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import OpcionRespuesta


class OpcionRespuestaDAO(BaseDAO):
    def listar(self) -> list[OpcionRespuesta]:
        consulta = select(OpcionRespuesta).options(selectinload(OpcionRespuesta.items)).order_by(OpcionRespuesta.nombre)
        return list(self.db.scalars(consulta))

    def obtener(self, opcion_id: int) -> OpcionRespuesta | None:
        return self.db.get(OpcionRespuesta, opcion_id)
