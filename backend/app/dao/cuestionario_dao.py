from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from app.dao.base_dao import BaseDAO
from app.entidades.modelos import (
    BloqueCuestionario,
    Candidato,
    Cuestionario,
    EstadoBloque,
    EstadoCuestionario,
    Evaluacion,
    Pregunta,
    PuntajeCompetenciaLogrado,
    PuntajeFactorLogrado,
    Puesto,
    RespuestaCandidato,
)

ESTADOS_ABIERTOS = (EstadoCuestionario.ACTIVO, EstadoCuestionario.EN_PROCESO)


class CuestionarioDAO(BaseDAO):
    # ------------------------------------------------------------- consultas
    def obtener(self, cuestionario_id: int) -> Cuestionario | None:
        return self.db.get(Cuestionario, cuestionario_id)

    def obtener_activo_o_en_proceso(self, candidato: Candidato) -> Cuestionario | None:
        consulta = (
            select(Cuestionario)
            .where(Cuestionario.candidato_id == candidato.id, Cuestionario.estado.in_(ESTADOS_ABIERTOS))
            .order_by(Cuestionario.fecha_creacion.desc())
            .limit(1)
        )
        return self.db.scalar(consulta)

    def contar_completos_por_puesto(self, puesto: Puesto) -> int:
        consulta = (
            select(func.count(Cuestionario.id))
            .join(Evaluacion, Cuestionario.evaluacion_id == Evaluacion.id)
            .where(Evaluacion.puesto_id == puesto.id, Cuestionario.estado == EstadoCuestionario.COMPLETO)
        )
        return int(self.db.scalar(consulta) or 0)

    def _por_evaluaciones(self, evaluacion_ids: list[int]):
        return (
            select(Cuestionario)
            .where(Cuestionario.evaluacion_id.in_(evaluacion_ids))
            .options(joinedload(Cuestionario.candidato))
        )

    def buscar_completos_por_evaluaciones(self, evaluacion_ids: list[int]) -> list[Cuestionario]:
        consulta = self._por_evaluaciones(evaluacion_ids).where(Cuestionario.estado == EstadoCuestionario.COMPLETO)
        return list(self.db.scalars(consulta).unique())

    def buscar_no_completos_por_evaluaciones(self, evaluacion_ids: list[int]) -> list[Cuestionario]:
        consulta = self._por_evaluaciones(evaluacion_ids).where(Cuestionario.estado != EstadoCuestionario.COMPLETO)
        return list(self.db.scalars(consulta).unique())

    def obtener_puntajes_competencia(self, cuestionario: Cuestionario) -> list[PuntajeCompetenciaLogrado]:
        consulta = (
            select(PuntajeCompetenciaLogrado)
            .where(PuntajeCompetenciaLogrado.cuestionario_id == cuestionario.id)
            .options(joinedload(PuntajeCompetenciaLogrado.competencia))
        )
        return list(self.db.scalars(consulta))

    def obtener_bloques(self, cuestionario: Cuestionario) -> list[BloqueCuestionario]:
        consulta = (
            select(BloqueCuestionario)
            .where(BloqueCuestionario.cuestionario_id == cuestionario.id)
            .options(
                selectinload(BloqueCuestionario.respuestas)
                .joinedload(RespuestaCandidato.pregunta)
                .joinedload(Pregunta.opcion_respuesta)
            )
            .order_by(BloqueCuestionario.nro_bloque)
        )
        return list(self.db.scalars(consulta))

    def obtener_bloque_pendiente(self, cuestionario: Cuestionario) -> BloqueCuestionario | None:
        for bloque in self.obtener_bloques(cuestionario):
            if bloque.estado == EstadoBloque.PENDIENTE:
                return bloque
        return None

    def obtener_respuestas(self, cuestionario: Cuestionario) -> list[RespuestaCandidato]:
        consulta = (
            select(RespuestaCandidato)
            .join(BloqueCuestionario)
            .where(BloqueCuestionario.cuestionario_id == cuestionario.id)
            .options(joinedload(RespuestaCandidato.pregunta).selectinload(Pregunta.ponderaciones))
        )
        return list(self.db.scalars(consulta).unique())

    # ------------------------------------------------------------- escrituras
    def insertar(self, cuestionario: Cuestionario) -> Cuestionario:
        return self.guardar(cuestionario)

    def actualizar_estado(self, cuestionario: Cuestionario, estado: EstadoCuestionario) -> None:
        cuestionario.estado = estado
        cuestionario.fecha_cambio_estado = datetime.now()
        if estado == EstadoCuestionario.COMPLETO:
            cuestionario.fecha_fin = cuestionario.fecha_cambio_estado
        self.db.flush()

    def registrar_acceso(self, cuestionario: Cuestionario) -> None:
        cuestionario.cantidad_accesos = (cuestionario.cantidad_accesos or 0) + 1
        cuestionario.ultimo_ingreso = datetime.now()
        self.db.flush()

    def guardar_estructura(self, cuestionario: Cuestionario, bloques: list[BloqueCuestionario], fecha_inicio: datetime) -> None:
        """Persiste los bloques y las respuestas (placeholders) en cascada con el cuestionario."""
        for bloque in bloques:
            cuestionario.bloques.append(bloque)
        cuestionario.fecha_inicio = fecha_inicio
        self.db.flush()

    def guardar_bloque_respuestas(self, bloque: BloqueCuestionario, seleccion: dict[int, int]) -> None:
        """Actualiza cada RespuestaCandidato con el ítem elegido y marca el bloque como Respondido."""
        for respuesta in bloque.respuestas:
            respuesta.item_opcion_id = seleccion[respuesta.id]
        bloque.estado = EstadoBloque.RESPONDIDO
        self.db.flush()

    def guardar_resultados(
        self,
        cuestionario: Cuestionario,
        puntajes_factor: list[PuntajeFactorLogrado],
        puntajes_competencia: list[PuntajeCompetenciaLogrado],
    ) -> None:
        cuestionario.puntajes_factor.extend(puntajes_factor)
        cuestionario.puntajes_competencia.extend(puntajes_competencia)
        self.db.flush()
