// Cliente HTTP: fetch nativo + token de sesión guardado en sessionStorage.
const CLAVE_SESION = 'ch_sesion'

export const sesion = {
  obtener() {
    try { return JSON.parse(sessionStorage.getItem(CLAVE_SESION)) } catch { return null }
  },
  guardar(datos) { sessionStorage.setItem(CLAVE_SESION, JSON.stringify(datos)) },
  cerrar() { sessionStorage.removeItem(CLAVE_SESION) },
}

export class ErrorApi extends Error {
  constructor(status, cuerpo) {
    super(cuerpo?.mensaje || 'Error inesperado')
    this.status = status
    this.codigo = cuerpo?.codigo
    this.detalles = cuerpo?.detalles
  }
}

async function solicitar(metodo, ruta, { params, cuerpo } = {}) {
  const url = new URL(ruta, window.location.origin)
  Object.entries(params || {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && String(v).trim() !== '') url.searchParams.set(k, v)
  })
  const s = sesion.obtener()
  const resp = await fetch(url, {
    method: metodo,
    headers: {
      'Content-Type': 'application/json',
      ...(s?.token ? { Authorization: `Bearer ${s.token}` } : {}),
    },
    body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
  })
  let datos = null
  try { datos = await resp.json() } catch { /* sin cuerpo */ }
  if (!resp.ok) {
    // errores de validación de FastAPI (422 con "detail")
    if (datos?.detail) datos = { codigo: 'Validacion', mensaje: 'Los datos enviados no son válidos.' }
    if (resp.status === 401 && s && datos?.codigo !== 'CredencialesInvalidas') {
      sesion.cerrar()
      window.dispatchEvent(new Event('sesion-expirada'))
    }
    throw new ErrorApi(resp.status, datos)
  }
  return datos
}

export const api = {
  get: (ruta, params) => solicitar('GET', ruta, { params }),
  post: (ruta, cuerpo) => solicitar('POST', ruta, { cuerpo }),
  put: (ruta, cuerpo) => solicitar('PUT', ruta, { cuerpo }),
  del: (ruta) => solicitar('DELETE', ruta),
}
