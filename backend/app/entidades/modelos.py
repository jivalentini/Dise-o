"""Entidades del dominio (capa de entidades), mapeadas con SQLAlchemy 2.0.

Los nombres siguen el diagrama de clases / DER del TP:
Competencia, Factor, Pregunta, OpcionRespuesta, ItemOpcion, PonderacionOpcion,
Puesto, CaracteristicaPuesto, Candidato, Evaluacion, Cuestionario,
BloqueCuestionario, RespuestaCandidato, PuntajeFactorLogrado,
PuntajeCompetenciaLogrado, RegistroAuditoria y ParametroConfiguracion.
"""
from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def ahora() -> datetime:
    return datetime.now()


# --------------------------------------------------------------------------- #
# Enumeraciones
# --------------------------------------------------------------------------- #
class EstadoCuestionario(str, enum.Enum):
    ACTIVO = "Activo"
    EN_PROCESO = "En Proceso"
    COMPLETO = "Completo"
    INCOMPLETO = "Incompleto"
    SIN_CONTESTAR = "Sin Contestar"


class EstadoEvaluacion(str, enum.Enum):
    ACTIVA = "Activa"
    FINALIZADA = "Finalizada"


class EstadoBloque(str, enum.Enum):
    PENDIENTE = "Pendiente"
    RESPONDIDO = "Respondido"


class TipoDocumento(str, enum.Enum):
    DNI = "DNI"
    LE = "LE"
    LC = "LC"
    PASAPORTE = "PASAPORTE"


# --------------------------------------------------------------------------- #
# Modelo de evaluación: Competencia -> Factor -> Pregunta -> Opciones
# --------------------------------------------------------------------------- #
class Competencia(Base):
    __tablename__ = "competencia"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)
    descripcion: Mapped[str | None] = mapped_column(String(300))
    activa: Mapped[bool] = mapped_column(Boolean, default=True)

    factores: Mapped[list[Factor]] = relationship(back_populates="competencia", order_by="Factor.nro_orden")


class Factor(Base):
    __tablename__ = "factor"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20))
    nombre: Mapped[str] = mapped_column(String(100))
    descripcion: Mapped[str | None] = mapped_column(String(300))
    nro_orden: Mapped[int] = mapped_column(Integer, default=1)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    competencia_id: Mapped[int] = mapped_column(ForeignKey("competencia.id"))

    competencia: Mapped[Competencia] = relationship(back_populates="factores")
    preguntas: Mapped[list[Pregunta]] = relationship(back_populates="factor")


class OpcionRespuesta(Base):
    """Conjunto reutilizable de opciones (ej.: Verdadero/Falso, Malo..Excelente)."""

    __tablename__ = "opcion_respuesta"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)
    descripcion: Mapped[str | None] = mapped_column(String(300))

    items: Mapped[list[ItemOpcion]] = relationship(
        back_populates="opcion_respuesta", order_by="ItemOpcion.orden", cascade="all, delete-orphan"
    )


class ItemOpcion(Base):
    __tablename__ = "item_opcion"

    id: Mapped[int] = mapped_column(primary_key=True)
    orden: Mapped[int] = mapped_column(Integer)
    descripcion: Mapped[str] = mapped_column(String(300))
    opcion_respuesta_id: Mapped[int] = mapped_column(ForeignKey("opcion_respuesta.id"))

    opcion_respuesta: Mapped[OpcionRespuesta] = relationship(back_populates="items")


class Pregunta(Base):
    __tablename__ = "pregunta"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(300))
    texto: Mapped[str] = mapped_column(String(300))
    descripcion: Mapped[str | None] = mapped_column(String(300))
    activa: Mapped[bool] = mapped_column(Boolean, default=True)  # baja lógica (CU023)
    fecha_baja: Mapped[datetime | None] = mapped_column(DateTime)
    factor_id: Mapped[int] = mapped_column(ForeignKey("factor.id"))
    opcion_respuesta_id: Mapped[int] = mapped_column(ForeignKey("opcion_respuesta.id"))

    factor: Mapped[Factor] = relationship(back_populates="preguntas")
    opcion_respuesta: Mapped[OpcionRespuesta] = relationship()
    ponderaciones: Mapped[list[PonderacionOpcion]] = relationship(
        back_populates="pregunta", cascade="all, delete-orphan"
    )


