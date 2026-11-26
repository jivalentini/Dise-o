# 4. Trazabilidad: casos de uso → diagramas → código

Las pantallas respetan los wireframes de `CU ordenados.pdf` (etapa 1). CU020: págs. 10‑14; CU021: 16‑21; CU023: 23‑25; CU025: 27; CU026: 30‑34; CU028: 41‑45.

Cada mensaje de los diagramas de secuencia tiene su método en el código. En Python se usa `snake_case`, por ejemplo `buscarPregunta` → `buscar_pregunta`.

## 4.1 CU020 – Gestionar Preguntas
Diagrama: `diagramas/corregidos/CU020_GestionarPreguntas_v3.puml`

| Paso / flujo | Interfaz (frontend) | Endpoint | Gestor | DAO |
|---|---|---|---|---|
| 1‑2 Pantalla de criterios | `GestionarPreguntas.jsx` | `GET /api/competencias`, `GET /api/competencias/{id}/factores` | `GestorCompetencias.listar_competencias`, `GestorFactores.listar_factores` | `CompetenciaDAO.listar_activas`, `FactorDAO.buscar` |
| 3 Sin criterios → error *(corrección)* | valida antes de enviar | `GET /api/preguntas` → 400 `CriteriosVacios` | `GestorPreguntas.buscar_pregunta` | — |
| 3‑4 Buscar ("contiene") | grilla de coincidencias | `GET /api/preguntas?competencia_id&factor_id&nombre` | `buscar_pregunta(PreguntaCriteriosDTO)` | `PreguntaDAO.buscar(criterios)` |
| 3.A Nuevo → CU021 | `PreguntaForm.jsx` | ver CU021 | | |
| 5.A Modificar → CU022 | `PreguntaForm.jsx` (modo edición) | `GET/PUT /api/preguntas/{id}` | `obtener_pregunta`, `modificar_pregunta` | `PreguntaDAO.obtener`, `existe` |
| 5.B Eliminar → CU023 | modal de confirmación | ver CU023 | | |
| 3.A.2 / 5.A.2 / 5.B.2 Actualizar grilla | `actualizarGrilla()` repite la última búsqueda | `GET /api/preguntas` | `buscar_pregunta` | `PreguntaDAO.buscar` |
| Loop / Salir *(corrección)* | botón **Salir** → menú principal | — | — | — |

## 4.2 CU021 – Dar de alta Pregunta
Diagrama: `diagramas/corregidos/CU021_DarDeAltaPregunta_v2.puml`

| Paso / flujo | Endpoint | Gestor | DAO |
|---|---|---|---|
| 1 Carga de competencias y opciones *(corrección)* | `GET /api/competencias`, `GET /api/opciones-respuesta` | `GestorCompetencias`, `GestorOpcionesRespuesta` | `CompetenciaDAO`, `OpcionRespuestaDAO` |
| Al elegir competencia, cargar factores *(corrección: GestorFactores accede a FactorDAO)* | `GET /api/competencias/{id}/factores` | `GestorFactores.listar_factores` | `FactorDAO.buscar` |
| Grilla Orden / Descripción / Ponderación *(corrección)* | incluida en `OpcionRespuestaDTO.items` | — | — |
| 2 Aceptar | `POST /api/preguntas` | `GestorPreguntas.dar_alta_pregunta` | `PreguntaDAO.insertar` |
| 2.A Omisiones (todas) | 400 `DatosIncompletos` + `detalles` | `_validar` | — |
| 2.B Longitud excedida (todos) | 400 `LongitudExcedida` + `detalles` | `_validar` | — |
| Suma de ponderaciones = 10, valores ≥ 0 *(corrección)* | 400 `PonderacionInvalida` | `_validar` | `OpcionRespuestaDAO.obtener` |
| 2.C Ya existe (por nombre y por texto) | 400 `PreguntaExistente` + `detalles` | `_validar` | `PreguntaDAO.existe` |
| Loop de reintento *(corrección)* | el formulario conserva los datos y se puede volver a Aceptar | — | — |
| 3‑5 "¿Desea cargar otra?" SI / NO | modal en `PreguntaForm.jsx` | — | — |

## 4.3 CU023 – Dar de baja Pregunta
Diagrama: `diagramas/originales/CU023_DarDeBajaPregunta_v2.puml`

