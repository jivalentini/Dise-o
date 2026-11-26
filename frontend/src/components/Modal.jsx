import { useEffect, useRef } from 'react'
import { IconoCheck, IconoError, IconoInfo } from './Iconos.jsx'

// Aviso arriba a la derecha (ERROR en rojo / ENVÍO EXITOSO en verde), como en los wireframes.
export function Aviso({ tipo = 'error', titulo, intro, lineas, cierre, onCerrar }) {
  return (
    <div className={`aviso aviso-${tipo}`} role="alert">
      {tipo === 'error' ? <IconoError /> : <IconoCheck />}
      <div>
        <div className="titulo">{titulo || (tipo === 'error' ? 'Error' : 'Envío exitoso')}</div>
        {intro && <div>{intro}</div>}
        {lineas?.length > 0 && <ul>{lineas.map((l) => <li key={l}>{l}</li>)}</ul>}
        {cierre && <div>{cierre}</div>}
      </div>
      {onCerrar && <button className="x" onClick={onCerrar} aria-label="Cerrar">×</button>}
    </div>
  )
}

// Cartel grande "ATENCIÓN" (CU023). Si recibe cualquierTecla, se cierra con cualquier tecla.
export function Atencion({ principal, secundario, italica, botones = [], cualquierTecla }) {
  const primero = useRef(null)
  useEffect(() => {
    primero.current?.focus()
    if (!cualquierTecla) return
    const fin = (e) => { e.preventDefault(); cualquierTecla() }
    const t = setTimeout(() => {
      window.addEventListener('keydown', fin, { once: true })
      window.addEventListener('mousedown', fin, { once: true })
    }, 150)
    return () => { clearTimeout(t); window.removeEventListener('keydown', fin); window.removeEventListener('mousedown', fin) }
  }, [cualquierTecla])
  return (
    <div className="velo" role="dialog" aria-modal="true">
      <div className="dialogo dialogo-atencion">
        <h2>ATENCIÓN</h2>
        <p className="principal">{principal}</p>
        {secundario && <p className="secundario">{secundario}</p>}
        {italica && <p className="italica">{italica}</p>}
        {botones.length > 0 && (
          <div className="fila-botones">
            {botones.map((b, i) => (
              <button key={b.texto} ref={i === 0 ? primero : null} className={`btn ${b.primario ? 'btn-primario' : 'btn-gris'}`} onClick={b.accion}>{b.texto}</button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

// Diálogo chico (¡Éxito! ... ¿Desea cargar otra?  No / Sí), también para confirmaciones simples.
export default function Modal({ tipo = 'info', titulo, mensaje, detalles, botones = [] }) {
  const primero = useRef(null)
  useEffect(() => { primero.current?.focus() }, [])
  const icono = tipo === 'error' ? <IconoError /> : tipo === 'exito' ? <IconoCheck /> : <IconoInfo />
  return (
    <div className="velo" role="dialog" aria-modal="true">
      <div className="dialogo dialogo-chico">
        <div className="cabecera" style={{ color: tipo === 'error' ? 'var(--rojo)' : tipo === 'exito' ? 'var(--verde)' : 'inherit' }}>{icono}{titulo}</div>
        {mensaje && <p className="mensaje">{mensaje}</p>}
        {detalles?.length > 0 && <ul>{detalles.map((d) => <li key={d}>{d}</li>)}</ul>}
        <div className="fila-botones">
          {botones.map((b) => (
            <button key={b.texto} ref={b.primario ? primero : null} className={`btn ${b.primario ? 'btn-primario' : 'btn-gris'}`} onClick={b.accion}>{b.texto}</button>
          ))}
        </div>
      </div>
    </div>
  )
}