class PonderacionOpcion(Base):
    """Ponderación que una pregunta le asigna a cada ítem de su opción de respuesta.

    La suma de las ponderaciones de una pregunta debe ser 10 (CU021).
    """

    __tablename__ = "ponderacion_opcion"
    __table_args__ = (UniqueConstraint("pregunta_id", "item_opcion_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ponderacion: Mapped[float] = mapped_column(Float)
    pregunta_id: Mapped[int] = mapped_column(ForeignKey("pregunta.id"))
    item_opcion_id: Mapped[int] = mapped_column(ForeignKey("item_opcion.id"))

    pregunta: Mapped[Pregunta] = relationship(back_populates="ponderaciones")
    item_opcion: Mapped[ItemOpcion] = relationship()


# --------------------------------------------------------------------------- #
# Puestos
# --------------------------------------------------------------------------- #
class Puesto(Base):
    __tablename__ = "puesto"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(50), unique=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)
    descripcion: Mapped[str | None] = mapped_column(String(300))
    empresa: Mapped[str] = mapped_column(String(100))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    caracteristicas: Mapped[list[CaracteristicaPuesto]] = relationship(
        back_populates="puesto", cascade="all, delete-orphan"
    )


class CaracteristicaPuesto(Base):
    """Competencia requerida por un puesto y su ponderación mínima (0 a 10)."""

    __tablename__ = "caracteristica_puesto"
    __table_args__ = (UniqueConstraint("puesto_id", "competencia_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ponderacion_minima: Mapped[float] = mapped_column(Float)
    puesto_id: Mapped[int] = mapped_column(ForeignKey("puesto.id"))
    competencia_id: Mapped[int] = mapped_column(ForeignKey("competencia.id"))

    puesto: Mapped[Puesto] = relationship(back_populates="caracteristicas")
    competencia: Mapped[Competencia] = relationship()


# --------------------------------------------------------------------------- #
# Candidatos, evaluaciones y cuestionarios
# --------------------------------------------------------------------------- #
class Candidato(Base):
    __tablename__ = "candidato"
    __table_args__ = (UniqueConstraint("tipo_documento", "nro_documento"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nro_candidato: Mapped[int] = mapped_column(Integer, unique=True)
    apellido: Mapped[str] = mapped_column(String(100))
    nombre: Mapped[str] = mapped_column(String(100))
    tipo_documento: Mapped[TipoDocumento] = mapped_column(Enum(TipoDocumento, native_enum=False))
    nro_documento: Mapped[str] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(150))

    cuestionarios: Mapped[list[Cuestionario]] = relationship(back_populates="candidato")


class Evaluacion(Base):
    __tablename__ = "evaluacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    estado: Mapped[EstadoEvaluacion] = mapped_column(
        Enum(EstadoEvaluacion, native_enum=False), default=EstadoEvaluacion.ACTIVA
    )
    consultor: Mapped[str | None] = mapped_column(String(15))
    puesto_id: Mapped[int] = mapped_column(ForeignKey("puesto.id"))

    puesto: Mapped[Puesto] = relationship()
    cuestionarios: Mapped[list[Cuestionario]] = relationship(back_populates="evaluacion")


class Cuestionario(Base):
    __tablename__ = "cuestionario"

    id: Mapped[int] = mapped_column(primary_key=True)
    clave_ingreso: Mapped[str] = mapped_column(String(8))
    estado: Mapped[EstadoCuestionario] = mapped_column(
        Enum(EstadoCuestionario, native_enum=False), default=EstadoCuestionario.ACTIVO
    )
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    fecha_inicio: Mapped[datetime | None] = mapped_column(DateTime)
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime)
    ultimo_ingreso: Mapped[datetime | None] = mapped_column(DateTime)
    fecha_cambio_estado: Mapped[datetime | None] = mapped_column(DateTime)
    cantidad_accesos: Mapped[int] = mapped_column(Integer, default=0)
    evaluacion_id: Mapped[int] = mapped_column(ForeignKey("evaluacion.id"))
    candidato_id: Mapped[int] = mapped_column(ForeignKey("candidato.id"))

    evaluacion: Mapped[Evaluacion] = relationship(back_populates="cuestionarios")
    candidato: Mapped[Candidato] = relationship(back_populates="cuestionarios")
    bloques: Mapped[list[BloqueCuestionario]] = relationship(
        back_populates="cuestionario", cascade="all, delete-orphan", order_by="BloqueCuestionario.nro_bloque"
    )
    puntajes_factor: Mapped[list[PuntajeFactorLogrado]] = relationship(
        back_populates="cuestionario", cascade="all, delete-orphan"
    )
    puntajes_competencia: Mapped[list[PuntajeCompetenciaLogrado]] = relationship(
        back_populates="cuestionario", cascade="all, delete-orphan"
    )


class BloqueCuestionario(Base):
    __tablename__ = "bloque_cuestionario"

    id: Mapped[int] = mapped_column(primary_key=True)
    nro_bloque: Mapped[int] = mapped_column(Integer)
    estado: Mapped[EstadoBloque] = mapped_column(Enum(EstadoBloque, native_enum=False), default=EstadoBloque.PENDIENTE)
    cuestionario_id: Mapped[int] = mapped_column(ForeignKey("cuestionario.id"))

    cuestionario: Mapped[Cuestionario] = relationship(back_populates="bloques")
    respuestas: Mapped[list[RespuestaCandidato]] = relationship(
        back_populates="bloque", cascade="all, delete-orphan", order_by="RespuestaCandidato.nro_orden"
    )


class RespuestaCandidato(Base):
    __tablename__ = "respuesta_candidato"

    id: Mapped[int] = mapped_column(primary_key=True)
    nro_orden: Mapped[int] = mapped_column(Integer)
    bloque_id: Mapped[int] = mapped_column(ForeignKey("bloque_cuestionario.id"))
    pregunta_id: Mapped[int] = mapped_column(ForeignKey("pregunta.id"))
    item_opcion_id: Mapped[int | None] = mapped_column(ForeignKey("item_opcion.id"))

    bloque: Mapped[BloqueCuestionario] = relationship(back_populates="respuestas")
    pregunta: Mapped[Pregunta] = relationship()
    item_opcion: Mapped[ItemOpcion | None] = relationship()


class PuntajeFactorLogrado(Base):
    __tablename__ = "puntaje_factor_logrado"

    id: Mapped[int] = mapped_column(primary_key=True)
    puntaje: Mapped[float] = mapped_column(Float)
    cuestionario_id: Mapped[int] = mapped_column(ForeignKey("cuestionario.id"))
    factor_id: Mapped[int] = mapped_column(ForeignKey("factor.id"))

    cuestionario: Mapped[Cuestionario] = relationship(back_populates="puntajes_factor")
    factor: Mapped[Factor] = relationship()


class PuntajeCompetenciaLogrado(Base):
    __tablename__ = "puntaje_competencia_logrado"

    id: Mapped[int] = mapped_column(primary_key=True)
    puntaje: Mapped[float] = mapped_column(Float)
    cuestionario_id: Mapped[int] = mapped_column(ForeignKey("cuestionario.id"))
    competencia_id: Mapped[int] = mapped_column(ForeignKey("competencia.id"))

    cuestionario: Mapped[Cuestionario] = relationship(back_populates="puntajes_competencia")
    competencia: Mapped[Competencia] = relationship()


# --------------------------------------------------------------------------- #
# Soporte: auditoría y repositorio de configuración
# --------------------------------------------------------------------------- #
class RegistroAuditoria(Base):
    __tablename__ = "registro_auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    usuario: Mapped[str] = mapped_column(String(15))
    accion: Mapped[str] = mapped_column(String(50))
    entidad: Mapped[str] = mapped_column(String(50))
    entidad_id: Mapped[int] = mapped_column(Integer)
    detalle: Mapped[str | None] = mapped_column(Text)


class ParametroConfiguracion(Base):
    """Repositorio de configuraciones del sistema (instrucciones y parámetros de CU026)."""

    __tablename__ = "parametro_configuracion"

    clave: Mapped[str] = mapped_column(String(60), primary_key=True)
    valor: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str | None] = mapped_column(String(300))
