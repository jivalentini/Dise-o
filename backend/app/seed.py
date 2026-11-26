"""Datos de ejemplo para probar los CU 020, 023, 025, 026 y 028.

Uso:
    python -m app.seed              # carga datos sólo si la base está vacía
    python -m app.seed --reiniciar  # BORRA todas las tablas y vuelve a cargar los datos
"""
import random
import sys
import unicodedata
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dao.repositorio_configuracion_dao import RepositorioConfiguracionDAO
from app.database import Base, SessionLocal, crear_tablas, engine
from app.dto.dtos import BloqueRespuestasDTO, RespuestaDTO
from app.entidades.modelos import (
    Candidato,
    CaracteristicaPuesto,
    Competencia,
    Cuestionario,
    EstadoCuestionario,
    Factor,
    ItemOpcion,
    OpcionRespuesta,
    PonderacionOpcion,
    Pregunta,
    Puesto,
    RespuestaCandidato,
    TipoDocumento,
)
from app.gestores.gestor_evaluaciones import GestorEvaluaciones

OPCIONES = {
    "VERDADERO / FALSO": ["VERDADERO", "FALSO"],
    "ESCALA DE ACUERDO": [
        "TOTALMENTE EN DESACUERDO",
        "EN DESACUERDO",
        "NI DE ACUERDO NI EN DESACUERDO",
        "DE ACUERDO",
        "TOTALMENTE DE ACUERDO",
    ],
    "FRECUENCIA": ["NUNCA", "A VECES", "FRECUENTEMENTE", "SIEMPRE"],
    "CALIFICACIÓN": ["MALO", "REGULAR", "BUENO", "MUY BUENO", "EXCELENTE"],
}
# Ponderaciones por opción (siempre suman 10)
PONDERACION = {
    ("VERDADERO / FALSO", "V"): [10, 0],
    ("VERDADERO / FALSO", "F"): [0, 10],
    ("ESCALA DE ACUERDO", "+"): [0, 0, 1, 3, 6],
    ("ESCALA DE ACUERDO", "-"): [6, 3, 1, 0, 0],
    ("FRECUENCIA", "+"): [0, 1, 3, 6],
    ("FRECUENCIA", "-"): [6, 3, 1, 0],
    ("CALIFICACIÓN", "+"): [0, 0, 1, 3, 6],
}

