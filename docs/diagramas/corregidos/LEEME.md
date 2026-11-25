# Diagramas corregidos

| Archivo | Cambio respecto a la versión entregada |
|---|---|
| `CU020_GestionarPreguntas_v3.puml` | Agrega el loop hasta "Salir", el error cuando no se ingresa ningún criterio y la actualización de la grilla al volver de CU021/022/023. |
| `CU021_DarDeAltaPregunta_v2.puml` | La carga de competencias, factores y opciones de respuesta pasa por sus gestores y DAOs (`GestorFactores` → `FactorDAO`). Agrega los ítems con ponderación, la validación de suma 10 y el loop de reintento después de un error. |
| `CU025_EvaluarCandidatos_v3.puml` | Agrega 4.A, 10.A, 12.A (Cancelar) y 16.A. La verificación de que cada factor tenga al menos 2 preguntas pasa a ser un mensaje a `PreguntaDAO.contarPorFactor`. |
| `CU028_EmitirOrdenDeMerito_v2.puml` | La interfaz ya no llama a `EvaluacionDAO`: pide las evaluaciones del puesto a `GestorEvaluaciones.obtenerEvaluacionesPuesto`, así se respeta la separación en capas del diagrama de despliegue. |

Los diagramas originales de las etapas 5 y 6 están en `../originales/`. Se pueden renderizar con https://www.plantuml.com/plantuml o con la extensión PlantUML de VS Code.
