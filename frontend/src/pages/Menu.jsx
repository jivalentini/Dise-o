import Pantalla from '../components/Pantalla.jsx'

const OPCIONES = [
  { id: 'preguntas', titulo: 'Preguntas', cu: 'CU020 · CU021 · CU022 · CU023', texto: 'Buscar, crear, modificar y dar de baja preguntas.' },
  { id: 'evaluar', titulo: 'Evaluar Candidatos', cu: 'CU025', texto: 'Asignar candidatos a un puesto y generar sus claves de ingreso.' },
  { id: 'orden', titulo: 'Orden de Méritos', cu: 'CU028', texto: 'Emitir e imprimir el orden de mérito de un puesto.' },
]

export default function Menu({ irA }) {
  return (
    <Pantalla titulo="Pantalla principal" cu="Perfil Consultor">
      <div className="tarjetas">
        {OPCIONES.map((o) => (
          <button key={o.id} className="tarjeta" onClick={() => irA(o.id)}>
            <span className="cu">{o.cu}</span>
            <h3>{o.titulo}</h3>
            <p>{o.texto}</p>
          </button>
        ))}
      </div>
    </Pantalla>
  )
}
