"""DTOs (Pydantic) que viajan entre la interfaz y los gestores.

Los nombres respetan los de los diagramas de secuencia:
PreguntaCriteriosDTO, PreguntaDTO, CandidatoCriteriosDTO, CandidatoDTO,
PuestoCriteriosDTO, PuestoDTO, CaracteristicaPuestoDTO, CompetenciaDTO,
CandidatoClaveDTO, ConfiguracionDTO, BloqueDTO, BloqueRespuestasDTO,
RespuestaDTO, PuestoResumenDTO, ItemOrdenMeritoDTO y OrdenDeMeritoDTO.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ------------------------------------------------------------------ Auth (CU001)
class LoginConsultorDTO(DTO):
    usuario: str = Field(max_length=15)
    contrasena: str = Field(max_length=20)


class LoginCandidatoDTO(DTO):
    tipo_documento: str
    nro_documento: str = Field(max_length=20)
    clave: str = Field(max_length=8)


class SesionDTO(DTO):
    token: str
    perfil: str  # "CONSULTOR" | "CANDIDATO"
    nombre: str


# ------------------------------------------------------------------ Catálogos
class FactorDTO(DTO):
    id: int
    nombre: str
    competencia_id: int


class CompetenciaDTO(DTO):
    id: int
    nombre: str


class ItemOpcionDTO(DTO):
    id: int
    orden: int
    descripcion: str


class OpcionRespuestaDTO(DTO):
    id: int
    nombre: str
    items: list[ItemOpcionDTO]


# ------------------------------------------------------------------ CU020 / CU021 / CU022 / CU023
class PreguntaCriteriosDTO(DTO):
    competencia_id: int | None = None
    factor_id: int | None = None
    nombre: str | None = None

    def vacio(self) -> bool:
        return self.competencia_id is None and self.factor_id is None and not (self.nombre or "").strip()


class PreguntaDTO(DTO):
    id: int
    competencia: str
    factor: str
    nombre: str
    texto: str


class PonderacionItemDTO(DTO):
    item_opcion_id: int
    orden: int | None = None
    descripcion: str | None = None
    ponderacion: float | None = None


class PreguntaDetalleDTO(DTO):
    id: int
    competencia_id: int
    factor_id: int
    nombre: str
    texto: str
    descripcion: str | None
    opcion_respuesta_id: int
    ponderaciones: list[PonderacionItemDTO]


class PreguntaAltaDTO(DTO):
    """Datos que ingresa el consultor en la pantalla de alta/modificación de preguntas."""

    competencia_id: int | None = None
    factor_id: int | None = None
    nombre: str | None = None
    texto: str | None = None
    descripcion: str | None = None
    opcion_respuesta_id: int | None = None
    ponderaciones: list[PonderacionItemDTO] = []


# ------------------------------------------------------------------ CU025
class CandidatoCriteriosDTO(DTO):
    apellido: str | None = None
    nombre: str | None = None
    nro_candidato: int | None = None


class CandidatoDTO(DTO):
    id: int
    nro_candidato: int
    apellido: str
    nombre: str
    tipo_documento: str
    nro_documento: str
    email: str | None = None


class PuestoCriteriosDTO(DTO):
    codigo: str | None = None
    nombre: str | None = None
    empresa: str | None = None

    def vacio(self) -> bool:
        return not any((v or "").strip() for v in (self.codigo, self.nombre, self.empresa))


class CaracteristicaPuestoDTO(DTO):
    competencia_id: int
    competencia: str
    ponderacion_minima: float


class PuestoDTO(DTO):
    id: int
    codigo: str
    nombre: str
    empresa: str
    descripcion: str | None = None
    caracteristicas: list[CaracteristicaPuestoDTO] = []


class VerificarCandidatosDTO(DTO):
    candidato_ids: list[int]


class CrearEvaluacionDTO(DTO):
    puesto_id: int
    candidato_ids: list[int]


class CandidatoClaveDTO(DTO):
    apellido: str
    nombre: str
    tipo_documento: str
    nro_documento: str
    clave: str


class EvaluacionCreadaDTO(DTO):
    evaluacion_id: int
    nombre_puesto: str
    fecha_creacion: datetime
    claves: list[CandidatoClaveDTO]


# ------------------------------------------------------------------ CU026
class ConfiguracionDTO(DTO):
    tiempo_maximo_activo_min: int
    tiempo_maximo_cuestionario_min: int
    cantidad_maxima_accesos: int
    cantidad_preguntas_por_bloque: int
    instrucciones: str


class OpcionBloqueDTO(DTO):
    item_opcion_id: int
    descripcion: str


class PreguntaBloqueDTO(DTO):
    respuesta_id: int
    nro_orden: int
    texto: str
    opciones: list[OpcionBloqueDTO]


class BloqueDTO(DTO):
    nro_bloque: int
    total_bloques: int
    es_ultimo: bool
    preguntas: list[PreguntaBloqueDTO]


class EstadoCuestionarioDTO(DTO):
    """Respuesta de obtenerCuestionarioParaCompletar: instrucciones o bloque pendiente."""

    paso: str  # "INSTRUCCIONES" | "BLOQUE"
    instrucciones: str | None = None
    bloque: BloqueDTO | None = None
    puesto: str | None = None


class RespuestaDTO(DTO):
    respuesta_id: int
    item_opcion_id: int | None = None


class BloqueRespuestasDTO(DTO):
    nro_bloque: int
    respuestas: list[RespuestaDTO]


class ResultadoBloqueDTO(DTO):
    completo: bool
    siguiente_bloque: BloqueDTO | None = None
    mensaje: str | None = None


# ------------------------------------------------------------------ CU028
class PuestoResumenDTO(DTO):
    id: int
    codigo: str
    nombre_puesto: str
    empresa: str
    cantidad_candidatos: int
    cantidad_evaluaciones_completas: int


class EvaluacionDTO(DTO):
    id: int
    fecha_creacion: datetime
    estado: str
    cantidad_cuestionarios: int


class OrdenMeritoSolicitudDTO(DTO):
    puesto_id: int
    evaluacion_ids: list[int] = []
    todas: bool = False


class ItemOrdenMeritoDTO(DTO):
    tipo_documento: str
    nro_documento: str
    apellido: str
    nombre: str
    estado_cuestionario: str
    puntaje_total: float | None = None  # sólo para cuestionarios completos (Obs. 1)
    supera_minimos: bool | None = None
    fecha_inicio: datetime | None = None
    fecha_fin: datetime | None = None
    ultimo_ingreso: datetime | None = None
    cantidad_accesos: int = 0
    puntajes_competencia: dict[str, float] = {}


class GrupoEstadoDTO(DTO):
    estado: str
    candidatos: list[ItemOrdenMeritoDTO]


class OrdenDeMeritoDTO(DTO):
    puesto: PuestoDTO
    evaluaciones: list[int]
    fecha_emision: datetime
    orden_merito: list[ItemOrdenMeritoDTO]  # completos que superan mínimos, desc. por puntaje
    no_superan_minimos: list[ItemOrdenMeritoDTO]  # completos que no alcanzan algún mínimo
    otros_estados: list[GrupoEstadoDTO]  # resto agrupado por estado del cuestionario
