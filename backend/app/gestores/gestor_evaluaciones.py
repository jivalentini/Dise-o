"""GestorEvaluaciones: CU025 Evaluar a candidatos, CU026 Completar cuestionario
y CU028 Emitir orden de mérito (ver diagramas de secuencia en docs/diagramas)."""
import random
import secrets
import string
from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.dao.candidato_dao import CandidatoDAO
from app.dao.cuestionario_dao import CuestionarioDAO
from app.dao.evaluacion_dao import EvaluacionDAO
from app.dao.factor_dao import FactorDAO
from app.dao.pregunta_dao import PreguntaDAO
from app.dao.puesto_dao import PuestoDAO
from app.dao.repositorio_configuracion_dao import RepositorioConfiguracionDAO
from app.dto.dtos import (
    BloqueDTO,
    BloqueRespuestasDTO,
    CandidatoClaveDTO,
    CandidatoDTO,
    CompetenciaDTO,
    EstadoCuestionarioDTO,
    EvaluacionCreadaDTO,
    EvaluacionDTO,
    GrupoEstadoDTO,
    ItemOrdenMeritoDTO,
    OpcionBloqueDTO,
    OrdenDeMeritoDTO,
    OrdenMeritoSolicitudDTO,
    PreguntaBloqueDTO,
    ResultadoBloqueDTO,
)
from app.entidades.modelos import (
    BloqueCuestionario,
    Candidato,
    Cuestionario,
    EstadoBloque,
    EstadoCuestionario,
    Evaluacion,
    EstadoEvaluacion,
    Puesto,
    PuntajeCompetenciaLogrado,
    PuntajeFactorLogrado,
    RespuestaCandidato,
)
from app.gestores.errores import ErrorNegocio
from app.gestores.gestor_candidatos import a_candidato_dto
from app.gestores.gestor_puestos import a_puesto_dto

LONGITUD_CLAVE = 8
PREGUNTAS_POR_FACTOR = 2
ORDEN_ESTADOS = [
    EstadoCuestionario.EN_PROCESO,
    EstadoCuestionario.ACTIVO,
    EstadoCuestionario.INCOMPLETO,
    EstadoCuestionario.SIN_CONTESTAR,
]


def generar_clave_aleatoria() -> str:
    """8 caracteres con letras y dígitos (garantiza al menos una letra y un dígito)."""
    alfabeto = string.ascii_uppercase + string.digits
    while True:
        clave = "".join(secrets.choice(alfabeto) for _ in range(LONGITUD_CLAVE))
        if any(c.isdigit() for c in clave) and any(c.isalpha() for c in clave):
            return clave