# competencia -> factor -> [(nombre, texto, opcion, sentido)]
MODELO = {
    ("GP", "GESTIÓN DE PROYECTOS", "Competencia técnica sobre administración de proyectos."): {
        "GESTIÓN DEL ALCANCE": [
            ("WBS Y ALCANCE", "¿LA DESCOMPOSICIÓN DE LA ESTRUCTURA DE TRABAJO (WBS) FORMA PARTE DE LA DEFINICIÓN DEL ALCANCE?", "VERDADERO / FALSO", "V"),
            ("LÍNEA BASE DE REQUERIMIENTOS", "¿CUANDO SE DEFINE UN ALCANCE, DEBE DEFINIRSE UNA LÍNEA BASE DE LOS REQUERIMIENTOS?", "VERDADERO / FALSO", "V"),
            ("CAMBIOS DE ALCANCE", "¿ES CORRECTO INCORPORAR CAMBIOS DE ALCANCE SIN UN PROCESO FORMAL DE CONTROL DE CAMBIOS?", "VERDADERO / FALSO", "F"),
        ],
        "GESTIÓN DEL TIEMPO": [
            ("ACTIVIDAD FIN A COMIENZO", "EN UN CRONOGRAMA, ¿UNA ACTIVIDAD \"FIN A COMIENZO\" NO PUEDE INICIAR HASTA QUE TERMINE SU PREDECESORA?", "VERDADERO / FALSO", "V"),
            ("VALOR GANADO", "¿LA METODOLOGÍA DE \"VALOR GANADO\" PERMITE PREDECIR CUÁNTO DINERO SE GASTARÁ SEGÚN EL AVANCE A LA FECHA?", "VERDADERO / FALSO", "V"),
            ("CAMINO CRÍTICO", "¿UNA DEMORA EN UNA ACTIVIDAD DEL CAMINO CRÍTICO NO AFECTA LA FECHA DE FIN DEL PROYECTO?", "VERDADERO / FALSO", "F"),
        ],
        "GESTIÓN DE COSTOS": [
            ("RESERVA DE CONTINGENCIA", "¿LA RESERVA DE CONTINGENCIA SE UTILIZA PARA RIESGOS IDENTIFICADOS?", "VERDADERO / FALSO", "V"),
            ("ESTIMACIÓN ANÁLOGA", "¿LA ESTIMACIÓN ANÁLOGA ES MÁS PRECISA QUE LA ESTIMACIÓN ASCENDENTE?", "VERDADERO / FALSO", "F"),
        ],
    },
    ("LE", "LEALTAD", "Competencia actitudinal."): {
        "CREDIBILIDAD": [
            ("CONFIANZA PROFESIONAL", "SOY DIGNO DE CONFIANZA PORQUE MIS HECHOS PROFESIONALES LO DEMUESTRAN.", "ESCALA DE ACUERDO", "+"),
            ("INTEGRIDAD", "CUMPLO DE MANERA ÍNTEGRA CON LO QUE SE ME PIDE EN EL TRABAJO.", "ESCALA DE ACUERDO", "+"),
            ("PROMESAS INCUMPLIDAS", "CON FRECUENCIA ASUMO COMPROMISOS QUE LUEGO NO PUEDO CUMPLIR.", "ESCALA DE ACUERDO", "-"),
        ],
        "COMPROMISO": [
            ("OBJETIVOS COLECTIVOS", "¿CON QUÉ FRECUENCIA PRIORIZÁS LOS OBJETIVOS DEL EQUIPO POR SOBRE LOS PROPIOS?", "FRECUENCIA", "+"),
            ("PROYECTOS ESTRATÉGICOS", "CUANDO ME ASIGNAN PROYECTOS ESTRATÉGICOS ME HAGO CARGO DE ELLOS TOTALMENTE.", "ESCALA DE ACUERDO", "+"),
            ("RESGUARDO DE INFORMACIÓN", "¿CON QUÉ FRECUENCIA COMPARTÍS INFORMACIÓN CONFIDENCIAL DE LA EMPRESA FUERA DE ELLA?", "FRECUENCIA", "-"),
        ],
    },
    ("TE", "TRABAJO EN EQUIPO", "Competencia actitudinal."): {
        "COLABORACIÓN": [
            ("AYUDA A COMPAÑEROS", "¿CON QUÉ FRECUENCIA OFRECÉS AYUDA A COMPAÑEROS SIN QUE TE LO PIDAN?", "FRECUENCIA", "+"),
            ("CONOCIMIENTO COMPARTIDO", "COMPARTO LO QUE APRENDO PARA QUE TODO EL EQUIPO MEJORE.", "ESCALA DE ACUERDO", "+"),
            ("TRABAJO INDIVIDUAL", "PREFIERO RESOLVER TODO SOLO AUNQUE EL EQUIPO PUEDA APORTAR.", "ESCALA DE ACUERDO", "-"),
        ],
        "COMUNICACIÓN": [
            ("ESCUCHA ACTIVA", "¿CÓMO CALIFICARÍAS TU CAPACIDAD DE ESCUCHAR OPINIONES DISTINTAS A LA TUYA?", "CALIFICACIÓN", "+"),
            ("FEEDBACK", "¿CON QUÉ FRECUENCIA PEDÍS FEEDBACK SOBRE TU TRABAJO?", "FRECUENCIA", "+"),
        ],
    },
    ("PB", "PROGRAMACIÓN BACKEND", "Competencia técnica."): {
        "BASES DE DATOS": [
            ("NORMALIZACIÓN 3FN", "¿UNA TABLA EN TERCERA FORMA NORMAL PUEDE TENER DEPENDENCIAS TRANSITIVAS?", "VERDADERO / FALSO", "F"),
            ("ÍNDICES", "¿UN ÍNDICE PUEDE MEJORAR LAS LECTURAS Y EMPEORAR LAS ESCRITURAS?", "VERDADERO / FALSO", "V"),
            ("TRANSACCIONES ACID", "¿LA \"I\" DE ACID SIGNIFICA ISOLATION (AISLAMIENTO)?", "VERDADERO / FALSO", "V"),
        ],
        "DISEÑO DE APIS": [
            ("IDEMPOTENCIA PUT", "¿EL MÉTODO HTTP PUT ES IDEMPOTENTE?", "VERDADERO / FALSO", "V"),
            ("CÓDIGO 201", "¿EL CÓDIGO HTTP 201 INDICA QUE EL RECURSO FUE CREADO?", "VERDADERO / FALSO", "V"),
            ("GET CON EFECTOS", "¿ES BUENA PRÁCTICA QUE UN GET MODIFIQUE DATOS EN EL SERVIDOR?", "VERDADERO / FALSO", "F"),
        ],
    },
    ("LI", "LIDERAZGO", "Competencia actitudinal (sin preguntas suficientes: sirve para probar CU025 9.A)."): {
        "TOMA DE DECISIONES": [
            ("DECISIONES BAJO PRESIÓN", "¿CÓMO CALIFICARÍAS TU CAPACIDAD DE DECIDIR BAJO PRESIÓN?", "CALIFICACIÓN", "+"),
        ],
    },
}

