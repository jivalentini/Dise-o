# 1. Arquitectura y diseño

## 1.1 Vista general

La implementación respeta el **diagrama de despliegue de la etapa 6**. Es una arquitectura cliente-servidor de tres capas: el cliente es un navegador ("thin client") y el servidor de aplicación contiene las capas de Interfaz, Negocio (Gestores) y Datos (DAOs).

```
 PC Cliente (Consultor / Candidato)          Servidor de Aplicación                      Servidor de BD
┌──────────────────────────────┐   HTTPS   ┌─────────────────────────────────────┐ TCP  ┌──────────────┐
│ Navegador                    │──────────▶│ Capa de Interfaz   app/interfaz/     │─────▶│ PostgreSQL 16│
│  React + Vite (frontend/)    │  /api/*   │ Capa de Negocio    app/gestores/     │      └──────────────┘
└──────────────────────────────┘   JSON    │ Capa de Datos      app/dao/          │
                                           │   entidades/ · dto/                  │ LDAP ┌──────────────┐
                                           │ Infraestructura    app/infraestructura/├────▶│ LDAP org.    │
                                           └─────────────────────────────────────┘      └──────────────┘
                                                     │ REST (esqueletos)  ──▶ Servicio IA · Sistema de Candidatos y CV
                                                     │ Impresión          ──▶ navegador (window.print)
```

| Nodo del diagrama de despliegue | Implementación |
|---|---|
| PC Cliente – Consultor / Candidato | Navegador con la SPA de `frontend/` |
| Capa de Interfaz (páginas / controladores web) | Páginas React (`frontend/src/pages`) y controladores FastAPI (`backend/app/interfaz`) |
| Capa de Negocio (Gestores) | `backend/app/gestores` |
| Capa de Datos (DAOs) | `backend/app/dao` |
| Servidor de BD | PostgreSQL 16 (`docker-compose.yml`) |
| Servidor LDAP de la organización | `infraestructura/ldap_cliente.py` (modo `mock` o `real`) |
| Servicio de IA (GenAI) | `infraestructura/ia_cliente.py`: esqueleto (CU009/CU033 fuera de alcance) |
| Sistema de Gestión de Candidatos y CV | `infraestructura/candidatos_cliente.py`: esqueleto (CU006/CU007 fuera de alcance) |
| Impresora | `infraestructura/impresora_cliente.py`: esqueleto. CU028 imprime desde el navegador, con una hoja de estilos de impresión. |

## 1.2 Responsabilidades por capa

- **Interfaz (`interfaz/`)**: recibe la petición HTTP, arma el DTO de entrada, delega en **un** gestor y devuelve el DTO de salida. No tiene reglas de negocio ni accede a DAOs.
- **Gestores (`gestores/`)**: implementan los mensajes de los diagramas de secuencia (`buscarPregunta`, `darBajaPregunta`, `crearEvaluacion`, `armarCuestionario`, `generarOrdenMerito`, etc.). Validan las reglas de negocio, coordinan los DAOs, crean las entidades y manejan la transacción (`commit`). Ante un flujo alternativo lanzan `ErrorNegocio(codigo, mensaje, detalles)`, que la interfaz traduce a una respuesta HTTP con JSON `{codigo, mensaje, detalles}`.
- **DAOs (`dao/`)**: encapsulan las consultas SQLAlchemy. Un DAO por entidad raíz, como en los diagramas: `PreguntaDAO`, `FactorDAO`, `CompetenciaDAO`, `OpcionRespuestaDAO`, `CandidatoDAO`, `PuestoDAO`, `EvaluacionDAO`, `CuestionarioDAO`, `RegistroAuditoriaDAO` y `RepositorioConfiguracionDAO`.
- **Entidades (`entidades/modelos.py`)**: clases del dominio mapeadas al modelo relacional.
- **DTOs (`dto/dtos.py`)**: objetos de transferencia con los mismos nombres que en los diagramas (`PreguntaCriteriosDTO`, `PuestoResumenDTO`, `ItemOrdenMeritoDTO`, `OrdenDeMeritoDTO`, `BloqueDTO`, etc.).

### Gestores

