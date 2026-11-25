"""DAO base: encapsula la sesión de SQLAlchemy."""
from sqlalchemy.orm import Session


class BaseDAO:
    def __init__(self, db: Session):
        self.db = db

    def guardar(self, entidad):
        self.db.add(entidad)
        self.db.flush()
        return entidad
