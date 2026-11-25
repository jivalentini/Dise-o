# 3. Manual de usuario

Las capturas están en [`docs/capturas/`](capturas/).

## 3.1 Ingreso al sistema (CU001)

1. Abrí http://localhost:5173.
2. Elegí el tipo de acceso:
   - **Ingresar como usuario consultor**: usuario (se escribe siempre en mayúsculas, hasta 15 caracteres) y contraseña (se muestra con asteriscos, hasta 20 caracteres).
   - **Realizar cuestionario**: tipo y número de documento, y la clave de ingreso que te pasó la consultora.
3. Presioná **Ingresar**. Si los datos no son válidos, aparece el mensaje de error, los campos se blanquean y podés volver a intentar.
4. **Salir** te permite volver a elegir el tipo de acceso. **Cerrar sesión**, en la barra superior, termina la sesión.

![Login](capturas/01_login.png)

## 3.2 Gestionar preguntas (CU020)

Menú principal → **Preguntas**.

1. Completá al menos uno de los criterios (**Competencia**, **Factor**, **Nombre de pregunta**) y presioná **Buscar**. La búsqueda por nombre es del tipo "contiene". Si no completás ningún criterio, el sistema te avisa.
2. La grilla muestra Competencia, Factor y Pregunta. Hacé clic en una fila para seleccionarla.
3. Con una pregunta seleccionada podés:
   - **Modificar** (CU022): abre el mismo formulario del alta con los datos cargados.
   - **Eliminar** (CU023): ver 3.4.
4. **Nuevo** (CU021) abre el alta en cualquier momento, aunque no hayas buscado.
5. Al volver de cualquiera de esas opciones, la grilla se actualiza sola. **Salir** vuelve al menú principal.

![Grilla de preguntas](capturas/04_cu020_grilla.png)

## 3.3 Alta de pregunta (CU021)

1. Elegí la **Competencia**. Se cargan sus **Factores**.
2. Completá **Nombre de pregunta**, **Pregunta** y, si querés, **Descripción** (máximo 300 caracteres cada uno; el contador se pone en rojo si te pasás).
3. Elegí la **Respuesta** (conjunto de opciones). Aparece la grilla con *Orden*, *Descripción* y *Ponderación*. Cargá la ponderación de cada opción: tienen que ser 0 o positivas y **sumar 10**. El total se ve al pie de la grilla.
4. Presioná **Aceptar**:
   - Si faltan datos, el sistema lista **todos** los campos incompletos.
   - Si algún campo es demasiado largo, lista **todos** los campos excedidos.
   - Si ya existe una pregunta con ese nombre o ese texto en la misma competencia y factor, te indica cuál de las dos validaciones falló.
   - Si todo está bien: "La Pregunta … se ha creado correctamente. ¿Desea cargar otra?". **SI** limpia el formulario y **NO** vuelve a la búsqueda.
5. **Cancelar** vuelve a CU020 sin guardar. **Generar con IA** (CU033) no forma parte de esta entrega.

![Alta de pregunta](capturas/08_cu021_form.png)

## 3.4 Dar de baja una pregunta (CU023)

1. En la grilla de CU020, seleccioná la pregunta y presioná **Eliminar**.
2. Confirmá con **ELIMINAR** o volvé con **CANCELAR**.
3. El sistema hace una **baja lógica**: la pregunta deja de aparecer, pero no se borra de la base. También registra en `registro_auditoria` el usuario, la fecha y la hora.
4. Aparece el cartel "Los datos de la pregunta … han sido eliminados del sistema". Presioná cualquier tecla para continuar.

![Confirmación de baja](capturas/05_cu023_confirma.png)

## 3.5 Evaluar candidatos (CU025)

Menú principal → **Evaluar Candidatos**. Es un asistente de 3 pasos:

**Paso 1 – Candidatos**
1. Filtrá por Apellido, Nombre o Número de candidato y presioná **Buscar** (sin filtros, lista todos).
2. Marcá uno o más candidatos y presioná **Agregar →**. Pasan a la grilla "Candidatos a evaluar". Con **Quitar** los sacás de esa grilla.
3. **Siguiente**: si alguno ya tiene un cuestionario activo o en proceso, el sistema lo informa y no avanza.

