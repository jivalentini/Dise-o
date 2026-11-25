import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import Modal from '../components/Modal.jsx'

// CU001 - Autenticar usuario
export default function Login({ onIngresar }) {
  const [tipoAcceso, setTipoAcceso] = useState(null) // 'CONSULTOR' | 'CANDIDATO'
  const [error, setError] = useState(null)
  const [cargando, setCargando] = useState(false)
  const [tipos, setTipos] = useState(['DNI'])
  const vacio = { usuario: '', contrasena: '', tipo_documento: 'DNI', nro_documento: '', clave: '' }
  const [f, setF] = useState(vacio)

  useEffect(() => { api.get('/api/auth/tipos-documento').then(setTipos).catch(() => {}) }, [])

  const cambiar = (campo, valor) => setF((x) => ({ ...x, [campo]: valor }))

  const enviar = async (e) => {
    e.preventDefault()
    setCargando(true)
    try {
      const datos = tipoAcceso === 'CONSULTOR'
        ? await api.post('/api/auth/consultor', { usuario: f.usuario, contrasena: f.contrasena })
        : await api.post('/api/auth/candidato', { tipo_documento: f.tipo_documento, nro_documento: f.nro_documento, clave: f.clave })
      onIngresar(datos)
    } catch (err) {
      setError(err.message)
    } finally {
      setCargando(false)
    }
  }

  const cerrarError = () => { setError(null); setF(vacio) } // el sistema blanquea los campos

  return (
    <div className="login-fondo">
      <div className="login-tarjeta">
        <h1>Capit@l <strong>Humano</strong></h1>
        <p className="sub">Gestión de Evaluaciones de Perfiles</p>

        <div className="selector-acceso" role="tablist">
          <button type="button" className={tipoAcceso === 'CONSULTOR' ? 'activo' : ''} onClick={() => { setTipoAcceso('CONSULTOR'); setF(vacio) }}>
            Ingresar como usuario consultor
          </button>
          <button type="button" className={tipoAcceso === 'CANDIDATO' ? 'activo' : ''} onClick={() => { setTipoAcceso('CANDIDATO'); setF(vacio) }}>
            Realizar cuestionario
          </button>
        </div>

        {tipoAcceso && (
          <form onSubmit={enviar} className="formulario">
            {tipoAcceso === 'CONSULTOR' ? (
              <>
                <label>Usuario
                  <input autoFocus maxLength={15} value={f.usuario} onChange={(e) => cambiar('usuario', mayus(e.target.value))} required />
                </label>
                <label>Contraseña
                  <input type="password" maxLength={20} value={f.contrasena} onChange={(e) => cambiar('contrasena', e.target.value)} required />
                </label>
              </>
            ) : (
              <>
                <div className="fila-2">
                  <label>Tipo
                    <select value={f.tipo_documento} onChange={(e) => cambiar('tipo_documento', e.target.value)}>
                      {tipos.map((t) => <option key={t}>{t}</option>)}
                    </select>
                  </label>
                  <label>Número de documento
                    <input autoFocus inputMode="numeric" maxLength={20} value={f.nro_documento} onChange={(e) => cambiar('nro_documento', e.target.value.trim())} required />
                  </label>
                </div>
                <label>Clave
                  <input type="password" maxLength={8} value={f.clave} onChange={(e) => cambiar('clave', mayus(e.target.value))} required />
                </label>
              </>
            )}
            <div className="acciones">
              <button type="button" className="btn btn-secundario" onClick={() => setTipoAcceso(null)}>Salir</button>
              <button className="btn" disabled={cargando}>{cargando ? 'Validando…' : 'Ingresar'}</button>
            </div>
          </form>
        )}
        <p className="nota">Prueba: consultor <code>CONSULTOR / consultor123</code> · candidato <code>DNI 30111222 / DEMO2026</code></p>
      </div>
      {error && <Modal tipo="error" titulo="Error" mensaje={error} botones={[{ texto: 'Cerrar', primario: true, accion: cerrarError }]} />}
    </div>
  )
}
