"""CU020 Gestionar Preguntas, CU021 Dar de alta, CU022 Modificar y CU023 Dar de baja."""
from datetime import datetime

from sqlalchemy.orm import Session

from app.dao.factor_dao import FactorDAO
from app.dao.opcion_respuesta_dao import OpcionRespuestaDAO
from app.dao.pregunta_dao import PreguntaDAO
from app.dao.registro_auditoria_dao import RegistroAuditoriaDAO
from app.dto.dtos import (
    PonderacionItemDTO,
    PreguntaAltaDTO,
    PreguntaCriteriosDTO,
    PreguntaDetalleDTO,
    PreguntaDTO,
)
from app.entidades.modelos import PonderacionOpcion, Pregunta, RegistroAuditoria
from app.gestores.errores import ErrorNegocio

LONGITUD_MAXIMA = {"nombre": 300, "texto": 300, "descripcion": 300}
ETIQUETAS = {
    "competencia_id": "Competencia",
    "factor_id": "Factor",
    "nombre": "Nombre de pregunta",
    "texto": "Pregunta",
    "descripcion": "Descripción",
    "opcion_respuesta_id": "Respuesta",
}
SUMA_PONDERACIONES = 10


class GestorPreguntas:
    def __init__(self, db: Session):
        self.db = db
        self.pregunta_dao = PreguntaDAO(db)
        self.factor_dao = FactorDAO(db)
        self.opcion_dao = OpcionRespuestaDAO(db)
        self.auditoria_dao = RegistroAuditoriaDAO(db)

    # ---------------------------------------------------------------- CU020
    def buscar_pregunta(self, criterios: PreguntaCriteriosDTO) -> list[PreguntaDTO]:
        if criterios.vacio():
            # Corrección etapa 5: error si no se ingresa ningún criterio (CU020 paso 3).
            raise ErrorNegocio("CriteriosVacios", "Debe ingresar al menos un criterio de búsqueda.")
        return [
            PreguntaDTO(
                id=p.id,
                competencia=p.factor.competencia.nombre,
                factor=p.factor.nombre,
                nombre=p.nombre,
                texto=p.texto,
            )
            for p in self.pregunta_dao.buscar(criterios)
        ]

    def obtener_pregunta(self, pregunta_id: int) -> PreguntaDetalleDTO:
        p = self._obtener_activa(pregunta_id)
        ponderaciones = {po.item_opcion_id: po.ponderacion for po in p.ponderaciones}
        return PreguntaDetalleDTO(
            id=p.id,
            competencia_id=p.factor.competencia_id,
            factor_id=p.factor_id,
            nombre=p.nombre,
            texto=p.texto,
            descripcion=p.descripcion,
            opcion_respuesta_id=p.opcion_respuesta_id,
            ponderaciones=[
                PonderacionItemDTO(
                    item_opcion_id=i.id, orden=i.orden, descripcion=i.descripcion, ponderacion=ponderaciones.get(i.id, 0)
                )
                for i in p.opcion_respuesta.items
            ],
        )

    # ---------------------------------------------------------------- CU021
    def dar_alta_pregunta(self, datos: PreguntaAltaDTO) -> PreguntaDetalleDTO:
        datos = self._normalizar(datos)
        self._validar(datos)
        pregunta = Pregunta(
            nombre=datos.nombre,
            texto=datos.texto,
            descripcion=datos.descripcion,
            factor_id=datos.factor_id,
            opcion_respuesta_id=datos.opcion_respuesta_id,
            ponderaciones=[
                PonderacionOpcion(item_opcion_id=p.item_opcion_id, ponderacion=p.ponderacion) for p in datos.ponderaciones
            ],
        )
        self.pregunta_dao.insertar(pregunta)
        self.db.commit()
        return self.obtener_pregunta(pregunta.id)

    # ---------------------------------------------------------------- CU022
    def modificar_pregunta(self, pregunta_id: int, datos: PreguntaAltaDTO) -> PreguntaDetalleDTO:
        pregunta = self._obtener_activa(pregunta_id)
        datos = self._normalizar(datos)
        self._validar(datos, excluir_id=pregunta.id)
        pregunta.nombre = datos.nombre
        pregunta.texto = datos.texto
        pregunta.descripcion = datos.descripcion
        pregunta.factor_id = datos.factor_id
        pregunta.opcion_respuesta_id = datos.opcion_respuesta_id
        pregunta.ponderaciones.clear()
        self.db.flush()
        for p in datos.ponderaciones:
            pregunta.ponderaciones.append(PonderacionOpcion(item_opcion_id=p.item_opcion_id, ponderacion=p.ponderacion))
        self.db.commit()
        return self.obtener_pregunta(pregunta.id)

    # ---------------------------------------------------------------- CU023
    def dar_baja_pregunta(self, pregunta_id: int, usuario: str) -> str:
        pregunta = self._obtener_activa(pregunta_id)
        self.pregunta_dao.eliminar(pregunta)  # baja lógica
        registro = RegistroAuditoria(
            fecha_hora=datetime.now(),
            usuario=usuario,
            accion="BAJA_PREGUNTA",
            entidad="Pregunta",
            entidad_id=pregunta.id,
            detalle=f"Pregunta '{pregunta.nombre}' dada de baja",
        )
        self.auditoria_dao.insertar(registro)
        self.db.commit()
        return pregunta.nombre

    # ---------------------------------------------------------------- validaciones
    def _obtener_activa(self, pregunta_id: int) -> Pregunta:
        pregunta = self.pregunta_dao.obtener(pregunta_id)
        if pregunta is None or not pregunta.activa:
            raise ErrorNegocio("PreguntaInexistente", "La pregunta no existe o fue dada de baja.", status=404)
        return pregunta

    @staticmethod
    def _normalizar(d: PreguntaAltaDTO) -> PreguntaAltaDTO:
        """Los datos literales se ingresan SIEMPRE en mayúsculas (Req. especial CU021)."""

        def limpiar(v):
            return v.strip().upper() if isinstance(v, str) and v.strip() else None

        return d.model_copy(update={"nombre": limpiar(d.nombre), "texto": limpiar(d.texto), "descripcion": limpiar(d.descripcion)})

    def _validar(self, d: PreguntaAltaDTO, excluir_id: int | None = None) -> None:
        # 2.A - omisiones: se informan TODAS juntas
        omitidos = [ETIQUETAS[c] for c in ("competencia_id", "factor_id", "nombre", "texto", "opcion_respuesta_id") if getattr(d, c) in (None, "")]
        if omitidos:
            raise ErrorNegocio("DatosIncompletos", "Los campos están incompletos.", detalles=omitidos)

        # 2.B - longitudes: se informan TODOS los campos excedidos
        excedidos = [ETIQUETAS[c] for c, maximo in LONGITUD_MAXIMA.items() if getattr(d, c) and len(getattr(d, c)) > maximo]
        if excedidos:
            raise ErrorNegocio("LongitudExcedida", "Los campos tienen demasiados caracteres.", detalles=excedidos)

        factor = self.factor_dao.obtener(d.factor_id)
        if factor is None or factor.competencia_id != d.competencia_id:
            raise ErrorNegocio("FactorInvalido", "El factor seleccionado no pertenece a la competencia.")

        # Ponderaciones: un valor >= 0 por cada ítem de la opción y suma 10
        opcion = self.opcion_dao.obtener(d.opcion_respuesta_id)
        if opcion is None:
            raise ErrorNegocio("OpcionInvalida", "La opción de respuesta seleccionada no existe.")
        ids_items = {i.id for i in opcion.items}
        cargadas = {p.item_opcion_id: p.ponderacion for p in d.ponderaciones}
        errores = []
        if set(cargadas) != ids_items or any(v is None for v in cargadas.values()):
            errores.append("Debe ingresar la ponderación de cada opción de respuesta.")
        elif any(v < 0 for v in cargadas.values()):
            errores.append("Las ponderaciones deben ser 0 o positivas.")
        elif abs(sum(cargadas.values()) - SUMA_PONDERACIONES) > 1e-6:
            errores.append(f"Las ponderaciones deben sumar {SUMA_PONDERACIONES} (suman {sum(cargadas.values()):g}).")
        if errores:
            raise ErrorNegocio("PonderacionInvalida", errores[0], detalles=errores)

        # 2.C - la pregunta ya existe para esa competencia y factor (por nombre y por texto)
        existe = self.pregunta_dao.existe(d.factor_id, d.nombre, d.texto, excluir_id)
        repetidos = [etq for clave, etq in (("nombre", "Nombre de la pregunta"), ("texto", "Pregunta")) if existe[clave]]
        if repetidos:
            raise ErrorNegocio(
                "PreguntaExistente",
                f"Ya existen en la competencia \"{factor.competencia.nombre}\" y factor \"{factor.nombre}\".",
                detalles=repetidos,
            )