**Paso 2 – Puesto**
1. Elegí la función o puesto (se muestran el nombre y la empresa). Se listan sus competencias y la ponderación mínima de cada una.
2. Si alguna competencia no tiene al menos un factor con 2 preguntas, se muestran sus nombres y, al presionar Aceptar, el CU termina. *Para probarlo: puesto "LÍDER DE PROYECTOS IT", competencia LIDERAZGO.*
3. **Siguiente** sin elegir puesto muestra un error.

**Paso 3 – Confirmación**
1. Revisá la lista (Apellido, Nombre, Tipo y Nro de documento). **Cancelar** vuelve al menú sin guardar.
2. **Finalizar** crea la evaluación y un cuestionario en estado "Activo" para cada candidato, con una **clave de ingreso aleatoria de 8 caracteres** que aparece en la grilla.
3. El sistema pregunta si querés exportar la lista a Excel:
   - **SI**: elegís la carpeta y se guarda `aaaa-mm-dd-hh-mm-NombreFunción.xls`. Si cancelás el selector de carpeta, vuelve a preguntar.
   - **NO**: termina el CU.

![Claves generadas](capturas/13_cu025_fin.png)

## 3.6 Completar el cuestionario (CU026), como candidato

1. Ingresá con **Realizar cuestionario** (por ejemplo DNI `30111222`, clave `DEMO2026`).
2. Si es la primera vez, leé las **instrucciones** y presioná **Aceptar**. El sistema elige al azar 2 preguntas por cada factor de cada competencia del puesto, las mezcla y las agrupa en bloques. **Cancelar** termina sin empezar.
3. Respondé **todas** las preguntas del bloque y presioná **Siguiente**, o **Finalizar** en el último. Si falta alguna, se marca en rojo y se conservan las respuestas que ya cargaste.
4. Al pasar de bloque no podés volver atrás.
5. Podés presionar **Salir y continuar luego**. Al volver a ingresar, el sistema te ubica en el bloque pendiente, con las mismas preguntas.
6. Al finalizar se calculan los puntajes y el cuestionario queda "Completo".

Casos especiales:
- Si pasaron más de 3 días desde que se creó el cuestionario y nunca ingresaste, pasa a "Sin Contestar".
- Si pasaron más de 2 horas desde que empezaste, pasa a "Incompleto".
- Si superaste la cantidad máxima de accesos (5), pasa a "Incompleto".

![Cuestionario](capturas/17_cu026_6A.png)

## 3.7 Emitir el orden de mérito (CU028)

Menú principal → **Orden de Méritos**.

1. Completá al menos uno de los criterios (Código, Nombre del puesto, Empresa) y presioná **Buscar**. **Cancelar** vuelve al menú.
2. La grilla muestra Código, Nombre, Empresa, cantidad de Candidatos y de Evaluaciones completas. Presioná **Emitir orden** en el puesto que te interese.
3. Si el puesto no tiene evaluaciones, aparece "El puesto seleccionado no posee evaluaciones." *(probar con PM-01)*.
4. Elegí una o más evaluaciones, o **TODAS**, y presioná **Aceptar**.
5. El listado se divide en:
   - **Orden de mérito**: cuestionarios completos que alcanzan todos los mínimos, ordenados por puntaje.
   - **Completos que no alcanzan los mínimos**.
   - Un grupo por cada **estado** restante (En Proceso, Activo, Incompleto, Sin Contestar).

   Por cada candidato se muestran Tipo y Nro de documento, Apellido, Nombre, Puntaje (sólo si el cuestionario está completo) y Datos adicionales: Inicio, Fin y Accesos si está completo; Inicio, Último ingreso y Accesos si no. Pasando el mouse sobre el puntaje se ve el detalle por competencia.
6. **Imprimir** abre el diálogo de impresión del sistema operativo, con un formato limpio sin menús.

![Orden de mérito](capturas/15_cu028_reporte.png)
