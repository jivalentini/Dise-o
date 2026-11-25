from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from app.dao.base_dao import BaseDAO
from app.dto.dtos import PreguntaCriteriosDTO
from app.entidades.modelos import Factor, PonderacionOpcion, Pregunta


class PreguntaDAO(BaseDAO):
    def buscar(self, criterios: PreguntaCriteriosDTO) -> list[Pregunta]:
        """CU020 paso 4. El criterio de búsqueda por nombre es "contiene"."""
        consulta = (
            select(Pregunta)
            .join(Pregunta.factor)
            .options(joinedload(Pregunta.factor).joinedload(Factor.competencia))
            .where(Pregunta.activa.is_(True))
        )
        if criterios.competencia_id is not None:
            consulta = consulta.where(Factor.competencia_id == criterios.competencia_id)
        if criterios.factor_id is not None:
            consulta = consulta.where(Pregunta.factor_id == criterios.factor_id)
        if criterios.nombre and criterios.nombre.strip():
            patron = f"%{criterios.nombre.strip().upper()}%"
            consulta = consulta.where(func.upper(Pregunta.nombre).like(patron))
        return list(self.db.scalars(consulta.order_by(Pregunta.nombre)).unique())

    def buscar_por_factor(self, factor_id: int) -> list[Pregunta]:
        """buscar(factor): preguntas activas de un factor, con sus opciones y ponderaciones."""
        consulta = (
            select(Pregunta)
            .where(Pregunta.factor_id == factor_id, Pregunta.activa.is_(True))
            .options(selectinload(Pregunta.ponderaciones).joinedload(PonderacionOpcion.item_opcion))
        )
        return list(self.db.scalars(consulta))

    def contar_por_factor(self, factor_id: int) -> int:
        consulta = select(func.count()).select_from(Pregunta).where(
            Pregunta.factor_id == factor_id, Pregunta.activa.is_(True)
        )
        return int(self.db.scalar(consulta) or 0)

    def obtener(self, pregunta_id: int) -> Pregunta | None:
        return self.db.get(Pregunta, pregunta_id)

    def existe(self, factor_id: int, nombre: str, texto: str, excluir_id: int | None = None) -> dict[str, bool]:
        """CU021 2.C: valida existencia por nombre y por texto dentro de la competencia/factor."""
        base = select(Pregunta.id).where(Pregunta.factor_id == factor_id, Pregunta.activa.is_(True))
        if excluir_id is not None:
            base = base.where(Pregunta.id != excluir_id)
        por_nombre = self.db.scalar(base.where(func.upper(Pregunta.nombre) == nombre.upper()).limit(1)) is not None
        por_texto = self.db.scalar(base.where(func.upper(Pregunta.texto) == texto.upper()).limit(1)) is not None
        return {"nombre": por_nombre, "texto": por_texto}

    def insertar(self, pregunta: Pregunta) -> Pregunta:
        return self.guardar(pregunta)

    def eliminar(self, pregunta: Pregunta) -> None:
        """CU023: baja lógica (el registro no se borra)."""
        pregunta.activa = False
        pregunta.fecha_baja = datetime.now()
        self.db.flush()
