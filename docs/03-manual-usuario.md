# 3. Manual de usuario

Las pantallas siguen los wireframes del diseño de entradas y salidas de la etapa 1 (`CU ordenados.pdf`). Todas tienen la misma estructura:

- Un encabezado con un botón **X** (sale de la pantalla) y el título.
- Los criterios de búsqueda a la izquierda y los resultados a la derecha.
- Los botones de acción abajo a la derecha.
- Los errores y avisos aparecen arriba a la derecha y marcan en rojo los campos con problemas.

Las capturas están en [`docs/capturas/`](capturas/).

## 3.1 Ingreso al sistema (CU001)

El CU001 no tiene wireframe propio, así que su pantalla usa el mismo estilo que las demás.

1. Abrí la aplicación (http://localhost:8080 con Docker, o http://localhost:5173 en desarrollo).
2. Elegí **Ingresar como usuario consultor** o **Realizar cuestionario**.
   - **Consultor:** usuario (siempre en mayúsculas, hasta 15 caracteres) y contraseña (con asteriscos, hasta 20).
   - **Candidato:** tipo y número de documento y la clave de ingreso.
3. Si los datos no son válidos, aparece el aviso de error y los campos se blanquean. **Salir** vuelve a la elección del tipo de acceso.

![Login](capturas/01_login.png)

## 3.2 Preguntas (CU020)

Pantalla principal → **Preguntas**.

1. En "Ingrese los criterios para su búsqueda" completá Competencia, Factor y/o Nombre de pregunta, y presioná **Buscar**. La búsqueda por nombre es del tipo "contiene". Si no completás ningún criterio, aparece un aviso de error.
2. En **Coincidencias** se lista cada pregunta con su competencia, factor y texto. Cada fila tiene sus botones **Eliminar** (CU023) y **Modificar** (CU022).
3. **Nuevo** (CU021) abre el alta en cualquier momento.
4. Al volver de cualquiera de esas opciones, la grilla se actualiza. **Salir** (o la **X**) vuelve a la pantalla principal.

![Coincidencias](capturas/05_cu020_coincidencias.png)

## 3.3 Alta de pregunta (CU021)

1. Completá **Competencia** (al elegirla se cargan sus Factores), **Factor**, **Nombre de pregunta**, **Pregunta**, **Respuesta** y, si querés, **Descripción**. El número dentro de cada campo de texto indica cuántos caracteres te quedan, sobre un máximo de 300.
2. Al elegir la Respuesta aparece la grilla Orden / Descripción / Ponderación. Las ponderaciones tienen que ser 0 o positivas y sumar **10**.
3. **Aceptar**:
   - Si faltan datos: "Los campos: … ¡Están incompletos!", con los campos marcados en rojo.
   - Si te pasaste de largo: "Los campos: … ¡Tienen demasiados caracteres!".
   - Si la pregunta ya existe: "Los campos: … ¡Ya existen en la competencia "X" y factor "Y"!".
   - Si está todo bien: "¡Éxito! La pregunta "…" se ha creado. ¿Desea cargar otra?". **Sí** limpia el formulario; **No** vuelve a Preguntas.
4. **Cancelar** (o la **X**) vuelve a CU020. **Generar con IA** (CU033) no forma parte de esta entrega.

| Faltan datos | Pregunta existente |
|---|---|
| ![](capturas/09_cu021_incompletos.png) | ![](capturas/10_cu021_existente.png) |

## 3.4 Dar de baja una pregunta (CU023)

1. En la fila de la pregunta, presioná **Eliminar**.
2. Aparece el cartel **ATENCIÓN**: "Los datos de la pregunta … serán eliminados del sistema. ¿Está seguro de eliminar su pregunta?". Elegí **Eliminar** o **Cancelar**.
3. Si confirmás, la pregunta se da de baja lógicamente y se registra la auditoría (usuario, fecha y hora). Aparece "… han sido eliminados del sistema". Presioná cualquier tecla para continuar.

![ATENCIÓN](capturas/06_cu023_atencion.png)

## 3.5 Evaluar a candidatos (CU025)

Pantalla principal → **Evaluar Candidatos**. Es una sola pantalla con tres secciones, como en el wireframe:

1. **Buscar puesto / función:** elegí el Nombre del Puesto y/o la Empresa y presioná **Buscar**.
2. **Resultados de puestos:** seleccioná el puesto (Código, Puesto / Función, Empresa, Descripción). Debajo se muestran sus competencias y la ponderación requerida. Si alguna competencia no tiene al menos un factor con 2 preguntas, se informa y, al presionar Aceptar, el CU termina. *Para probarlo: LÍDER DE PROYECTOS IT.*
3. **Seleccionar candidatos a evaluar:** podés filtrar por Apellido, Nombre o Nº de candidato. Marcá los candidatos con la casilla, o usá **Seleccionar todos** y **Limpiar selección**.

Después presioná **Evaluar**:

- Sin puesto o sin candidatos aparece **ERROR** con las dos validaciones.
- Si algún candidato ya tiene un cuestionario activo o en proceso, se informa quiénes son.
- Si no, se muestra la lista (Apellido, Nombre, Tipo y Nro de documento, Clave). **Finalizar** guarda la evaluación y genera las claves. Ahí aparece "¡ÉXITO! La evaluación de candidatos se ha iniciado correctamente…" con las claves y la pregunta de exportar a Excel:
  - **SI:** elegís la carpeta y se guarda `aaaa-mm-dd-hh-mm-NombreFunción.xls`. Si cancelás el selector de carpeta, la pregunta sigue en pantalla.
  - **NO:** termina el CU.
- **Cancelar** (o la **X**) vuelve a la pantalla principal sin guardar.

![Evaluar a candidatos](capturas/13_cu025_pantalla.png)

## 3.6 Completar el cuestionario (CU026), como candidato

1. Ingresá con **Realizar cuestionario** (DNI `30111222`, clave `DEMO2026`).
2. **Cuestionario - Instrucciones:** leelas y presioná **Aceptar**. **Cancelar** termina sin empezar.
3. **Cuestionario:** cada pregunta aparece en una tarjeta con su lista **Respuesta***. Respondé todas y presioná **Siguiente**, o **Finalizar** en el último bloque. Si falta alguna, aparece "Hay una o más preguntas sin responder" y las respuestas faltantes se marcan en rojo, conservando las que ya cargaste.
4. Con la **X** salís y podés continuar más tarde desde el mismo bloque. No se puede volver a un bloque ya respondido.
5. Al terminar aparece **ENVÍO EXITOSO** y el cuestionario queda "Completo".

Si se superó el tiempo máximo o la cantidad de accesos, aparece el error correspondiente y el cuestionario pasa a "Incompleto" o "Sin Contestar".

| Instrucciones | Bloque con preguntas sin responder |
|---|---|
| ![](capturas/20_cu026_instrucciones.png) | ![](capturas/22_cu026_sin_responder.png) |

## 3.7 Orden de mérito (CU028)

Pantalla principal → **Orden de Méritos**.

1. En "Criterios para emitir orden de mérito" completá al menos un campo (Código, Nombre del puesto, Empresa) y presioná **Buscar**.
2. La grilla muestra Nombre del puesto, Código, Empresa, Candidatos y Evaluaciones (cuestionarios completos). Presioná **Emitir orden** en la fila del puesto, o seleccioná la fila y presioná **Aceptar**. **Cancelar** vuelve a la pantalla principal.
3. Si el puesto no tiene evaluaciones: "El puesto seleccionado no posee evaluaciones." *(probar con PM-01)*.
4. En el diálogo, marcá las evaluaciones o **TODAS** y presioná **Aceptar**.
5. El listado tiene las columnas Tipo de doc., Número de doc., Apellido, Nombre, Puntaje obtenido y Datos adicionales. Está agrupado así:
   - Orden de mérito: los que alcanzan los mínimos, ordenados por puntaje.
   - Los que no alcanzan los mínimos.
   - Un grupo por cada estado del cuestionario.
6. **Imprimir** abre el diálogo de impresión.

| Selección de evaluaciones | Listado |
|---|---|
| ![](capturas/17_cu028_evaluaciones.png) | ![](capturas/18_cu028_reporte.png) |