class GestorEvaluaciones:
    def __init__(self, db: Session):
        self.db = db
        self.candidato_dao = CandidatoDAO(db)
        self.cuestionario_dao = CuestionarioDAO(db)
        self.evaluacion_dao = EvaluacionDAO(db)
        self.factor_dao = FactorDAO(db)
        self.pregunta_dao = PreguntaDAO(db)
        self.puesto_dao = PuestoDAO(db)
        self.config_dao = RepositorioConfiguracionDAO(db)

    # ====================================================================== CU025
    def tiene_cuestionario_activo(self, candidato: Candidato) -> bool:
        return self.cuestionario_dao.obtener_activo_o_en_proceso(candidato) is not None

    def verificar_candidatos(self, candidato_ids: list[int]) -> list[CandidatoDTO]:
        """Paso 6 / 6.A: devuelve los candidatos que NO pueden evaluarse (cuestionario activo o en proceso)."""
        if not candidato_ids:
            raise ErrorNegocio("SinCandidatos", "Debe seleccionar uno o más candidatos.")
        return [a_candidato_dto(c) for c in self.candidato_dao.obtener_varios(candidato_ids) if self.tiene_cuestionario_activo(c)]

    def factor_evaluable(self, factor_id: int) -> bool:
        """Corrección etapa 5: la verificación de >= 2 preguntas se hace con PreguntaDAO."""
        return self.pregunta_dao.contar_por_factor(factor_id) >= PREGUNTAS_POR_FACTOR

    def validar_competencias_evaluables(self, puesto: Puesto) -> list[CompetenciaDTO]:
        """Paso 9 / 9.A: competencias del puesto sin al menos un factor con 2 preguntas."""
        no_evaluables = []
        for caracteristica in self.puesto_dao.obtener_caracteristicas(puesto):
            factores = self.factor_dao.buscar(caracteristica.competencia_id)
            if not any(self.factor_evaluable(f.id) for f in factores):
                no_evaluables.append(CompetenciaDTO(id=caracteristica.competencia_id, nombre=caracteristica.competencia.nombre))
        return no_evaluables

    def competencias_no_evaluables(self, puesto_id: int) -> list[CompetenciaDTO]:
        return self.validar_competencias_evaluables(self._puesto(puesto_id))

    def crear_evaluacion(self, puesto_id: int | None, candidato_ids: list[int], consultor: str) -> EvaluacionCreadaDTO:
        if puesto_id is None:
            raise ErrorNegocio("SinPuesto", "Debe seleccionar una función o puesto.")  # 10.A
        if not candidato_ids:
            raise ErrorNegocio("SinCandidatos", "Debe seleccionar uno o más candidatos.")  # 4.A
        puesto = self._puesto(puesto_id)
        candidatos = self.candidato_dao.obtener_varios(candidato_ids)
        if len(candidatos) != len(set(candidato_ids)):
            raise ErrorNegocio("CandidatoInexistente", "Alguno de los candidatos seleccionados no existe.")

        # Se re-validan las reglas por si cambiaron los datos entre pantallas.
        ocupados = [c for c in candidatos if self.tiene_cuestionario_activo(c)]
        if ocupados:
            raise ErrorNegocio(
                "CandidatosConCuestionarioActivo",
                "Los siguientes candidatos poseen cuestionarios activos o en proceso y no pueden ser evaluados nuevamente.",
                detalles=[f"{c.apellido}, {c.nombre}" for c in ocupados],
            )
        no_evaluables = self.validar_competencias_evaluables(puesto)
        if no_evaluables:
            raise ErrorNegocio(
                "CompetenciasNoEvaluables",
                "Las siguientes competencias no pueden ser evaluadas.",
                detalles=[c.nombre for c in no_evaluables],
            )

        evaluacion = Evaluacion(fecha_creacion=datetime.now(), estado=EstadoEvaluacion.ACTIVA, puesto=puesto, consultor=consultor)
        self.evaluacion_dao.insertar(evaluacion)
        for candidato in sorted(candidatos, key=lambda c: (c.apellido, c.nombre)):
            cuestionario = Cuestionario(
                clave_ingreso=generar_clave_aleatoria(),
                estado=EstadoCuestionario.ACTIVO,
                fecha_creacion=evaluacion.fecha_creacion,
                evaluacion=evaluacion,
                candidato=candidato,
            )
            self.cuestionario_dao.insertar(cuestionario)
        self.db.commit()
        return self.exportar_claves(evaluacion.id)

    def exportar_claves(self, evaluacion_id: int) -> EvaluacionCreadaDTO:
        evaluacion = self.evaluacion_dao.obtener(evaluacion_id)
        if evaluacion is None:
            raise ErrorNegocio("EvaluacionInexistente", "La evaluación no existe.", status=404)
        claves = [
            CandidatoClaveDTO(
                apellido=c.candidato.apellido,
                nombre=c.candidato.nombre,
                tipo_documento=c.candidato.tipo_documento.value,
                nro_documento=c.candidato.nro_documento,
                clave=c.clave_ingreso,
            )
            for c in sorted(evaluacion.cuestionarios, key=lambda q: (q.candidato.apellido, q.candidato.nombre))
        ]
        return EvaluacionCreadaDTO(
            evaluacion_id=evaluacion.id, nombre_puesto=evaluacion.puesto.nombre, fecha_creacion=evaluacion.fecha_creacion, claves=claves
        )

    # ====================================================================== CU026
    def obtener_cuestionario_para_completar(self, candidato_id: int) -> EstadoCuestionarioDTO:
        candidato, cuestionario = self._cuestionario_abierto(candidato_id)
        config = self.config_dao.obtener_parametros()
        ahora = datetime.now()

        # Precondición: no superar la cantidad máxima de accesos.
        if cuestionario.cantidad_accesos > config.cantidad_maxima_accesos:
            self._cerrar(cuestionario, EstadoCuestionario.INCOMPLETO)
            raise ErrorNegocio(
                "AccesosSuperados",
                "Se superó la cantidad máxima de accesos permitidos. El cuestionario quedó en estado \"Incompleto\".",
                status=409,
            )

        puesto = cuestionario.evaluacion.puesto.nombre
        if cuestionario.estado == EstadoCuestionario.ACTIVO:
            if ahora - cuestionario.fecha_creacion > timedelta(minutes=config.tiempo_maximo_activo_min):  # 1.B
                self._cerrar(cuestionario, EstadoCuestionario.SIN_CONTESTAR)
                raise ErrorNegocio(
                    "TiempoActivoSuperado",
                    "Se superó el tiempo máximo permitido para comenzar el cuestionario. Quedó en estado \"Sin Contestar\".",
                    status=409,
                )
            return EstadoCuestionarioDTO(paso="INSTRUCCIONES", instrucciones=config.instrucciones, puesto=puesto)

        # En Proceso (1.C)
        self._verificar_tiempo_maximo(cuestionario, config.tiempo_maximo_cuestionario_min)  # 1.A
        bloque = self.cuestionario_dao.obtener_bloque_pendiente(cuestionario)
        return EstadoCuestionarioDTO(paso="BLOQUE", bloque=self._a_bloque_dto(cuestionario, bloque), puesto=puesto)

    def armar_cuestionario(self, candidato_id: int) -> BloqueDTO:
        """Pasos 3-4: elige 2 preguntas al azar por factor, mezcla y arma los bloques."""
        _, cuestionario = self._cuestionario_abierto(candidato_id)
        if cuestionario.estado != EstadoCuestionario.ACTIVO:
            # Ya estaba armado: se continúa en el bloque pendiente (1.C).
            estado = self.obtener_cuestionario_para_completar(candidato_id)
            return estado.bloque
        config = self.config_dao.obtener_parametros()

        seleccionadas = []
        for caracteristica in self.puesto_dao.obtener_caracteristicas(cuestionario.evaluacion.puesto):
            for factor in self.factor_dao.buscar(caracteristica.competencia_id):
                preguntas = self.pregunta_dao.buscar_por_factor(factor.id)
                if len(preguntas) >= PREGUNTAS_POR_FACTOR:
                    seleccionadas.extend(random.sample(preguntas, PREGUNTAS_POR_FACTOR))
                # si no tiene suficientes preguntas el factor no se evalúa (validado en CU025)
        if not seleccionadas:
            raise ErrorNegocio("SinPreguntas", "El puesto no tiene preguntas disponibles para evaluar.", status=409)

        random.shuffle(seleccionadas)
        tam = max(1, config.cantidad_preguntas_por_bloque)
        bloques = []
        for nro, inicio in enumerate(range(0, len(seleccionadas), tam), start=1):
            bloque = BloqueCuestionario(nro_bloque=nro, estado=EstadoBloque.PENDIENTE)
            for orden, pregunta in enumerate(seleccionadas[inicio : inicio + tam], start=inicio + 1):
                bloque.respuestas.append(RespuestaCandidato(nro_orden=orden, pregunta=pregunta, item_opcion_id=None))
            bloques.append(bloque)

        self.cuestionario_dao.guardar_estructura(cuestionario, bloques, fecha_inicio=datetime.now())
        self.cuestionario_dao.actualizar_estado(cuestionario, EstadoCuestionario.EN_PROCESO)
        self.db.commit()
        return self._a_bloque_dto(cuestionario, self.cuestionario_dao.obtener_bloque_pendiente(cuestionario))

    def registrar_respuesta_bloque(self, candidato_id: int, datos: BloqueRespuestasDTO) -> ResultadoBloqueDTO:
        """Pasos 5-8: valida, guarda el bloque y avanza o finaliza el cuestionario."""
        _, cuestionario = self._cuestionario_abierto(candidato_id)
        if cuestionario.estado != EstadoCuestionario.EN_PROCESO:
            raise ErrorNegocio("CuestionarioNoIniciado", "El cuestionario todavía no fue iniciado.", status=409)
        config = self.config_dao.obtener_parametros()
        self._verificar_tiempo_maximo(cuestionario, config.tiempo_maximo_cuestionario_min)

        bloque = self.cuestionario_dao.obtener_bloque_pendiente(cuestionario)
        if bloque is None or bloque.nro_bloque != datos.nro_bloque:
            # No se puede volver a un bloque ya respondido.
            raise ErrorNegocio("BloqueInvalido", "El bloque indicado no es el bloque pendiente del cuestionario.", status=409)

        enviadas = {r.respuesta_id: r.item_opcion_id for r in datos.respuestas}
        seleccion, sin_responder = {}, []
        for respuesta in bloque.respuestas:
            item_id = enviadas.get(respuesta.id)
            validos = {i.id for i in respuesta.pregunta.opcion_respuesta.items}
            if item_id is None or item_id not in validos:
                sin_responder.append(respuesta.nro_orden)
            else:
                seleccion[respuesta.id] = item_id
        if sin_responder:  # 6.A
            raise ErrorNegocio(
                "PreguntasSinResponder",
                "Hay una o más preguntas sin responder.",
                detalles=[f"Pregunta {n}" for n in sin_responder],
                status=422,
            )

        self.cuestionario_dao.guardar_bloque_respuestas(bloque, seleccion)
        siguiente = self.cuestionario_dao.obtener_bloque_pendiente(cuestionario)
        if siguiente is not None:  # 8.A
            self.db.commit()
            return ResultadoBloqueDTO(completo=False, siguiente_bloque=self._a_bloque_dto(cuestionario, siguiente))

        self.calcular_resultados_cuestionario(cuestionario)
        self.cuestionario_dao.actualizar_estado(cuestionario, EstadoCuestionario.COMPLETO)
        self.db.commit()
        return ResultadoBloqueDTO(completo=True, mensaje="El Cuestionario ha sido completado con éxito")

    def calcular_resultados_cuestionario(self, cuestionario: Cuestionario) -> None:
        """Observación (3) del CU026:
        - Puntaje de factor = suma de las ponderaciones de las opciones elegidas / 2.
        - Puntaje de competencia = promedio de los puntajes de sus factores evaluados.
        """
        suma_por_factor: dict[int, float] = defaultdict(float)
        competencia_de_factor: dict[int, int] = {}
        for respuesta in self.cuestionario_dao.obtener_respuestas(cuestionario):
            pregunta = respuesta.pregunta
            ponderacion = next((p.ponderacion for p in pregunta.ponderaciones if p.item_opcion_id == respuesta.item_opcion_id), 0.0)
            suma_por_factor[pregunta.factor_id] += ponderacion
            competencia_de_factor[pregunta.factor_id] = pregunta.factor.competencia_id

        puntajes_factor, por_competencia = [], defaultdict(list)
        for factor_id, suma in suma_por_factor.items():
            total = round(suma / PREGUNTAS_POR_FACTOR, 2)
            puntajes_factor.append(PuntajeFactorLogrado(factor_id=factor_id, puntaje=total))
            por_competencia[competencia_de_factor[factor_id]].append(total)

        puntajes_competencia = [
            PuntajeCompetenciaLogrado(competencia_id=cid, puntaje=round(sum(v) / len(v), 2)) for cid, v in por_competencia.items()
        ]
        self.cuestionario_dao.guardar_resultados(cuestionario, puntajes_factor, puntajes_competencia)

    # ---------------------------------------------------------------- auxiliares CU026
    def _cuestionario_abierto(self, candidato_id: int) -> tuple[Candidato, Cuestionario]:
        candidato = self.db.get(Candidato, candidato_id)
        cuestionario = self.cuestionario_dao.obtener_activo_o_en_proceso(candidato) if candidato else None
        if cuestionario is None:
            raise ErrorNegocio("SinCuestionario", "No existe un cuestionario activo o en proceso para el candidato.", status=404)
        return candidato, cuestionario

    def _cerrar(self, cuestionario: Cuestionario, estado: EstadoCuestionario) -> None:
        self.cuestionario_dao.actualizar_estado(cuestionario, estado)
        self.db.commit()

    def _verificar_tiempo_maximo(self, cuestionario: Cuestionario, minutos: int) -> None:
        """Obs. (2): ahora - fecha del primer ingreso <= tiempo máximo."""
        if cuestionario.fecha_inicio and datetime.now() - cuestionario.fecha_inicio > timedelta(minutes=minutos):
            self._cerrar(cuestionario, EstadoCuestionario.INCOMPLETO)
            raise ErrorNegocio(
                "TiempoMaximoSuperado",
                "¡Se superó el tiempo máximo para responder el cuestionario! El cuestionario quedó en estado \"Incompleto\".",
                status=409,
            )

    def _a_bloque_dto(self, cuestionario: Cuestionario, bloque: BloqueCuestionario | None) -> BloqueDTO | None:
        if bloque is None:
            return None
        total = len(cuestionario.bloques)
        return BloqueDTO(
            nro_bloque=bloque.nro_bloque,
            total_bloques=total,
            es_ultimo=bloque.nro_bloque == total,
            preguntas=[
                PreguntaBloqueDTO(
                    respuesta_id=r.id,
                    nro_orden=r.nro_orden,
                    texto=r.pregunta.texto,
                    # nunca se envían las ponderaciones al candidato
                    opciones=[OpcionBloqueDTO(item_opcion_id=i.id, descripcion=i.descripcion) for i in r.pregunta.opcion_respuesta.items],
                )
                for r in bloque.respuestas
            ],
        )

    # ====================================================================== CU028
    def obtener_evaluaciones_puesto(self, puesto_id: int) -> list[EvaluacionDTO]:
        """Paso 6 / 6.A."""
        evaluaciones = self.evaluacion_dao.buscar_por_puesto(self._puesto(puesto_id))
        if not evaluaciones:
            raise ErrorNegocio("PuestoSinEvaluaciones", "El puesto seleccionado no posee evaluaciones.", status=409)
        return [
            EvaluacionDTO(id=e.id, fecha_creacion=e.fecha_creacion, estado=e.estado.value, cantidad_cuestionarios=len(e.cuestionarios))
            for e in evaluaciones
        ]

    def generar_orden_merito(self, solicitud: OrdenMeritoSolicitudDTO) -> OrdenDeMeritoDTO:
        puesto = self._puesto(solicitud.puesto_id)
        del_puesto = {e.id for e in self.evaluacion_dao.buscar_por_puesto(puesto)}
        if not del_puesto:
            raise ErrorNegocio("PuestoSinEvaluaciones", "El puesto seleccionado no posee evaluaciones.", status=409)
        if solicitud.todas:
            evaluacion_ids = sorted(del_puesto)
        else:
            evaluacion_ids = sorted(set(solicitud.evaluacion_ids) & del_puesto)
            if not evaluacion_ids:
                raise ErrorNegocio("SinEvaluaciones", "Debe seleccionar al menos una evaluación o la opción TODAS.")

        completos = self.cuestionario_dao.buscar_completos_por_evaluaciones(evaluacion_ids)
        no_completos = self.cuestionario_dao.buscar_no_completos_por_evaluaciones(evaluacion_ids)
        minimos = {c.competencia_id: c.ponderacion_minima for c in self.puesto_dao.obtener_caracteristicas(puesto)}

        superan, no_superan = [], []
        for cuestionario in completos:
            puntajes = {p.competencia_id: (p.competencia.nombre, p.puntaje) for p in self.cuestionario_dao.obtener_puntajes_competencia(cuestionario)}
            supera = all(cid in puntajes and puntajes[cid][1] >= minimo for cid, minimo in minimos.items())
            valores = [v for _, v in puntajes.values()]
            total = round(sum(valores) / len(valores), 2) if valores else 0.0
            item = self._item(cuestionario, puntaje_total=total, supera_minimos=supera)
            item.puntajes_competencia = {nombre: valor for nombre, valor in puntajes.values()}
            (superan if supera else no_superan).append(item)

        superan.sort(key=lambda i: i.puntaje_total, reverse=True)
        no_superan.sort(key=lambda i: i.puntaje_total, reverse=True)

        grupos: dict[str, list[ItemOrdenMeritoDTO]] = defaultdict(list)
        for cuestionario in no_completos:
            grupos[cuestionario.estado.value].append(self._item(cuestionario))
        otros = [
            GrupoEstadoDTO(estado=e.value, candidatos=sorted(grupos[e.value], key=lambda i: (i.apellido, i.nombre)))
            for e in ORDEN_ESTADOS
            if grupos.get(e.value)
        ]

        return OrdenDeMeritoDTO(
            puesto=a_puesto_dto(puesto),
            evaluaciones=evaluacion_ids,
            fecha_emision=datetime.now(),
            orden_merito=superan,
            no_superan_minimos=no_superan,
            otros_estados=otros,
        )

    @staticmethod
    def _item(c: Cuestionario, puntaje_total: float | None = None, supera_minimos: bool | None = None) -> ItemOrdenMeritoDTO:
        completo = c.estado == EstadoCuestionario.COMPLETO
        return ItemOrdenMeritoDTO(
            tipo_documento=c.candidato.tipo_documento.value,
            nro_documento=c.candidato.nro_documento,
            apellido=c.candidato.apellido,
            nombre=c.candidato.nombre,
            estado_cuestionario=c.estado.value,
            puntaje_total=puntaje_total if completo else None,  # Obs. (1)
            supera_minimos=supera_minimos,
            fecha_inicio=c.fecha_inicio,
            fecha_fin=c.fecha_fin if completo else None,  # Obs. (2)
            ultimo_ingreso=None if completo else c.ultimo_ingreso,
            cantidad_accesos=c.cantidad_accesos,
        )

    # ---------------------------------------------------------------- comunes
    def _puesto(self, puesto_id: int) -> Puesto:
        puesto = self.puesto_dao.obtener(puesto_id)
        if puesto is None or not puesto.activo:
            raise ErrorNegocio("PuestoInexistente", "El puesto no existe.", status=404)
        return puesto
