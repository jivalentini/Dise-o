from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import RegistroAuditoria


class RegistroAuditoriaDAO(BaseDAO):
    def insertar(self, registro: RegistroAuditoria) -> RegistroAuditoria:
        return self.guardar(registro)

    def listar(self, limite: int = 100) -> list[RegistroAuditoria]:
        return list(self.db.scalars(select(RegistroAuditoria).order_by(RegistroAuditoria.fecha_hora.desc()).limit(limite)))
