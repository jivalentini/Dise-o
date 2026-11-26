import Pantalla from '../components/Pantalla.jsx'

const OPCIONES = [
  { id: 'preguntas', titulo: 'Preguntas', cu: 'CU020' },
  { id: 'evaluar', titulo: 'Evaluar Candidatos', cu: 'CU025' },
  { id: 'orden', titulo: 'Orden de Méritos', cu: 'CU028' },
]

// Pantalla principal del perfil Consultor (CU001 paso 6)
export default function Menu({ irA }) {
  return (
    <Pantalla titulo="Pantalla principal">
      <nav className="menu">
        {OPCIONES.map((o) => (
          <button key={o.id} className="btn btn-contorno" onClick={() => irA(o.id)}>
            {o.titulo} <small>{o.cu}</small>
          </button>
        ))}
      </nav>
    </Pantalla>
  )
}
