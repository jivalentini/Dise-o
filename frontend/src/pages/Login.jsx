import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import { Aviso } from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU001 - Autenticar usuario (no tiene wireframe propio: se usa el mismo estilo de las demás pantallas)
export default function Login({ onIngresar }) {
  const [tipoAcceso, setTipoAcceso] = useState(null) // 'CONSULTOR' | 'CANDIDATO'
  const [error, setError] = useState(null)
  const [cargando, setCargando] = useState(false)
  const [tipos, setTipos] = useState(['DNI'])
  const vacio = { usuario: '', contrasena: '', tipo_documento: 'DNI', nro_documento: '', clave: '' }
  const [f, setF] = useState(vacio)

  useEffect(() => { api.get('/api/auth/tipos-documento').then(setTipos).catch(() => {}) }, [])
  const cambiar = (campo, valor) => setF((x) => ({ ...x, [campo]: valor }))
  const elegir = (t) => { setTipoAcceso(t); setF(vacio); setError(null) }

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
      setF(vacio) // el sistema blanquea los campos
    } finally {
      setCargando(false)
    }
  }

  return (
    <Pantalla titulo="Capit@l Humano">
      <p className="tenue" style={{ textAlign: 'center' }}>Gestión de Evaluaciones de Perfiles · Seleccione el tipo de acceso</p>
      <div className="opciones-acceso">
        <button className={`btn ${tipoAcceso === 'CONSULTOR' ? 'btn-primario activo' : 'btn-contorno'}`} onClick={() => elegir('CONSULTOR')}>Ingresar como usuario consultor</button>
        <button className={`btn ${tipoAcceso === 'CANDIDATO' ? 'btn-primario activo' : 'btn-contorno'}`} onClick={() => elegir('CANDIDATO')}>Realizar cuestionario</button>
      </div>

      {tipoAcceso && (
        <form className="form-login" onSubmit={enviar}>
          {tipoAcceso === 'CONSULTOR' ? (
            <>
              <label className="campo"><span>Usuario *</span>
                <input autoFocus maxLength={15} placeholder="Ingresar" value={f.usuario} onChange={(e) => cambiar('usuario', mayus(e.target.value))} required />
              </label>
              <label className="campo"><span>Contraseña *</span>
                <input type="password" maxLength={20} placeholder="Ingresar" value={f.contrasena} onChange={(e) => cambiar('contrasena', e.target.value)} required />
              </label>
            </>
          ) : (
            <>
              <label className="campo"><span>Tipo *</span>
                <select value={f.tipo_documento} onChange={(e) => cambiar('tipo_documento', e.target.value)}>
                  {tipos.map((t) => <option key={t}>{t}</option>)}
                </select>
              </label>
              <label className="campo"><span>Número de documento *</span>
                <input autoFocus inputMode="numeric" maxLength={20} placeholder="Ingresar" value={f.nro_documento} onChange={(e) => cambiar('nro_documento', e.target.value.trim())} required />
              </label>
              <label className="campo"><span>Clave *</span>
                <input type="password" maxLength={8} placeholder="Ingresar" value={f.clave} onChange={(e) => cambiar('clave', mayus(e.target.value))} required />
              </label>
            </>
          )}
          <div className="fila-botones">
            <button type="button" className="btn btn-gris" onClick={() => elegir(null)}>Salir</button>
            <button className="btn btn-primario" disabled={cargando}>{cargando ? 'Validando…' : 'Ingresar'}</button>
          </div>
        </form>
      )}
      <p className="nota">Datos de prueba: consultor CONSULTOR / consultor123 · candidato DNI 30111222 / DEMO2026</p>
      {error && <Aviso tipo="error" intro={error} onCerrar={() => setError(null)} />}
    </Pantalla>
  )
}
