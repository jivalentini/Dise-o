# Capit@l Humano · Gestión de Evaluaciones de Perfiles

Trabajo Práctico 2026 de **Diseño de Sistemas de Información** (UTN FRSF).
Esta carpeta corresponde a las **etapas 7 y 8**: documentación del sistema, programa funcionando y código fuente de los casos de uso que tienen diagrama de secuencia.

| CU | Nombre | Etapa del diagrama | Estado |
|---|---|---|---|
| CU020 | Gestionar Preguntas | 5 | ✅ implementado |
| CU021 | Dar de alta Pregunta *(extensión de CU020)* | 5 | ✅ implementado |
| CU022 | Modificar Pregunta *(extensión de CU020)* | — | ✅ implementado (reusa la pantalla de CU021) |
| CU023 | Dar de baja Pregunta | 5 | ✅ implementado |
| CU025 | Evaluar a Candidatos | 5 | ✅ implementado |
| CU026 | Completar Cuestionario | 6 | ✅ implementado |
| CU028 | Emitir Orden de Mérito | 6 | ✅ implementado |
| CU001 | Autenticar usuario *(necesario para los anteriores)* | — | ✅ implementado (LDAP en modo mock) |

## Tecnologías

- **Frontend:** React 18.3.1 + Vite 5, JavaScript (JSX), CSS plano (paleta azul oscuro / azul / blanco), tipografía Manrope, `fetch` nativo y sesión en `sessionStorage`.
- **Backend:** Python 3.11+ con FastAPI y Uvicorn, SQLAlchemy 2.0, psycopg 3, Pydantic y pydantic-settings, PyJWT y ldap3 (con modo `mock`).
- **Base de datos:** PostgreSQL 16 con Docker Compose. Las tablas se crean con `create_all` al iniciar.

## Puesta en marcha con Docker (recomendado para probar)

Sólo requiere Docker Desktop:

```bash
docker compose up --build
```

- Aplicación: http://localhost:8080
- API y Swagger: http://localhost:8000/docs

Para detenerlo usá `Ctrl+C` o `docker compose down`. Para borrar también los datos y volver a cargar los de ejemplo: `docker compose down -v`.

## Puesta en marcha para desarrollo (sin Docker para el código)

```bash
# 1) Sólo la base de datos
docker compose up -d db

# 2) Backend  (http://localhost:8000 · API documentada en /docs)
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
uvicorn app.main:app --reload

# 3) Frontend (http://localhost:5173), en otra terminal
cd frontend
npm install
npm run dev
```

Al primer inicio se cargan **datos de ejemplo**: competencias, factores, preguntas, puestos, candidatos y evaluaciones en distintos estados. Para volver a dejarlos como al principio: `python -m app.seed --reiniciar`, desde `backend/`.

### Usuarios de prueba

| Perfil | Datos de ingreso | Para probar |
|---|---|---|
| Consultor | `CONSULTOR` / `consultor123` | CU020, CU021, CU023, CU025, CU028 |
| Candidato (cuestionario **Activo**) | DNI `30111222` / clave `DEMO2026` | CU026 desde las instrucciones |
| Candidato (cuestionario **En Proceso**) | DNI `30222333` / clave `PROC2026` | CU026 1.C: retoma en el bloque pendiente |

> El cuestionario "En Proceso" vence a las 2 horas de haberse cargado los datos (tiempo máximo del cuestionario). Si vence, pasa a "Incompleto", como pide el CU026 1.A. Para volver a probarlo, reiniciá los datos de ejemplo.

## Estructura

```
├── backend/
│   ├── app/
│   │   ├── interfaz/        # controladores REST (capa de interfaz)
│   │   ├── gestores/        # lógica de negocio (Gestor* de los diagramas)
│   │   ├── dao/             # acceso a datos (*DAO de los diagramas)
│   │   ├── entidades/       # clases del dominio (SQLAlchemy)
│   │   ├── dto/             # objetos de transferencia (*DTO de los diagramas)
│   │   ├── infraestructura/ # clientes de sistemas externos (LDAP, IA, Candidatos, Impresora)
│   │   ├── main.py · config.py · database.py · seguridad.py · seed.py
│   ├── tests/               # pruebas automáticas (pytest)
│   └── requirements.txt
├── frontend/
│   └── src/ (pages/, components/, services/)
├── docs/                    # documentación del sistema (etapa 8)
└── docker-compose.yml
```

## Documentación

1. [Arquitectura y diseño](docs/01-arquitectura.md)
2. [Instalación y configuración](docs/02-instalacion.md)
3. [Manual de usuario](docs/03-manual-usuario.md)
4. [Trazabilidad CU → diagramas → código](docs/04-trazabilidad.md)
5. [Pruebas](docs/05-pruebas.md)
6. [Diagramas originales y corregidos](docs/diagramas/)

## Pruebas

```bash
cd backend
pytest -q
```

Las pruebas usan una base SQLite temporal, así que no hace falta tener PostgreSQL levantado.