| Paso / flujo | Endpoint | Gestor | DAO |
|---|---|---|---|
| 2 Mensaje con botones ELIMINAR / CANCELAR | (frontend) | — | — |
| 3.A CANCELAR | (frontend) cierra el modal | — | — |
| 3 ELIMINAR → baja lógica | `DELETE /api/preguntas/{id}` | `GestorPreguntas.dar_baja_pregunta` | `PreguntaDAO.eliminar` (`activa=false`, `fecha_baja`) |
| Req. especial: auditoría | — | `new RegistroAuditoria(fecha, usuario, "BAJA_PREGUNTA", "Pregunta", id)` | `RegistroAuditoriaDAO.insertar` |
| 3‑4 Cartel + "presione cualquier tecla" | `Modal` con `cualquierTecla` | — | — |

## 4.4 CU025 – Evaluar a Candidatos
Diagrama: `diagramas/corregidos/CU025_EvaluarCandidatos_v3.puml`

| Paso / flujo | Endpoint | Gestor | DAO |
|---|---|---|---|
| 2‑3 Búsqueda de candidatos | `GET /api/candidatos?apellido&nombre&nro_candidato` | `GestorCandidatos.buscar_candidato` | `CandidatoDAO.buscar` |
| 4.A Sin selección *(corrección)* | botón Evaluar sin candidatos marcados (frontend) + 400 `SinCandidatos` | `verificar_candidatos` / `crear_evaluacion` | — |
| 5 / 5.A Agregar / Quitar | marcar y desmarcar candidatos en la sección 3 (sólo en memoria, frontend) | — | — |
| 6 / 6.A Cuestionario activo o en proceso (al presionar Evaluar) | `POST /api/evaluaciones/verificar-candidatos` | `GestorEvaluaciones.verificar_candidatos` → `tiene_cuestionario_activo` | `CuestionarioDAO.obtener_activo_o_en_proceso` |
| 8 Selección de puesto | `GET /api/puestos` | `GestorPuestos.buscar_puesto` | `PuestoDAO.buscar` |
| 9 / 9.A Competencias no evaluables *(corrección: PreguntaDAO)* | `GET /api/puestos/{id}/competencias-no-evaluables` | `validar_competencias_evaluables` → `factor_evaluable` | `PuestoDAO.obtener_caracteristicas`, `FactorDAO.buscar`, `PreguntaDAO.contar_por_factor` |
| 10.A Sin función *(corrección)* | botón Evaluar sin puesto seleccionado (frontend) + 400 `SinPuesto` | `crear_evaluacion` | — |
| 12.A Cancelar *(corrección)* | frontend → menú | — | — |
| 12‑13 Finalizar | `POST /api/evaluaciones` | `crear_evaluacion` → `generar_clave_aleatoria` | `EvaluacionDAO.insertar`, `CuestionarioDAO.insertar` |
| 14 / 14.A Exportar SI / NO | `GET /api/evaluaciones/{id}/claves` (también viene en la respuesta del alta) | `exportar_claves` | — |
| 15‑17 / 16.A Carpeta, Guardar / Cancelar *(corrección)* | `services/excel.js` → `guardarXls` (si se cancela, la pregunta del paso 14 sigue en pantalla) | — | — |

## 4.5 CU026 – Completar Cuestionario
Diagrama: `diagramas/originales/CU026_CompletarCuestionario.puml`

| Paso / flujo | Endpoint | Gestor | DAO |
|---|---|---|---|
| Ingreso (CU001 3.A) | `POST /api/auth/candidato` | `GestorAutenticacion.autenticar_candidato` | `CandidatoDAO.obtener_por_documento`, `CuestionarioDAO.obtener_activo_o_en_proceso`, `registrar_acceso` |
| Obtener cuestionario + parámetros | `GET /api/cuestionario` | `obtener_cuestionario_para_completar` | `CuestionarioDAO`, `RepositorioConfiguracionDAO.obtener_parametros` |
| Precondición: accesos máximos | 409 `AccesosSuperados` | ídem | `CuestionarioDAO.actualizar_estado(Incompleto)` |
| 1.B Tiempo activo superado | 409 `TiempoActivoSuperado` | ídem | `actualizar_estado(Sin Contestar)` |
| 1.A Tiempo máximo superado | 409 `TiempoMaximoSuperado` | `_verificar_tiempo_maximo` | `actualizar_estado(Incompleto)` |
| 1.C En Proceso → bloque pendiente | `GET /api/cuestionario` (`paso = BLOQUE`) | ídem | `CuestionarioDAO.obtener_bloque_pendiente` |
| 1‑2 Instrucciones / 2.A Cancelar | `Cuestionario.jsx` | — | — |
| 3 Armar cuestionario (2 preguntas al azar por factor, mezcla, bloques) | `POST /api/cuestionario/iniciar` | `armar_cuestionario` | `PuestoDAO.obtener_caracteristicas`, `FactorDAO.buscar`, `PreguntaDAO.buscar_por_factor`, `CuestionarioDAO.guardar_estructura`, `actualizar_estado(En Proceso)` |
| 4‑5 Wizard | `Cuestionario.jsx` | — | — |
| 6 / 6.A Validar todas respondidas | `POST /api/cuestionario/bloques` → 422 `PreguntasSinResponder` | `registrar_respuesta_bloque` | — |
| 7 Guardar bloque | ídem | ídem | `CuestionarioDAO.guardar_bloque_respuestas` |
| 8.A Siguiente bloque | `siguiente_bloque` en la respuesta | ídem | `obtener_bloque_pendiente` |
| 8 Último bloque → resultados (Obs. 3) → Completo | `completo = true` | `calcular_resultados_cuestionario` | `obtener_respuestas`, `guardar_resultados`, `actualizar_estado(Completo)` |