| Gestor | CU | Métodos principales |
|---|---|---|
| `GestorAutenticacion` | CU001 | `autenticar_consultor`, `autenticar_candidato` |
| `GestorPreguntas` | CU020–CU023 | `buscar_pregunta`, `obtener_pregunta`, `dar_alta_pregunta`, `modificar_pregunta`, `dar_baja_pregunta` |
| `GestorCompetencias` · `GestorFactores` · `GestorOpcionesRespuesta` | CU021 | `listar_competencias`, `listar_factores`, `listar_opciones` |
| `GestorCandidatos` | CU025 | `buscar_candidato` |
| `GestorPuestos` | CU025, CU028 | `buscar_puesto`, `buscar_puesto_con_resumen` |
| `GestorEvaluaciones` | CU025, CU026, CU028 | `verificar_candidatos`, `validar_competencias_evaluables`, `crear_evaluacion`, `exportar_claves`, `obtener_cuestionario_para_completar`, `armar_cuestionario`, `registrar_respuesta_bloque`, `calcular_resultados_cuestionario`, `obtener_evaluaciones_puesto`, `generar_orden_merito` |

En Python se usa la convención `snake_case`; el equivalente de cada nombre de los diagramas está en [04-trazabilidad.md](04-trazabilidad.md).

## 1.3 Modelo de datos

Las tablas se crean automáticamente con `Base.metadata.create_all()` al iniciar el backend.

| Tabla | Descripción | Relaciones |
|---|---|---|
| `competencia` | Competencia técnica o actitudinal | 1‑N `factor` |
| `factor` | Factor de una competencia | N‑1 `competencia`, 1‑N `pregunta` |
| `opcion_respuesta` | Conjunto de opciones reutilizable (ej. Verdadero/Falso) | 1‑N `item_opcion` |
| `item_opcion` | Opción con su orden y descripción | N‑1 `opcion_respuesta` |
| `pregunta` | Pregunta de un factor. `activa=false` indica baja lógica | N‑1 `factor`, N‑1 `opcion_respuesta`, 1‑N `ponderacion_opcion` |
| `ponderacion_opcion` | Ponderación que la pregunta le da a cada ítem (suman 10) | N‑1 `pregunta`, N‑1 `item_opcion` |
| `puesto` | Puesto o función de una empresa | 1‑N `caracteristica_puesto` |
| `caracteristica_puesto` | Competencia requerida y su ponderación mínima | N‑1 `puesto`, N‑1 `competencia` |
| `candidato` | Candidato (importado del sistema de CV) | 1‑N `cuestionario` |
| `evaluacion` | Evaluación de un puesto creada por un consultor | N‑1 `puesto`, 1‑N `cuestionario` |
| `cuestionario` | Cuestionario de un candidato: clave, estado, fechas, accesos | N‑1 `evaluacion`, N‑1 `candidato`, 1‑N `bloque_cuestionario` |
| `bloque_cuestionario` | Paso del wizard (Pendiente / Respondido) | 1‑N `respuesta_candidato` |
| `respuesta_candidato` | Pregunta asignada y opción elegida | N‑1 `pregunta`, N‑1 `item_opcion` |
| `puntaje_factor_logrado` | Puntaje por factor (Obs. 3 del CU026) | N‑1 `cuestionario`, N‑1 `factor` |
| `puntaje_competencia_logrado` | Puntaje por competencia | N‑1 `cuestionario`, N‑1 `competencia` |
| `registro_auditoria` | Auditoría (baja de preguntas, CU023) | — |
| `parametro_configuracion` | Repositorio de configuración (instrucciones y parámetros de CU026) | — |

**Estados del cuestionario:** `Activo` → `En Proceso` → `Completo`. Los cierres por tiempo o por accesos son `Activo` → `Sin Contestar` y `En Proceso`/`Activo` → `Incompleto`.

**Parámetros de configuración** (tabla `parametro_configuracion`):

| Clave | Valor por defecto | Uso |
|---|---|---|
| `tiempo_maximo_activo_min` | 4320 (3 días) | CU026 1.B |
| `tiempo_maximo_cuestionario_min` | 120 | CU026 1.A (Obs. 2) |
| `cantidad_maxima_accesos` | 5 | Precondición del CU026 |
| `cantidad_preguntas_por_bloque` | 4 | Tamaño de cada paso del wizard |
| `instrucciones` | texto | Pantalla "Cuestionario – Instrucciones" |