PUESTOS = [
    ("DEV-BE-SR", "DESARROLLADOR BACKEND SR", "TECHCORP SA", {"PROGRAMACIÓN BACKEND": 5, "TRABAJO EN EQUIPO": 4, "LEALTAD": 3}),
    ("QA-01", "ANALISTA QA", "TECHCORP SA", {"TRABAJO EN EQUIPO": 5, "GESTIÓN DE PROYECTOS": 4}),
    ("PM-02", "COORDINADOR DE PROYECTOS", "LOGÍSTICA SANTA FE", {"GESTIÓN DE PROYECTOS": 5, "LEALTAD": 5, "TRABAJO EN EQUIPO": 5}),
    ("PM-01", "LÍDER DE PROYECTOS IT", "BANCO DEL SUR", {"GESTIÓN DE PROYECTOS": 6, "LIDERAZGO": 5}),
]

DESCRIPCIONES = {
    "DEV-BE-SR": "DESARROLLO DE SERVICIOS Y APIS PARA LA PLATAFORMA.",
    "QA-01": "TESTING MANUAL Y AUTOMATIZADO DE APLICACIONES.",
    "PM-02": "COORDINACIÓN DE PROYECTOS LOGÍSTICOS.",
    "PM-01": "LIDERAZGO DE PROYECTOS DE TECNOLOGÍA.",
}

CANDIDATOS = [
    ("GÓMEZ", "LUCÍA", "30111222"),
    ("PÉREZ", "MARTÍN", "30222333"),
    ("RODRÍGUEZ", "SOFÍA", "31333444"),
    ("FERNÁNDEZ", "JUAN", "32444555"),
    ("LÓPEZ", "VALENTINA", "33555666"),
    ("MARTÍNEZ", "TOMÁS", "34666777"),
    ("GARCÍA", "CAMILA", "35777888"),
    ("SÁNCHEZ", "FACUNDO", "36888999"),
    ("ROMERO", "AGUSTINA", "37999000"),
    ("DÍAZ", "NICOLÁS", "38000111"),
    ("TORRES", "MILAGROS", "38111222"),
    ("ÁLVAREZ", "SANTIAGO", "39222333"),
    ("RUIZ", "JULIETA", "40333444"),
    ("BENÍTEZ", "IGNACIO", "41444555"),
]


def _email(nombre: str, apellido: str) -> str:
    sin_tildes = lambda t: unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return f"{sin_tildes(nombre)}.{sin_tildes(apellido)}@mail.com"