## 4.6 CU028 – Emitir Orden de Mérito
Diagrama: `diagramas/corregidos/CU028_EmitirOrdenDeMerito_v2.puml`

| Paso / flujo | Endpoint | Gestor | DAO |
|---|---|---|---|
| 2.A Cancelar | frontend → menú | — | — |
| 3‑4 Buscar puestos con resumen (al menos un criterio) | `GET /api/orden-merito/puestos?codigo&nombre&empresa` | `GestorPuestos.buscar_puesto_con_resumen` | `PuestoDAO.buscar`, `EvaluacionDAO.contar_candidatos`, `CuestionarioDAO.contar_completos_por_puesto` |
| 5‑6 Evaluaciones del puesto | `GET /api/orden-merito/puestos/{id}/evaluaciones` | `GestorEvaluaciones.obtener_evaluaciones_puesto` | `EvaluacionDAO.buscar_por_puesto` |
| 6.A Puesto sin evaluaciones | 409 `PuestoSinEvaluaciones` | ídem | — |
| 7 Emitir (evaluaciones seleccionadas o TODAS) | `POST /api/orden-merito` | `generar_orden_merito` | `CuestionarioDAO.buscar_completos_por_evaluaciones`, `buscar_no_completos_por_evaluaciones`, `obtener_puntajes_competencia`, `PuestoDAO.obtener_caracteristicas` |
| Superan mínimos (desc.), no superan, resto por estado | `OrdenDeMeritoDTO.orden_merito`, `no_superan_minimos`, `otros_estados` | ídem | — |
| Obs. 1 y 2 (puntaje y datos adicionales) | `ItemOrdenMeritoDTO` | `_item` | — |
| 8‑9 Imprimir | `window.print()` + `@media print` | — | — |

## 4.7 Correcciones de la etapa 5 y dónde se resolvieron

| Corrección de la cátedra | Resolución en el código | Diagrama actualizado |
|---|---|---|
| CU020: falta el loop / Salir | La pantalla queda en loop hasta presionar **Salir** y actualiza la grilla al volver de cada extensión | `CU020_GestionarPreguntas_v3.puml` |
| CU020: falta el error si no se ingresa ningún criterio | Validación en la UI y en `GestorPreguntas.buscar_pregunta` (`CriteriosVacios`) | ídem |
| CU021: no muestra la carga de competencias ni de opciones de respuesta | `GestorCompetencias` → `CompetenciaDAO`; `GestorOpcionesRespuesta` → `OpcionRespuestaDAO` | `CU021_DarDeAltaPregunta_v2.puml` |
| CU021: GestorFactores no accede a ningún DAO | `GestorFactores.listar_factores` → `FactorDAO.buscar` | ídem |
| CU021: faltan los ítems con ponderación y la validación de suma 10 | Entidad `PonderacionOpcion`, grilla editable y validación `PonderacionInvalida` | ídem |
| CU021: no hay loop de reintento tras error | El formulario conserva los datos y permite reintentar | ídem |
| CU025: faltan 4.A, 10.A, 12.A (Cancelar) y 16.A | Los cuatro flujos están implementados (ver 4.4) | `CU025_EvaluarCandidatos_v3.puml` |
| CU025: la verificación de ≥ 2 preguntas por factor queda en una nota | `GestorEvaluaciones.factor_evaluable` → `PreguntaDAO.contar_por_factor` | ídem |
