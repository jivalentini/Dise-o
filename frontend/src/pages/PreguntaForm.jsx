import { useEffect, useMemo, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import Modal from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

const MAX = 300
const VACIO = { competencia_id: '', factor_id: '', nombre: '', texto: '', descripcion: '', opcion_respuesta_id: '' }

// CU021 - Dar de alta pregunta  /  CU022 - Modificar pregunta (si recibe preguntaId)
export default function PreguntaForm({ preguntaId, onTerminar }) {
  const [competencias, setCompetencias] = useState([])
  const [factores, setFactores] = useState([])
  const [opciones, setOpciones] = useState([])
  const [f, setF] = useState(VACIO)
  const [pond, setPond] = useState({}) // item_opcion_id -> ponderación
  const [mensaje, setMensaje] = useState(null)
  const esAlta = !preguntaId

  // Carga de competencias y opciones de respuesta (a través de sus gestores)
  useEffect(() => {
    Promise.all([api.get('/api/competencias'), api.get('/api/opciones-respuesta')]).then(([c, o]) => {
      setCompetencias(c)
      setOpciones(o)
    })
  }, [])

  // Modificación: precarga los datos de la pregunta
  useEffect(() => {
    if (!preguntaId) return
    api.get(`/api/preguntas/${preguntaId}`).then((p) => {
      setF({
        competencia_id: String(p.competencia_id), factor_id: String(p.factor_id), nombre: p.nombre, texto: p.texto,
        descripcion: p.descripcion || '', opcion_respuesta_id: String(p.opcion_respuesta_id),
      })
      setPond(Object.fromEntries(p.ponderaciones.map((x) => [x.item_opcion_id, String(x.ponderacion)])))
    })
  }, [preguntaId])

  // Al seleccionar una competencia se cargan sus factores
  useEffect(() => {
    if (!f.competencia_id) { setFactores([]); return }
    api.get(`/api/competencias/${f.competencia_id}/factores`).then(setFactores)
  }, [f.competencia_id])

  const opcion = useMemo(() => opciones.find((o) => String(o.id) === f.opcion_respuesta_id), [opciones, f.opcion_respuesta_id])
  const suma = opcion ? opcion.items.reduce((s, i) => s + (parseFloat(pond[i.id]) || 0), 0) : 0

  const cambiar = (campo, valor) => setF((x) => ({ ...x, [campo]: valor }))
  const cambiarCompetencia = (v) => setF((x) => ({ ...x, competencia_id: v, factor_id: '' }))
  const cambiarOpcion = (v) => { cambiar('opcion_respuesta_id', v); setPond({}) }

  const aceptar = async (e) => {
    e.preventDefault()
    const cuerpo = {
      competencia_id: f.competencia_id ? Number(f.competencia_id) : null,
      factor_id: f.factor_id ? Number(f.factor_id) : null,
      nombre: f.nombre, texto: f.texto, descripcion: f.descripcion,
      opcion_respuesta_id: f.opcion_respuesta_id ? Number(f.opcion_respuesta_id) : null,
      ponderaciones: (opcion?.items || []).map((i) => ({
        item_opcion_id: i.id, ponderacion: pond[i.id] === undefined || pond[i.id] === '' ? null : Number(pond[i.id]),
      })),
    }
    try {
      const p = esAlta ? await api.post('/api/preguntas', cuerpo) : await api.put(`/api/preguntas/${preguntaId}`, cuerpo)
      if (esAlta) {
        setMensaje({
          tipo: 'exito', titulo: '¡Éxito!', mensaje: `La Pregunta ${p.nombre} se ha creado correctamente. ¿Desea cargar otra?`,
          botones: [
            { texto: 'NO', accion: () => onTerminar(true) },
            { texto: 'SI', primario: true, accion: () => { setF(VACIO); setPond({}); setMensaje(null) } },
          ],
        })
      } else {
        setMensaje({ tipo: 'exito', titulo: '¡Éxito!', mensaje: `La Pregunta ${p.nombre} se ha modificado correctamente.`, botones: [{ texto: 'Aceptar', primario: true, accion: () => onTerminar(true) }] })
      }
    } catch (err) {
      // 2.A / 2.B / 2.C / ponderaciones: se muestran TODAS las omisiones y el CU vuelve al paso 2
      const titulos = { DatosIncompletos: 'Los campos están incompletos:', LongitudExcedida: 'Los campos tienen demasiados caracteres:' }
      setMensaje({
        tipo: 'error', titulo: 'ERROR', mensaje: titulos[err.codigo] || err.message, detalles: err.codigo === 'PonderacionInvalida' ? null : err.detalles,
        botones: [{ texto: 'Cerrar', primario: true, accion: () => setMensaje(null) }],
      })
    }
  }

  const contador = (v) => <span className={`contador ${v.length > MAX ? 'excedido' : ''}`}>{v.length}/{MAX}</span>

  return (
    <Pantalla titulo={esAlta ? 'Alta de pregunta' : 'Modificar pregunta'} cu={esAlta ? 'CU021' : 'CU022'}>
      <form className="formulario panel" onSubmit={aceptar} noValidate>
        <div className="fila-2">
          <label>Competencia *
            <select value={f.competencia_id} onChange={(e) => cambiarCompetencia(e.target.value)}>
              <option value="">Seleccione</option>
              {competencias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
            </select>
          </label>
          <label>Factor *
            <select value={f.factor_id} onChange={(e) => cambiar('factor_id', e.target.value)} disabled={!f.competencia_id}>
              <option value="">Seleccione</option>
              {factores.map((x) => <option key={x.id} value={x.id}>{x.nombre}</option>)}
            </select>
          </label>
        </div>
        <label>Nombre de pregunta * {contador(f.nombre)}
          <input placeholder="EJ: CONSULTA/S SOBRE EL DÍA" value={f.nombre} onChange={(e) => cambiar('nombre', mayus(e.target.value))} />
        </label>
        <label>Pregunta * {contador(f.texto)}
          <textarea rows={2} placeholder="EJ: ¿QUÉ HORA ES?" value={f.texto} onChange={(e) => cambiar('texto', mayus(e.target.value))} />
        </label>
        <label>Descripción {contador(f.descripcion)}
          <textarea rows={2} value={f.descripcion} onChange={(e) => cambiar('descripcion', mayus(e.target.value))} />
        </label>
        <label>Respuesta *
          <select value={f.opcion_respuesta_id} onChange={(e) => cambiarOpcion(e.target.value)}>
            <option value="">Seleccione</option>
            {opciones.map((o) => <option key={o.id} value={o.id}>{o.nombre}</option>)}
          </select>
        </label>

        {opcion && (
          <table className="grilla compacta">
            <thead><tr><th>Orden</th><th>Descripción</th><th>Ponderación</th></tr></thead>
            <tbody>
              {opcion.items.map((i) => (
                <tr key={i.id}>
                  <td>{i.orden}</td>
                  <td>{i.descripcion}</td>
                  <td><input className="num" type="number" min="0" max="10" step="0.5" value={pond[i.id] ?? ''} onChange={(e) => setPond((p) => ({ ...p, [i.id]: e.target.value }))} /></td>
                </tr>
              ))}
            </tbody>
            <tfoot><tr><td colSpan={2}>Total (debe sumar 10)</td><td className={suma === 10 ? 'ok' : 'mal'}>{suma}</td></tr></tfoot>
          </table>
        )}

        <div className="acciones">
          <button type="button" className="btn btn-secundario" title="CU033 fuera del alcance de esta entrega"
            onClick={() => setMensaje({ tipo: 'info', titulo: 'Generar con IA', mensaje: 'El CU033 - Generar pregunta con IA no forma parte de esta entrega.', botones: [{ texto: 'Aceptar', primario: true, accion: () => setMensaje(null) }] })}>
            Generar con IA
          </button>
          <span className="espacio" />
          <button type="button" className="btn btn-secundario" onClick={() => onTerminar(false)}>Cancelar</button>
          <button className="btn">Aceptar</button>
        </div>
      </form>
      {mensaje && <Modal {...mensaje} />}
    </Pantalla>
  )
}
