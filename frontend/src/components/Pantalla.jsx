import { IconoX } from './Iconos.jsx'

// Marco común de los wireframes: encabezado "[X] Título" + contenido + botonera inferior derecha.
// La X equivale a Salir / Cancelar de la pantalla.
export default function Pantalla({ titulo, onCerrar, children, pie }) {
  return (
    <>
      <header className="encabezado">
        {onCerrar && (
          <button className="btn-cerrar" onClick={onCerrar} aria-label="Salir" title="Salir"><IconoX /></button>
        )}
        <h1>{titulo}</h1>
      </header>
      <div className="cuerpo">{children}</div>
      {pie && <div className="pie">{pie}</div>}
    </>
  )
}