def _modelo(db: Session) -> None:
    opciones = {}
    for nombre, items in OPCIONES.items():
        o = OpcionRespuesta(nombre=nombre, items=[ItemOpcion(orden=i, descripcion=d) for i, d in enumerate(items, 1)])
        db.add(o)
        opciones[nombre] = o
    db.flush()

    for (codigo, nombre, desc), factores in MODELO.items():
        comp = Competencia(codigo=codigo, nombre=nombre, descripcion=desc)
        db.add(comp)
        for orden, (nombre_factor, preguntas) in enumerate(factores.items(), 1):
            factor = Factor(codigo=f"{codigo}-{orden}", nombre=nombre_factor, nro_orden=orden, competencia=comp)
            db.add(factor)
            for nombre_p, texto, opcion, sentido in preguntas:
                o = opciones[opcion]
                pesos = PONDERACION[(opcion, sentido)]
                db.add(
                    Pregunta(
                        nombre=nombre_p,
                        texto=texto,
                        factor=factor,
                        opcion_respuesta=o,
                        ponderaciones=[PonderacionOpcion(item_opcion=i, ponderacion=p) for i, p in zip(o.items, pesos)],
                    )
                )
    db.flush()

    competencias = {c.nombre: c for c in db.scalars(select(Competencia))}
    for codigo, nombre, empresa, requeridas in PUESTOS:
        db.add(
            Puesto(
                codigo=codigo,
                nombre=nombre,
                empresa=empresa,
                descripcion=DESCRIPCIONES.get(codigo),
                caracteristicas=[CaracteristicaPuesto(competencia=competencias[c], ponderacion_minima=m) for c, m in requeridas.items()],
            )
        )
    for nro, (ap, no, dni) in enumerate(CANDIDATOS, start=1001):
        db.add(Candidato(nro_candidato=nro, apellido=ap, nombre=no, tipo_documento=TipoDocumento.DNI, nro_documento=dni, email=_email(no, ap)))
    db.flush()


def _responder(db: Session, gestor: GestorEvaluaciones, candidato_id: int, habilidad: float, bloques: int | None = None) -> None:
    """Simula a un candidato contestando. habilidad: probabilidad de elegir la mejor opción."""
    bloque = gestor.armar_cuestionario(candidato_id)
    respondidos = 0
    while bloque is not None and (bloques is None or respondidos < bloques):
        respuestas = []
        for p in bloque.preguntas:
            r = db.get(RespuestaCandidato, p.respuesta_id)
            pond = sorted(r.pregunta.ponderaciones, key=lambda x: x.ponderacion, reverse=True)
            elegido = pond[0] if random.random() < habilidad else random.choice(pond)
            respuestas.append(RespuestaDTO(respuesta_id=p.respuesta_id, item_opcion_id=elegido.item_opcion_id))
        resultado = gestor.registrar_respuesta_bloque(candidato_id, BloqueRespuestasDTO(nro_bloque=bloque.nro_bloque, respuestas=respuestas))
        respondidos += 1
        bloque = resultado.siguiente_bloque


