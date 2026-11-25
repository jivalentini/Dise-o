from sqlalchemy import distinct, func, select

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import Cuestionario, Evaluacion, Puesto


class EvaluacionDAO(BaseDAO):
    def insertar(self, evaluacion: Evaluacion) -> Evaluacion:
        return self.guardar(evaluacion)

    def obtener(self, evaluacion_id: int) -> Evaluacion | None:
        return self.db.get(Evaluacion, evaluacion_id)

    def buscar_por_puesto(self, puesto: Puesto) -> list[Evaluacion]:
        consulta = select(Evaluacion).where(Evaluacion.puesto_id == puesto.id).order_by(Evaluacion.fecha_creacion)
        return list(self.db.scalars(consulta))

    def contar_candidatos(self, puesto: Puesto) -> int:
        """Cantidad de candidatos distintos asociados a evaluaciones del puesto."""
        consulta = (
            select(func.count(distinct(Cuestionario.candidato_id)))
            .join(Evaluacion, Cuestionario.evaluacion_id == Evaluacion.id)
            .where(Evaluacion.puesto_id == puesto.id)
        )
        return int(self.db.scalar(consulta) or 0)
