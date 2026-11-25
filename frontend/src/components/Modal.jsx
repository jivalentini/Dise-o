import { useEffect, useRef } from 'react'

// Cartel de mensajes (error, atención, éxito). No tapa los campos del formulario:
// se muestra como diálogo centrado sobre un fondo translúcido.
export default function Modal({ tipo = 'info', titulo, mensaje, detalles, botones = [], cualquierTecla }) {
  const primero = useRef(null)

  useEffect(() => {
    primero.current?.focus()
    if (!cualquierTecla) return
    const cerrar = (e) => { e.preventDefault(); cualquierTecla() }
    window.addEventListener('keydown', cerrar, { once: true })
    return () => window.removeEventListener('keydown', cerrar)
  }, [cualquierTecla])

  return (
    <div className="modal-fondo" role="dialog" aria-modal="true">
      <div className={`modal modal-${tipo}`}>
        <h3>{titulo}</h3>
        {mensaje && <p>{mensaje}</p>}
        {detalles?.length > 0 && (
          <ul className="modal-detalles">{detalles.map((d) => <li key={d}>{d}</li>)}</ul>
        )}
        {cualquierTecla && <p className="nota">Presione cualquier tecla para continuar</p>}
        {botones.length > 0 && (
          <div className="acciones">
            {botones.map((b, i) => (
              <button
                key={b.texto}
                ref={i === 0 ? primero : null}
                className={b.primario ? 'btn' : b.peligro ? 'btn btn-peligro' : 'btn btn-secundario'}
                onClick={b.accion}
              >
                {b.texto}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
