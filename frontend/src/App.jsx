import { useEffect, useState } from 'react'
import { sesion } from './services/api.js'
import Login from './pages/Login.jsx'
import Menu from './pages/Menu.jsx'
import GestionarPreguntas from './pages/GestionarPreguntas.jsx'
import EvaluarCandidatos from './pages/EvaluarCandidatos.jsx'
import OrdenMerito from './pages/OrdenMerito.jsx'
import Cuestionario from './pages/Cuestionario.jsx'

const PANTALLAS = {
  menu: Menu,
  preguntas: GestionarPreguntas,
  evaluar: EvaluarCandidatos,
  orden: OrdenMerito,
}

export default function App() {
  const [usuario, setUsuario] = useState(() => sesion.obtener())
  const [pantalla, setPantalla] = useState('menu')

  useEffect(() => {
    const expirada = () => setUsuario(null)
    window.addEventListener('sesion-expirada', expirada)
    return () => window.removeEventListener('sesion-expirada', expirada)
  }, [])

  const salir = () => { sesion.cerrar(); setUsuario(null); setPantalla('menu') }
  const ingresar = (datos) => { sesion.guardar(datos); setUsuario(datos); setPantalla('menu') }

  if (!usuario) return <Login onIngresar={ingresar} />

  const Actual = PANTALLAS[pantalla] || Menu
  return (
    <div className="app">
      <header className="barra">
        <button className="marca" onClick={() => usuario.perfil === 'CONSULTOR' && setPantalla('menu')}>
          Capit@l <strong>Humano</strong>
        </button>
        <div className="barra-usuario">
          <span>{usuario.perfil === 'CONSULTOR' ? 'Consultor' : 'Candidato'} · {usuario.nombre}</span>
          <button className="btn btn-claro" onClick={salir}>Cerrar sesión</button>
        </div>
      </header>
      <main className="contenido">
        {usuario.perfil === 'CANDIDATO'
          ? <Cuestionario onSalir={salir} />
          : <Actual irA={setPantalla} volver={() => setPantalla('menu')} />}
      </main>
    </div>
  )
}