Se pueden cambiar directamente en la base, por ejemplo: `UPDATE parametro_configuracion SET valor='3' WHERE clave='cantidad_preguntas_por_bloque';`.

## 1.4 Decisiones de diseño

1. **Orden de mérito en memoria.** Como indicó la cátedra en la devolución de la etapa 4, el orden de mérito no se guarda como entidad: se arma en `GestorEvaluaciones.generar_orden_merito` a partir de `Cuestionario`, `PuntajeCompetenciaLogrado` y `CaracteristicaPuesto`.
2. **Puntaje total del candidato** (CU028): es el promedio de los puntajes de sus competencias. Un candidato "supera los mínimos" si cada competencia del puesto alcanza su `ponderacion_minima`.
3. **Persistencia del cuestionario armado** (CU026 paso 3): al aceptar las instrucciones se guardan los bloques y las respuestas vacías. Así, si el candidato vuelve, ve exactamente las mismas preguntas en el mismo orden y continúa desde el bloque pendiente (1.C).
4. **El candidato nunca recibe las ponderaciones.** El `BloqueDTO` sólo lleva el texto de la pregunta y la descripción de las opciones.
5. **No se puede volver atrás**: el servidor sólo acepta respuestas del bloque pendiente.
6. **Cantidad de accesos**: cada ingreso exitoso de un candidato (CU001 3.A) incrementa `cantidad_accesos` y actualiza `ultimo_ingreso`. Si se supera el máximo, el cuestionario pasa a `Incompleto`.
7. **Claves de ingreso**: 8 caracteres en mayúsculas y dígitos, con al menos una letra y un dígito (`secrets`, generador criptográficamente seguro).
8. **Exportación a Excel** (CU025): siguiendo el diagrama, el gestor devuelve `List<CandidatoClaveDTO>` y es la interfaz la que genera el archivo `.xls` (formato XML Spreadsheet 2003), con el nombre `aaaa-mm-dd-hh-mm-NombreFunción.xls`. En Chrome y Edge se abre el selector de carpeta; si el usuario cancela (16.A), se vuelve a preguntar si desea exportar. En otros navegadores el archivo va a la carpeta de descargas.
9. **Datos literales en mayúsculas**: los campos de texto se convierten a mayúsculas al escribirlos y el backend vuelve a normalizarlos. La contraseña del consultor no se modifica.
10. **Transacciones**: cada operación de un gestor se confirma con un único `commit`. Si ocurre un error, la sesión se descarta sin persistir cambios parciales. La excepción son los cambios de estado que el propio CU pide guardar antes de avisar el error, por ejemplo pasar a "Incompleto" o "Sin Contestar" en CU026.
11. **Interfaz según los wireframes de la etapa 1** (`CU ordenados.pdf`). El CU025 usa la pantalla única del wireframe: el usuario primero elige el puesto y después marca los candidatos. Los mensajes al backend son los mismos del diagrama de secuencia; sólo cambia el orden en que se completan los datos en pantalla:
    - la validación de competencias evaluables (9.A) se hace al seleccionar el puesto;
    - al presionar **Evaluar** se verifican los cuestionarios activos (6.A) y se muestra la lista (11);
    - **Finalizar** crea la evaluación (13).

    Conviene comentarlo en el coloquio, o ajustar el orden del diagrama.

## 1.5 Diferencias con los diagramas entregados

Se resumen en [diagramas/corregidos/LEEME.md](diagramas/corregidos/LEEME.md). En resumen, el código sigue los diagramas **corregidos** de CU020, CU021, CU025 y CU028, que incorporan la devolución de la etapa 5 y respetan la separación de capas en CU028.

## 1.6 Seguridad

- Token JWT (HS256) con `sub`, `perfil` (`CONSULTOR` o `CANDIDATO`) y vencimiento configurable.
- Cada endpoint exige el perfil que le corresponde: un candidato no puede acceder a las opciones del consultor (403) y viceversa.
- Las credenciales del consultor se validan contra el LDAP. En modo `mock` se usan los usuarios definidos en `LDAP_USUARIOS_MOCK`.
