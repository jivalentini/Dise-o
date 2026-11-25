import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import Modal from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'
import PreguntaForm from './PreguntaForm.jsx'

// CU020 - Gestionar Preguntas (extiende a CU021, CU022 y CU023)
export default function GestionarPreguntas({ volver }) {
  const [competencias, setCompetencias] = useState([])
  const [factores, setFactores] = useState([])
  const [criterios, setCriterios] = useState({ competencia_id: '', factor_id: '', nombre: '' })
  const [ultimaBusqueda, setUltimaBusqueda] = useState(null)
  const [preguntas, setPreguntas] = useState(null)
  const [seleccionada, setSeleccionada] = useState(null)
  const [subpantalla, setSubpantalla] = useState(null) // {tipo: 'alta'|'modificar', id}
  const [mensaje, setMensaje] = useState(null)

  useEffect(() => { api.get('/api/competencias').then(setCompetencias) }, [])
  useEffect(() => {
    if (!criterios.competencia_id) { setFactores([]); return }
    api.get(`/api/competencias/${criterios.competencia_id}/factores`).then(setFactores)
  }, [criterios.competencia_id])

  const cerrarMensaje = () => setMensaje(null)
  const error = (texto) => setMensaje({ tipo: 'error', titulo: 'ERROR', mensaje: texto, botones: [{ texto: 'Cerrar', primario: true, accion: cerrarMensaje }] })

  const ejecutarBusqueda = async (c) => {
    try {
      const filas = await api.get('/api/preguntas', c)
      setPreguntas(filas)
      setSeleccionada(null)
      setUltimaBusqueda(c)
    } catch (e) { error(e.message) }
  }

  const buscar = (e) => {
    e.preventDefault()
    if (!criterios.competencia_id && !criterios.factor_id && !criterios.nombre.trim()) {
      error('Debe ingresar al menos un criterio de búsqueda.') // paso 3
      return
    }
    ejecutarBusqueda(criterios)
  }

  // Al volver de CU021/CU022/CU023 el sistema actualiza la grilla
  const actualizarGrilla = () => { if (ultimaBusqueda) ejecutarBusqueda(ultimaBusqueda) }

  const terminarSubpantalla = () => { setSubpantalla(null); actualizarGrilla() }

  const exigirSeleccion = () => {
    if (!seleccionada) { error('Debe seleccionar una pregunta de la lista.'); return false }
    return true
  }

  // CU023 - Dar de baja pregunta
  const eliminar = () => {
    if (!exigirSeleccion()) return
    const p = seleccionada
    setMensaje({
      tipo: 'atencion', titulo: 'ATENCIÓN',
      mensaje: `Los datos de la pregunta ${p.nombre} serán eliminados del sistema.`,
      botones: [
        { texto: 'ELIMINAR', peligro: true, accion: async () => {
          try {
            await api.del(`/api/preguntas/${p.id}`)
            const fin = () => { setMensaje(null); actualizarGrilla() }
            setMensaje({ tipo: 'exito', titulo: 'ATENCIÓN', mensaje: `Los datos de la pregunta ${p.nombre} han sido eliminados del sistema.`, cualquierTecla: fin, botones: [{ texto: 'Continuar', primario: true, accion: fin }] })
          } catch (e) { error(e.message) }
        } },
        { texto: 'CANCELAR', accion: cerrarMensaje },
      ],
    })
  }

  if (subpantalla) {
    return <PreguntaForm preguntaId={subpantalla.tipo === 'modificar' ? subpantalla.id : null} onTerminar={terminarSubpantalla} />
  }

  return (
    <Pantalla titulo="Preguntas" cu="CU020 · Gestionar Preguntas">
      <div className="dos-columnas">
        <form className="formulario panel" onSubmit={buscar}>
          <h4>Ingrese los criterios para su búsqueda</h4>
          <label>Competencia
            <select value={criterios.competencia_id} onChange={(e) => setCriterios({ ...criterios, competencia_id: e.target.value, factor_id: '' })}>
              <option value="">Seleccione</option>
              {competencias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
            </select>
          </label>
          <label>Factor
            <select value={criterios.factor_id} disabled={!criterios.competencia_id} onChange={(e) => setCriterios({ ...criterios, factor_id: e.target.value })}>
              <option value="">Seleccione</option>
              {factores.map((f) => <option key={f.id} value={f.id}>{f.nombre}</option>)}
            </select>
          </label>
          <label>Nombre de pregunta
            <input placeholder="EJ: CONSULTA/S SOBRE EL DÍA" value={criterios.nombre} onChange={(e) => setCriterios({ ...criterios, nombre: mayus(e.target.value) })} />
          </label>
          <div className="acciones">
            <button className="btn">Buscar</button>
          </div>
          <div className="acciones">
            <button type="button" className="btn btn-secundario" onClick={volver}>Salir</button>
            <button type="button" className="btn btn-secundario" onClick={() => setSubpantalla({ tipo: 'alta' })}>Nuevo</button>
          </div>
        </form>

        <div className="panel">
          <div className="panel-titulo">
            <h4>Coincidencias {preguntas && <span className="badge">{preguntas.length}</span>}</h4>
            <div className="acciones">
              <button className="btn btn-secundario" disabled={!preguntas?.length} onClick={() => exigirSeleccion() && setSubpantalla({ tipo: 'modificar', id: seleccionada.id })}>Modificar</button>
              <button className="btn btn-peligro" disabled={!preguntas?.length} onClick={eliminar}>Eliminar</button>
            </div>
          </div>
          {preguntas === null ? (
            <p className="vacio">Ingrese criterios y presione Buscar.</p>
          ) : preguntas.length === 0 ? (
            <p className="vacio">No se encontraron preguntas con esos criterios.</p>
          ) : (
            <table className="grilla seleccionable">
              <thead><tr><th>Competencia</th><th>Factor</th><th>Pregunta</th></tr></thead>
              <tbody>
                {preguntas.map((p) => (
                  <tr key={p.id} className={seleccionada?.id === p.id ? 'sel' : ''} onClick={() => setSeleccionada(p)} tabIndex={0}
                    onKeyDown={(e) => e.key === 'Enter' && setSeleccionada(p)}>
                    <td>{p.competencia}</td><td>{p.factor}</td>
                    <td><strong>{p.nombre}</strong><br /><span className="tenue">{p.texto}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
      {mensaje && <Modal {...mensaje} />}
    </Pantalla>
  )
}
