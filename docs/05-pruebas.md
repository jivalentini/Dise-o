# 5. Pruebas

## 5.1 Pruebas automáticas (backend)

```bash
cd backend
pytest -q
```

Usan una base SQLite temporal con los datos de ejemplo, así que no requieren Docker. Recorren la API completa con `fastapi.testclient`.

| Archivo | Qué verifica |
|---|---|
| `test_cu001_autenticacion.py` | Login de consultor (el usuario se pasa a mayúsculas), error 5.A, error 3.A.2 del candidato, que un candidato no pueda usar opciones del consultor |
| `test_cu020_cu023_preguntas.py` | CU020 sin criterios, búsqueda "contiene"; CU021 omisiones (todas), suma de ponderaciones ≠ 10, alta correcta en mayúsculas, duplicado por nombre y por texto; CU023 baja lógica y registro de auditoría |
| `test_cu025_evaluar_candidatos.py` | 6.A cuestionario activo, 4.A sin candidatos, 9.A competencias no evaluables, alta de evaluación con clave de 8 caracteres alfanumérica, que no se pueda evaluar dos veces al mismo candidato, que el candidato pueda ingresar con su clave, 10.A |
| `test_cu026_cuestionario.py` | Flujo completo: instrucciones → armado (14 preguntas en 4 bloques) → 6.A → 1.C retomar → completar. Verifica el algoritmo de puntajes (Obs. 3), el estado Completo y que no se pueda reingresar. Casos 1.A (tiempo máximo) y 1.B (tiempo activo) |
| `test_cu028_orden_merito.py` | Error sin criterios, 6.A sin evaluaciones, conteos de la grilla, orden descendente, separación superan / no superan / otros estados, Obs. 1 (sin puntaje si no está completo), filtrado por una evaluación |

Resultado de la última ejecución: **22 pruebas, 22 aprobadas**.

## 5.2 Prueba de punta a punta (navegador)

Se probó el sistema completo (PostgreSQL 16 + FastAPI + React) con un navegador automatizado, siguiendo los casos de abajo. Las capturas están en `docs/capturas/`.

## 5.3 Casos de prueba manuales

Partiendo de los datos de ejemplo recién cargados (`python -m app.seed --reiniciar`):

| # | CU | Pasos | Resultado esperado |
|---|---|---|---|
| 1 | CU001 | Consultor `CONSULTOR` / `x` | "El usuario o la contraseña no son válidos" y campos en blanco |
| 2 | CU020 | Buscar sin criterios | "Debe ingresar al menos un criterio de búsqueda." |
| 3 | CU020 | Competencia = PROGRAMACIÓN BACKEND → Buscar | 6 preguntas |
| 4 | CU021 | Nuevo → Aceptar sin datos | Error con los 5 campos obligatorios |
| 5 | CU021 | Nombre "ÍNDICES" en BASES DE DATOS | "Ya existen en la competencia…" (Nombre de la pregunta) |
| 6 | CU021 | Ponderaciones 3 + 3 en VERDADERO / FALSO | "Las ponderaciones deben sumar 10 (suman 6)." |
| 7 | CU021 | Alta correcta → NO | Vuelve a CU020 y la grilla se actualiza |
| 8 | CU023 | Eliminar (en la fila) → Cancelar | La pregunta sigue en la grilla |
| 9 | CU023 | Eliminar (en la fila) → Eliminar → cualquier tecla | Desaparece de la grilla; queda el registro en `registro_auditoria` |
| 10 | CU025 | Puesto ANALISTA QA + marcar GÓMEZ → Evaluar | GÓMEZ tiene un cuestionario activo y no puede evaluarse |
| 11 | CU025 | Evaluar sin puesto ni candidatos | ERROR: "Debe seleccionar un puesto / función." y "Debe seleccionar al menos un candidato para evaluar." |
| 12 | CU025 | Seleccionar el puesto LÍDER DE PROYECTOS IT | Competencia no evaluable: LIDERAZGO → Aceptar → pantalla principal |
| 13 | CU025 | Candidatos marcados → Evaluar → Cancelar | Vuelve a la pantalla principal sin guardar (12.A) |
| 14 | CU025 | RUIZ + BENÍTEZ en ANALISTA QA → Evaluar → Finalizar → SI → Cancelar en el selector | La pregunta de exportación sigue en pantalla (16.A) |
| 15 | CU025 | … → SI → Guardar | Se guarda `aaaa-mm-dd-hh-mm-ANALISTA QA.xls` con las claves |
| 16 | CU026 | DNI 30111222 / DEMO2026 → Aceptar → Siguiente sin responder | "Hay una o más preguntas sin responder" y las listas faltantes en rojo |
| 17 | CU026 | Responder 1 bloque → X → volver a ingresar | Continúa en el bloque 2 sin mostrar instrucciones |
| 18 | CU026 | Completar todos los bloques | "El Cuestionario ha sido completado con éxito"; ya no puede reingresar |
| 19 | CU026 | DNI 30222333 / PROC2026 | Continúa en el bloque pendiente (1.C) |
| 20 | CU028 | Buscar sin criterios | Error de criterio obligatorio |
| 21 | CU028 | Código PM-01 → Emitir orden | "El puesto seleccionado no posee evaluaciones." |
| 22 | CU028 | Empresa TECHCORP → DEV-BE-SR → TODAS | Orden de mérito, los que no superan los mínimos y los grupos Activo / Incompleto / Sin Contestar |
| 23 | CU028 | Imprimir | Diálogo de impresión sin menús ni botones |
