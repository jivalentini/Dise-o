import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import Modal from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU026 - Completar cuestionario (actor: Candidato)
export default function Cuestionario({ onSalir }) {
  const [estado, setEstado] = useState(null) // EstadoCuestionarioDTO
  const [bloque, setBloque] = useState(null)
  const [respuestas, setRespuestas] = useState({}) // respuesta_id -> item_opcion_id
  const [faltantes, setFaltantes] = useState(new Set())
  const [mensaje, setMensaje] = useState(null)
  const [enviando, setEnviando] = useState(false)

  const terminar = (tipo, titulo, texto) =>
    setMensaje({ tipo, titulo, mensaje: texto, botones: [{ texto: 'Aceptar', primario: true, accion: onSalir }] })

  useEffect(() => {
    api.get('/api/cuestionario')
      .then((e) => { setEstado(e); if (e.paso === 'BLOQUE') mostrarBloque(e.bloque) })
      .catch((err) => terminar('error', 'ERROR', err.message)) // 1.A / 1.B / accesos superados
  }, [])

  const mostrarBloque = (b) => { setBloque(b); setRespuestas({}); setFaltantes(new Set()); window.scrollTo(0, 0) }

  const aceptarInstrucciones = async () => {
    try { mostrarBloque(await api.post('/api/cuestionario/iniciar')) }
    catch (err) { terminar('error', 'ERROR', err.message) }
  }

  const enviarBloque = async (e) => {
    e.preventDefault()
    const sinResponder = bloque.preguntas.filter((p) => !respuestas[p.respuesta_id])
    if (sinResponder.length) { // 6.A (validación también en el servidor)
      setFaltantes(new Set(sinResponder.map((p) => p.respuesta_id)))
      setMensaje({ tipo: 'error', titulo: 'ERROR', mensaje: 'Hay una o más preguntas sin responder:', detalles: sinResponder.map((p) => `Pregunta ${p.nro_orden}`), botones: [{ texto: 'Cerrar', primario: true, accion: () => setMensaje(null) }] })
      return
    }
    setEnviando(true)
    try {
      const r = await api.post('/api/cuestionario/bloques', {
        nro_bloque: bloque.nro_bloque,
        respuestas: bloque.preguntas.map((p) => ({ respuesta_id: p.respuesta_id, item_opcion_id: Number(respuestas[p.respuesta_id]) })),
      })
      if (r.completo) terminar('exito', 'ENVÍO EXITOSO', r.mensaje)
      else mostrarBloque(r.siguiente_bloque) // 8.A
    } catch (err) {
      if (err.codigo === 'PreguntasSinResponder') {
        setMensaje({ tipo: 'error', titulo: 'ERROR', mensaje: err.message, detalles: err.detalles, botones: [{ texto: 'Cerrar', primario: true, accion: () => setMensaje(null) }] })
      } else {
        terminar('error', 'ERROR', err.message)
      }
    } finally {
      setEnviando(false)
    }
  }

  if (!estado && !mensaje) return <p className="vacio">Cargando cuestionario…</p>

  if (estado?.paso === 'INSTRUCCIONES' && !bloque) {
    return (
      <Pantalla titulo="Cuestionario - Instrucciones" cu={estado.puesto}>
        <div className="panel instrucciones">
          <p>{estado.instrucciones}</p>
          <div className="acciones">
            <button className="btn btn-secundario" onClick={onSalir}>Cancelar</button>
            <button className="btn" autoFocus onClick={aceptarInstrucciones}>Aceptar</button>
          </div>
        </div>
        {mensaje && <Modal {...mensaje} />}
      </Pantalla>
    )
  }

  return (
    <Pantalla titulo="Cuestionario" cu={estado?.puesto}>
      {bloque && (
        <form onSubmit={enviarBloque}>
          <div className="progreso">
            <div className="progreso-barra" style={{ width: `${((bloque.nro_bloque - 1) / bloque.total_bloques) * 100}%` }} />
          </div>
          <p className="tenue">Paso {bloque.nro_bloque} de {bloque.total_bloques}. Al avanzar no podrá volver a este bloque.</p>
          {bloque.preguntas.map((p) => (
            <fieldset key={p.respuesta_id} className={`panel pregunta ${faltantes.has(p.respuesta_id) ? 'falta' : ''}`}>
              <legend>Pregunta {p.nro_orden}</legend>
              <p>{p.texto}</p>
              <label>Respuesta *
                <select value={respuestas[p.respuesta_id] || ''} onChange={(e) => {
                  setRespuestas({ ...respuestas, [p.respuesta_id]: e.target.value })
                  const n = new Set(faltantes); n.delete(p.respuesta_id); setFaltantes(n)
                }}>
                  <option value="">Seleccione</option>
                  {p.opciones.map((o) => <option key={o.item_opcion_id} value={o.item_opcion_id}>{o.descripcion}</option>)}
                </select>
              </label>
            </fieldset>
          ))}
          <div className="acciones pie">
            <button type="button" className="btn btn-secundario" onClick={onSalir}>Salir y continuar luego</button>
            <button className="btn" disabled={enviando}>{bloque.es_ultimo ? 'Finalizar' : 'Siguiente'}</button>
          </div>
        </form>
      )}
      {mensaje && <Modal {...mensaje} />}
    </Pantalla>
  )
}
