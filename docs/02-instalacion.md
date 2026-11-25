# 2. Instalación y configuración

## 2.1 Requisitos

| Herramienta | Versión | Para qué |
|---|---|---|
| Docker Desktop (con Docker Compose) | reciente | Levantar PostgreSQL 16 |
| Python | 3.11 o superior | Backend |
| Node.js | 18 o superior (con npm) | Frontend |
| Git | — | Clonar el repositorio |

> Si no querés usar Docker, podés usar un PostgreSQL 16 instalado localmente. Tiene que tener un usuario `capitalhumano` (contraseña `capitalhumano`) y una base `evaluaciones`, o podés cambiar `DATABASE_URL` en el `.env`.

## 2.2 Opción A: todo con Docker

```bash
docker compose up --build
```

Esto levanta tres contenedores: `db` (PostgreSQL 16), `backend` (FastAPI, puerto 8000) y `frontend` (nginx, puerto 8080). Abrí http://localhost:8080. nginx redirige `/api` al backend.

- La primera vez tarda unos minutos porque descarga las imágenes y compila el frontend.
- Si cambiás el código, volvé a ejecutar `docker compose up --build`.
- `docker compose down -v` borra la base. Al volver a levantar, se cargan de nuevo los datos de ejemplo.
- Ver los logs del backend: `docker compose logs -f backend`.

## 2.2 bis Opción B: desarrollo local · Base de datos

```bash
docker compose up -d db       # levanta sólo PostgreSQL 16 en el puerto 5432
docker compose ps             # el servicio "db" debe figurar como healthy
```

Para detenerla: `docker compose down`. Para borrar también los datos: `docker compose down -v`.

## 2.3 Backend

```bash
cd backend
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Documentación interactiva (Swagger): http://localhost:8000/docs
- Verificación rápida: http://localhost:8000/api/salud

Al iniciar, el backend crea las tablas (`create_all`) y, si la base está vacía y `CARGAR_DATOS_EJEMPLO=true`, carga los datos de ejemplo.

### Variables de entorno (`backend/.env`)

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg://capitalhumano:capitalhumano@localhost:5432/evaluaciones` | Conexión a la base |
| `JWT_SECRET` | `cambiar-este-secreto…` | Clave de firma del token |
| `JWT_MINUTOS_EXPIRACION` | `480` | Duración de la sesión |
| `LDAP_MODO` | `mock` | `mock` (usuarios del .env) o `real` (bind contra el servidor) |
| `LDAP_USUARIOS_MOCK` | `CONSULTOR:consultor123,ADMIN:admin123` | Usuarios del modo mock |
| `LDAP_SERVIDOR` | `ldap://localhost:389` | Servidor para el modo real |
| `LDAP_DN_USUARIO` | `uid={usuario},ou=consultores,dc=capitalhumano,dc=com` | Plantilla del DN |
| `IA_URL`, `CANDIDATOS_URL` | — | Sistemas externos (esqueletos) |
| `CARGAR_DATOS_EJEMPLO` | `true` | Carga los datos de ejemplo si la base está vacía |
| `CORS_ORIGENES` | `http://localhost:5173` | Orígenes permitidos |

### Reiniciar los datos de ejemplo

```bash
cd backend
python -m app.seed --reiniciar   # borra TODAS las tablas y vuelve a cargar los datos
```

## 2.4 Frontend

```bash
cd frontend
npm install
npm run dev                  # http://localhost:5173
```

Vite redirige todas las llamadas `/api` a `http://localhost:8000`. Si el backend corre en otro puerto, se puede cambiar con `VITE_BACKEND_URL=http://localhost:9000 npm run dev`.

Para generar la versión compilada: `npm run build`. El resultado queda en `frontend/dist`.

## 2.5 Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `connection refused` al iniciar el backend | PostgreSQL no está levantado | `docker compose up -d` y esperar a que figure `healthy` |
| `port 5432 is already allocated` | Ya hay otro PostgreSQL en ese puerto | Detener el otro servicio o cambiar el puerto en `docker-compose.yml` y en `DATABASE_URL` |
| El login del consultor siempre falla | Distinto usuario/contraseña en modo mock | Revisar `LDAP_USUARIOS_MOCK` en `.env` (el usuario se compara en mayúsculas) |
| El candidato de prueba "En Proceso" da "tiempo máximo superado" | Pasaron más de 2 horas desde que se cargaron los datos | Es el comportamiento esperado (CU026 1.A). Ejecutar `python -m app.seed --reiniciar` |
| El frontend muestra "Error inesperado" en todas las pantallas | El backend no está corriendo | Iniciar `uvicorn` en el puerto 8000 |
