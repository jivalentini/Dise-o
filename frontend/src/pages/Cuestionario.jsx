import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { Aviso } from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU026 - Completar cuestionario (actor: Candidato). Wireframes págs. 30 a 34.
export default function Cuestionario({ onSalir }) {
  const [estado, setEstado] = useState(null) // EstadoCuestionarioDTO
  const [bloque, setBloque] = useState(null)
  const [respuestas, setRespuestas] = useState({})
  const [faltantes, setFaltantes] = useState(new Set())
  const [aviso, setAviso] = useState(null)
  const [terminado, setTerminado] = useState(false)
  const [enviando, setEnviando] = useState(false)

  const finalizarConError = (mensaje) => { setAviso({ tipo: 'error', intro: mensaje }); setTerminado(true); setBloque(null) }

  useEffect(() => {
    api.get('/api/cuestionario')
      .then((e) => { setEstado(e); if (e.paso === 'BLOQUE') mostrarBloque(e.bloque) })
      .catch((err) => finalizarConError(err.message)) // 1.A / 1.B / accesos superados
  }, [])

  const mostrarBloque = (b) => { setBloque(b); setRespuestas({}); setFaltantes(new Set()); window.scrollTo(0, 0) }

  const aceptarInstrucciones = async () => {
    try { mostrarBloque(await api.post('/api/cuestionario/iniciar')) } catch (err) { finalizarConError(err.message) }
  }

  const siguiente = async () => {
    const sinResponder = bloque.preguntas.filter((p) => !respuestas[p.respuesta_id])
    if (sinResponder.length) { // 6.A: se mantiene el bloque y lo ya respondido
      setFaltantes(new Set(sinResponder.map((p) => p.respuesta_id)))
      setAviso({ tipo: 'error', intro: 'Hay una o más preguntas sin responder.' })
      return
    }
    setEnviando(true)
    setAviso(null)
    try {
      const r = await api.post('/api/cuestionario/bloques', {
        nro_bloque: bloque.nro_bloque,
        respuestas: bloque.preguntas.map((p) => ({ respuesta_id: p.respuesta_id, item_opcion_id: Number(respuestas[p.respuesta_id]) })),
      })
      if (r.completo) {
        setAviso({ tipo: 'exito', titulo: 'Envío exitoso', intro: `${r.mensaje}.` })
        setTerminado(true)
        setBloque(null)
      } else {
        mostrarBloque(r.siguiente_bloque) // 8.A
      }
    } catch (err) {
      if (err.codigo === 'PreguntasSinResponder') setAviso({ tipo: 'error', intro: err.message, lineas: err.detalles })
      else finalizarConError(err.message)
    } finally {
      setEnviando(false)
    }
  }

  const avisoVisible = aviso && <Aviso {...aviso} onCerrar={() => setAviso(null)} />

  if (terminado) {
    return (
      <Pantalla titulo="Cuestionario" onCerrar={onSalir} pie={<button className="btn btn-primario" onClick={onSalir}>Salir</button>}>
        <p className="vacio" style={{ textAlign: 'center' }}>El caso de uso ha finalizado.</p>
        {avisoVisible}
      </Pantalla>
    )
  }

  if (!estado) return <p className="vacio" style={{ textAlign: 'center' }}>Cargando cuestionario…</p>

  if (estado.paso === 'INSTRUCCIONES' && !bloque) {
    return (
      <Pantalla titulo="Cuestionario - Instrucciones" onCerrar={onSalir}>
        <div className="instrucciones">
          <p>{estado.instrucciones}</p>
          <div className="fila-botones">
            <button className="btn btn-gris" onClick={onSalir}>Cancelar</button>
            <button className="btn btn-primario" autoFocus onClick={aceptarInstrucciones}>Aceptar</button>
          </div>
        </div>
        {avisoVisible}
      </Pantalla>
    )
  }

  return (
    <Pantalla
      titulo="Cuestionario"
      onCerrar={onSalir}
      pie={bloque && <button className="btn btn-primario" disabled={enviando} onClick={siguiente}>{bloque.es_ultimo ? 'Finalizar' : 'Siguiente'}</button>}
    >
      {bloque && (
        <>
          <p className="progreso">{estado.puesto} · Paso {bloque.nro_bloque} de {bloque.total_bloques}. Al avanzar no podrá volver a este bloque; puede cerrar con la X y continuar más tarde.</p>
          <div className="preguntas">
            {bloque.preguntas.map((p) => (
              <div key={p.respuesta_id} className="tarjeta-pregunta">
                <h4>Pregunta {p.nro_orden}</h4>
                <p>{p.texto}</p>
                <label className="campo"><span>Respuesta*</span>
                  <select className={faltantes.has(p.respuesta_id) ? 'campo-error' : ''} value={respuestas[p.respuesta_id] || ''}
                    onChange={(e) => {
                      setRespuestas({ ...respuestas, [p.respuesta_id]: e.target.value })
                      const n = new Set(faltantes); n.delete(p.respuesta_id); setFaltantes(n)
                    }}>
                    <option value="">Seleccione</option>
                    {p.opciones.map((o) => <option key={o.item_opcion_id} value={o.item_opcion_id}>{o.descripcion}</option>)}
                  </select>
                </label>
              </div>
            ))}
          </div>
        </>
      )}
      {avisoVisible}
    </Pantalla>
  )
}
