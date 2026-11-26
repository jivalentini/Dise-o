import { useEffect, useMemo, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import Modal, { Aviso } from '../components/Modal.jsx'
import { IconoIA } from '../components/Iconos.jsx'
import Pantalla from '../components/Pantalla.jsx'

const MAX = 300
const VACIO = { competencia_id: '', factor_id: '', nombre: '', texto: '', descripcion: '', opcion_respuesta_id: '' }
// etiqueta que devuelve el backend -> campo del formulario (para marcarlo en rojo)
const CAMPO_DE = {
  'Competencia': 'competencia_id', 'Factor': 'factor_id', 'Nombre de pregunta': 'nombre', 'Nombre de la pregunta': 'nombre',
  'Pregunta': 'texto', 'Descripción': 'descripcion', 'Respuesta': 'opcion_respuesta_id',
}

// CU021 - Dar de alta pregunta (wireframes págs. 16 a 21) / CU022 - Modificar pregunta (misma pantalla)
export default function PreguntaForm({ preguntaId, onTerminar }) {
  const [competencias, setCompetencias] = useState([])
  const [factores, setFactores] = useState([])
  const [opciones, setOpciones] = useState([])
  const [f, setF] = useState(VACIO)
  const [pond, setPond] = useState({})
  const [errores, setErrores] = useState(new Set())
  const [aviso, setAviso] = useState(null)
  const [dialogo, setDialogo] = useState(null)
  const esAlta = !preguntaId

  // Carga de competencias y opciones de respuesta a través de sus gestores
  useEffect(() => {
    Promise.all([api.get('/api/competencias'), api.get('/api/opciones-respuesta')]).then(([c, o]) => { setCompetencias(c); setOpciones(o) })
  }, [])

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

  // Al seleccionar una Competencia, el sistema carga sus Factores
  useEffect(() => {
    if (!f.competencia_id) { setFactores([]); return }
    api.get(`/api/competencias/${f.competencia_id}/factores`).then(setFactores)
  }, [f.competencia_id])

  const opcion = useMemo(() => opciones.find((o) => String(o.id) === f.opcion_respuesta_id), [opciones, f.opcion_respuesta_id])
  const suma = opcion ? opcion.items.reduce((s, i) => s + (parseFloat(pond[i.id]) || 0), 0) : 0

  const cambiar = (campo, valor) => {
    setF((x) => ({ ...x, [campo]: valor, ...(campo === 'competencia_id' ? { factor_id: '' } : {}) }))
    if (campo === 'opcion_respuesta_id') setPond({})
    if (errores.has(campo)) { const n = new Set(errores); n.delete(campo); setErrores(n) }
  }
  const cls = (campo) => (errores.has(campo) ? 'campo-error' : '')

  const aceptar = async () => {
    setAviso(null)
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
      setErrores(new Set())
      setDialogo(esAlta
        ? { tipo: 'info', titulo: '¡Éxito!', mensaje: `La pregunta "${p.nombre}" se ha creado. ¿Desea cargar otra?`,
            botones: [
              { texto: 'No', accion: () => onTerminar(true) },
              { texto: 'Sí', primario: true, accion: () => { setF(VACIO); setPond({}); setDialogo(null) } },
            ] }
        : { tipo: 'info', titulo: '¡Éxito!', mensaje: `La pregunta "${p.nombre}" se ha modificado.`,
            botones: [{ texto: 'Aceptar', primario: true, accion: () => onTerminar(true) }] })
    } catch (err) {
      // Se informan TODAS las omisiones / excesos sin tapar campos ni botones (2.A, 2.B, 2.C)
      const detalles = err.detalles || []
      let marcar = detalles.map((d) => CAMPO_DE[d]).filter(Boolean)
      let cierre = err.message
      if (err.codigo === 'DatosIncompletos') cierre = '¡Están incompletos!'
      if (err.codigo === 'LongitudExcedida') cierre = '¡Tienen demasiados caracteres!'
      if (err.codigo === 'PreguntaExistente') { cierre = `¡${err.message.replace(/\.$/, '')}!`; marcar = [...marcar, 'competencia_id', 'factor_id'] }
      if (err.codigo === 'PonderacionInvalida') { marcar = ['ponderaciones']; setAviso({ intro: err.message }) }
      else setAviso(detalles.length ? { intro: 'Los campos:', lineas: detalles, cierre } : { intro: err.message })
      setErrores(new Set(marcar))
    }
  }

  const area = (campo, placeholder) => (
    <div className="con-contador">
      <textarea className={cls(campo)} placeholder={placeholder} value={f[campo]} onChange={(e) => cambiar(campo, mayus(e.target.value))} />
      <span className={`contador ${f[campo].length > MAX ? 'excedido' : ''}`}>{Math.max(0, MAX - f[campo].length)}</span>
    </div>
  )

  return (
    <Pantalla
      titulo={esAlta ? 'Alta de pregunta' : 'Modificar pregunta'}
      onCerrar={() => onTerminar(false)}
      pie={<>
        <button className="btn btn-contorno" title="CU033 - fuera del alcance de esta entrega"
          onClick={() => setAviso({ intro: 'El CU033 - Generar pregunta con IA no forma parte de esta entrega.' })}><IconoIA /> Generar con IA</button>
        <button className="btn btn-gris" onClick={() => onTerminar(false)}>Cancelar</button>
        <button className="btn btn-primario" onClick={aceptar}>Aceptar</button>
      </>}
    >
      <div className="criterios formulario-alta">
        <label className="campo"><span>Competencia *</span>
          <select className={cls('competencia_id')} value={f.competencia_id} onChange={(e) => cambiar('competencia_id', e.target.value)}>
            <option value="">Seleccione</option>
            {competencias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
        </label>
        <label className="campo"><span>Factor *</span>
          <select className={cls('factor_id')} value={f.factor_id} disabled={!f.competencia_id} onChange={(e) => cambiar('factor_id', e.target.value)}>
            <option value="">Seleccione</option>
            {factores.map((x) => <option key={x.id} value={x.id}>{x.nombre}</option>)}
          </select>
        </label>
        <label className="campo"><span>Nombre de pregunta *</span>{area('nombre', 'Ej: Consulta/s sobre el día.')}</label>
        <label className="campo"><span>Pregunta *</span>{area('texto', 'Ej: ¿Qué hora es?')}</label>
        <label className="campo"><span>Respuesta *</span>
          <select className={cls('opcion_respuesta_id')} value={f.opcion_respuesta_id} onChange={(e) => cambiar('opcion_respuesta_id', e.target.value)}>
            <option value="">Seleccione</option>
            {opciones.map((o) => <option key={o.id} value={o.id}>{o.nombre}</option>)}
          </select>
        </label>
        {opcion && (
          <table className="tabla-simple" style={{ width: 460 }}>
            <thead><tr><th>Orden</th><th>Descripción</th><th>Ponderación</th></tr></thead>
            <tbody>
              {opcion.items.map((i) => (
                <tr key={i.id}>
                  <td className="centro">{i.orden}</td>
                  <td>{i.descripcion}</td>
                  <td className="centro">
                    <input className={errores.has('ponderaciones') ? 'campo-error' : ''} type="number" min="0" max="10" step="0.5" style={{ width: 80 }}
                      value={pond[i.id] ?? ''} onChange={(e) => { setPond((p) => ({ ...p, [i.id]: e.target.value })); setErrores(new Set()) }} />
                  </td>
                </tr>
              ))}
              <tr><td colSpan={2}><strong>Total (debe sumar 10)</strong></td><td className="centro" style={{ color: suma === 10 ? 'var(--verde)' : 'var(--rojo)', fontWeight: 700 }}>{suma}</td></tr>
            </tbody>
          </table>
        )}
        <label className="campo"><span>Descripción</span>{area('descripcion', '')}</label>
      </div>
      {aviso && <Aviso tipo="error" {...aviso} onCerrar={() => setAviso(null)} />}
      {dialogo && <Modal {...dialogo} />}
    </Pantalla>
  )
}