def _evaluaciones_demo(db: Session) -> None:
    random.seed(2026)
    gestor = GestorEvaluaciones(db)
    puestos = {p.codigo: p for p in db.scalars(select(Puesto))}
    cand = {c.nro_documento: c for c in db.scalars(select(Candidato))}

    # --- Evaluación 1 de DEV-BE-SR: varios estados para probar el orden de mérito (CU028)
    ids = [cand[d].id for d in ("31333444", "32444555", "33555666", "34666777", "35777888", "36888999", "37999000")]
    ev1 = gestor.crear_evaluacion(puestos["DEV-BE-SR"].id, ids, "CONSULTOR")
    hace = datetime.now() - timedelta(days=6)
    for c in db.scalars(select(Cuestionario).where(Cuestionario.evaluacion_id == ev1.evaluacion_id)):
        c.fecha_creacion = hace
    db.commit()
    for dni, habilidad in (("31333444", 0.95), ("32444555", 0.8), ("33555666", 0.55), ("34666777", 0.25)):
        c = cand[dni]
        q = gestor.cuestionario_dao.obtener_activo_o_en_proceso(c)
        q.fecha_creacion = datetime.now()  # dentro del tiempo activo para poder armarlo
        q.cantidad_accesos = random.randint(1, 3)
        db.commit()
        _responder(db, gestor, c.id, habilidad)
        q.fecha_inicio = hace + timedelta(hours=1)
        q.fecha_fin = q.fecha_inicio + timedelta(minutes=random.randint(20, 70))
        q.fecha_creacion = hace
        db.commit()
    # incompleto: respondió un bloque y no volvió
    c = cand["35777888"]
    q = gestor.cuestionario_dao.obtener_activo_o_en_proceso(c)
    q.fecha_creacion, q.cantidad_accesos, q.ultimo_ingreso = datetime.now(), 2, hace + timedelta(hours=2)
    db.commit()
    _responder(db, gestor, c.id, 0.7, bloques=1)
    q.fecha_inicio = hace + timedelta(hours=2)
    q.fecha_creacion = hace
    gestor.cuestionario_dao.actualizar_estado(q, EstadoCuestionario.INCOMPLETO)
    # sin contestar: nunca ingresó
    q = gestor.cuestionario_dao.obtener_activo_o_en_proceso(cand["36888999"])
    gestor.cuestionario_dao.actualizar_estado(q, EstadoCuestionario.SIN_CONTESTAR)
    # el último (37999000) queda Activo dentro de la evaluación vieja -> se vuelve a fecha actual
    q = gestor.cuestionario_dao.obtener_activo_o_en_proceso(cand["37999000"])
    q.fecha_creacion = datetime.now()
    db.commit()

    # --- Evaluación 2 de DEV-BE-SR (otra tanda) con 2 completos
    ev2 = gestor.crear_evaluacion(puestos["DEV-BE-SR"].id, [cand["38000111"].id, cand["38111222"].id], "CONSULTOR")
    for dni, habilidad in (("38000111", 0.9), ("38111222", 0.6)):
        q = gestor.cuestionario_dao.obtener_activo_o_en_proceso(cand[dni])
        q.cantidad_accesos = 1
        db.commit()
        _responder(db, gestor, cand[dni].id, habilidad)
        q.fecha_inicio = datetime.now() - timedelta(days=1, hours=random.randint(1, 5))
        q.fecha_fin = q.fecha_inicio + timedelta(minutes=random.randint(25, 60))
        db.commit()

    # --- Evaluación de PM-02 con los dos candidatos de prueba para CU026 (claves conocidas)
    gestor.crear_evaluacion(puestos["PM-02"].id, [cand["30111222"].id, cand["30222333"].id], "CONSULTOR")
    q_activo = gestor.cuestionario_dao.obtener_activo_o_en_proceso(cand["30111222"])
    q_activo.clave_ingreso = "DEMO2026"
    q_proc = gestor.cuestionario_dao.obtener_activo_o_en_proceso(cand["30222333"])
    q_proc.clave_ingreso = "PROC2026"
    db.commit()
    _responder(db, gestor, cand["30222333"].id, 0.8, bloques=1)  # queda "En Proceso"
    _ = ev2


def cargar_datos_ejemplo(forzar: bool = False) -> bool:
    db = SessionLocal()
    try:
        RepositorioConfiguracionDAO(db).asegurar_valores_por_defecto()
        db.commit()
        if not forzar and db.scalar(select(Competencia.id).limit(1)) is not None:
            return False
        _modelo(db)
        db.commit()
        _evaluaciones_demo(db)
        db.commit()
        return True
    finally:
        db.close()


if __name__ == "__main__":
    if "--reiniciar" in sys.argv:
        Base.metadata.drop_all(bind=engine)
    crear_tablas()
    cargado = cargar_datos_ejemplo()
    print("Datos de ejemplo cargados." if cargado else "La base ya tenía datos: no se cargó nada.")
