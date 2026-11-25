import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import { guardarXls } from '../services/excel.js'
import Modal from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

const PASOS = ['Candidatos', 'Puesto', 'Confirmación']

// CU025 - Evaluar a candidatos (wizard de 3 pantallas)
export default function EvaluarCandidatos({ volver }) {
  const [paso, setPaso] = useState(0)
  const [mensaje, setMensaje] = useState(null)

  // Paso 1: búsqueda y selección
  const [filtros, setFiltros] = useState({ apellido: '', nombre: '', nro_candidato: '' })
  const [encontrados, setEncontrados] = useState(null)
  const [marcadosBusqueda, setMarcadosBusqueda] = useState(new Set())
  const [aEvaluar, setAEvaluar] = useState([])
  const [marcadosEvaluar, setMarcadosEvaluar] = useState(new Set())

  // Paso 2: puesto
  const [puestos, setPuestos] = useState([])
  const [puestoId, setPuestoId] = useState('')

  // Paso 3: resultado
  const [creada, setCreada] = useState(null)

  const cerrar = () => setMensaje(null)
  const aviso = (texto, detalles, tipo = 'error') =>
    setMensaje({ tipo, titulo: tipo === 'error' ? 'ERROR' : 'ATENCIÓN', mensaje: texto, detalles, botones: [{ texto: 'Aceptar', primario: true, accion: cerrar }] })

  useEffect(() => { api.get('/api/puestos').then(setPuestos) }, [])
  const puesto = puestos.find((p) => String(p.id) === puestoId)

  // ---------------------------------------------------------------- paso 1
  const buscar = async (e) => {
    e?.preventDefault()
    try {
      setEncontrados(await api.get('/api/candidatos', filtros))
      setMarcadosBusqueda(new Set())
    } catch (err) { aviso(err.message) }
  }

  const alternar = (set, setter, id) => {
    const n = new Set(set)
    n.has(id) ? n.delete(id) : n.add(id)
    setter(n)
  }

  const agregar = () => {
    if (marcadosBusqueda.size === 0) return aviso('Debe seleccionar uno o más candidatos.') // 4.A
    const ya = new Set(aEvaluar.map((c) => c.id))
    setAEvaluar([...aEvaluar, ...encontrados.filter((c) => marcadosBusqueda.has(c.id) && !ya.has(c.id))])
    setMarcadosBusqueda(new Set())
  }

  const quitar = () => { // 5.A
    if (marcadosEvaluar.size === 0) return aviso('Debe seleccionar uno o más candidatos a quitar.')
    setAEvaluar(aEvaluar.filter((c) => !marcadosEvaluar.has(c.id)))
    setMarcadosEvaluar(new Set())
  }

  const siguienteCandidatos = async () => {
    if (aEvaluar.length === 0) return aviso('Debe seleccionar uno o más candidatos.')
    try {
      const ocupados = await api.post('/api/evaluaciones/verificar-candidatos', { candidato_ids: aEvaluar.map((c) => c.id) })
      if (ocupados.length) { // 6.A
        return aviso('Los siguientes candidatos poseen cuestionarios activos o en proceso y no pueden ser evaluados nuevamente:',
          ocupados.map((c) => `${c.apellido}, ${c.nombre} (Nº ${c.nro_candidato})`), 'atencion')
      }
      setPaso(1)
    } catch (err) { aviso(err.message) }
  }

  // ---------------------------------------------------------------- paso 2
  const seleccionarPuesto = async (id) => {
    setPuestoId(id)
    if (!id) return
    try {
      const noEvaluables = await api.get(`/api/puestos/${id}/competencias-no-evaluables`)
      if (noEvaluables.length) { // 9.A
        setMensaje({
          tipo: 'atencion', titulo: 'Competencias no evaluables',
          mensaje: 'Las siguientes competencias del puesto no poseen al menos un factor con 2 preguntas y no pueden ser evaluadas:',
          detalles: noEvaluables.map((c) => c.nombre),
          botones: [{ texto: 'Aceptar', primario: true, accion: () => { cerrar(); volver() } }],
        })
      }
    } catch (err) { aviso(err.message) }
  }

  const siguientePuesto = () => {
    if (!puestoId) return aviso('Debe seleccionar una función o puesto.') // 10.A
    setPaso(2)
  }

  // ---------------------------------------------------------------- paso 3
  const preguntarExportar = (datos) => setMensaje({ // 13 / 14
    tipo: 'exito', titulo: 'Evaluación guardada',
    mensaje: '¿Desea exportar la lista de candidatos con sus claves a un archivo Excel?',
    botones: [
      { texto: 'SI', primario: true, accion: () => exportar(datos) },
      { texto: 'NO', accion: () => { cerrar(); volver() } }, // 14.A
    ],
  })

  const exportar = async (datos) => {
    cerrar()
    try {
      const guardado = await guardarXls(datos.claves, datos.nombre_puesto)
      if (!guardado) return preguntarExportar(datos) // 16.A: vuelve al paso 14
      setMensaje({ tipo: 'exito', titulo: 'Archivo guardado', mensaje: 'El archivo Excel se guardó correctamente.', botones: [{ texto: 'Aceptar', primario: true, accion: () => { cerrar(); volver() } }] })
    } catch (err) { aviso(`No se pudo guardar el archivo: ${err.message}`) }
  }

  const finalizar = async () => {
    try {
      const datos = await api.post('/api/evaluaciones', { puesto_id: Number(puestoId), candidato_ids: aEvaluar.map((c) => c.id) })
      setCreada(datos)
      preguntarExportar(datos)
    } catch (err) { aviso(err.message, err.detalles) }
  }

  const cancelar = () => volver() // 12.A

  const filasConfirmacion = creada
    ? creada.claves
    : aEvaluar.map((c) => ({ ...c, clave: null }))

  return (
    <Pantalla titulo={paso === 0 ? 'Búsqueda de Candidatos' : 'Evaluación de Candidatos'} cu="CU025 · Evaluar a candidatos">
      <ol className="pasos">
        {PASOS.map((p, i) => <li key={p} className={i === paso ? 'activo' : i < paso ? 'hecho' : ''}>{i + 1}. {p}</li>)}
      </ol>

      {paso === 0 && (
        <>
          <form className="panel filtros" onSubmit={buscar}>
            <label>Apellido<input value={filtros.apellido} onChange={(e) => setFiltros({ ...filtros, apellido: mayus(e.target.value) })} /></label>
            <label>Nombre<input value={filtros.nombre} onChange={(e) => setFiltros({ ...filtros, nombre: mayus(e.target.value) })} /></label>
            <label>Número de candidato<input inputMode="numeric" value={filtros.nro_candidato} onChange={(e) => setFiltros({ ...filtros, nro_candidato: e.target.value.replace(/\D/g, '') })} /></label>
            <button className="btn">Buscar</button>
          </form>

          <div className="dos-columnas iguales">
            <div className="panel">
              <div className="panel-titulo"><h4>Candidatos</h4><button className="btn" onClick={agregar} disabled={!encontrados?.length}>Agregar →</button></div>
              {encontrados === null ? <p className="vacio">Complete los filtros y presione Buscar.</p> : (
                <TablaCandidatos filas={encontrados} marcados={marcadosBusqueda} alternar={(id) => alternar(marcadosBusqueda, setMarcadosBusqueda, id)} />
              )}
            </div>
            <div className="panel">
              <div className="panel-titulo"><h4>Candidatos a evaluar <span className="badge">{aEvaluar.length}</span></h4><button className="btn btn-secundario" onClick={quitar} disabled={!aEvaluar.length}>Quitar</button></div>
              {aEvaluar.length === 0 ? <p className="vacio">Todavía no agregó candidatos.</p> : (
                <TablaCandidatos filas={aEvaluar} marcados={marcadosEvaluar} alternar={(id) => alternar(marcadosEvaluar, setMarcadosEvaluar, id)} />
              )}
            </div>
          </div>
          <div className="acciones pie">
            <button className="btn btn-secundario" onClick={cancelar}>Cancelar</button>
            <button className="btn" onClick={siguienteCandidatos}>Siguiente</button>
          </div>
        </>
      )}

      {paso === 1 && (
        <>
          <div className="panel formulario">
            <label>Función o puesto
              <select value={puestoId} onChange={(e) => seleccionarPuesto(e.target.value)}>
                <option value="">Seleccione</option>
                {puestos.map((p) => <option key={p.id} value={p.id}>{p.nombre} — {p.empresa}</option>)}
              </select>
            </label>
            {puesto && (
              <>
                <p><strong>{puesto.nombre}</strong> · {puesto.empresa} <span className="tenue">({puesto.codigo})</span></p>
                <table className="grilla compacta">
                  <thead><tr><th>Competencia requerida</th><th>Ponderación mínima</th></tr></thead>
                  <tbody>{puesto.caracteristicas.map((c) => <tr key={c.competencia_id}><td>{c.competencia}</td><td>{c.ponderacion_minima}</td></tr>)}</tbody>
                </table>
              </>
            )}
          </div>
          <div className="acciones pie">
            <button className="btn btn-secundario" onClick={() => setPaso(0)}>Anterior</button>
            <button className="btn btn-secundario" onClick={cancelar}>Cancelar</button>
            <button className="btn" onClick={siguientePuesto}>Siguiente</button>
          </div>
        </>
      )}

      {paso === 2 && (
        <>
          <div className="panel">
            <h4>Candidatos a evaluar en {puesto?.nombre} — {puesto?.empresa}</h4>
            <table className="grilla">
              <thead><tr><th>Apellido</th><th>Nombre</th><th>Tipo documento</th><th>Nro documento</th><th>Clave de ingreso</th></tr></thead>
              <tbody>
                {filasConfirmacion.map((c) => (
                  <tr key={`${c.tipo_documento}${c.nro_documento}`}>
                    <td>{c.apellido}</td><td>{c.nombre}</td><td>{c.tipo_documento}</td><td>{c.nro_documento}</td>
                    <td>{c.clave ? <code className="clave">{c.clave}</code> : <span className="tenue">Se genera al finalizar</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="acciones pie">
            {creada ? (
              <>
                <button className="btn btn-secundario" onClick={() => preguntarExportar(creada)}>Exportar a Excel</button>
                <button className="btn" onClick={volver}>Volver al menú</button>
              </>
            ) : (
              <>
                <button className="btn btn-secundario" onClick={() => setPaso(1)}>Anterior</button>
                <button className="btn btn-secundario" onClick={cancelar}>Cancelar</button>
                <button className="btn" onClick={finalizar}>Finalizar</button>
              </>
            )}
          </div>
        </>
      )}
      {mensaje && <Modal {...mensaje} />}
    </Pantalla>
  )
}

function TablaCandidatos({ filas, marcados, alternar }) {
  if (filas.length === 0) return <p className="vacio">No se encontraron candidatos.</p>
  return (
    <table className="grilla seleccionable">
      <thead><tr><th></th><th>Nº</th><th>Apellido</th><th>Nombre</th><th>Documento</th></tr></thead>
      <tbody>
        {filas.map((c) => (
          <tr key={c.id} className={marcados.has(c.id) ? 'sel' : ''} onClick={() => alternar(c.id)}>
            <td><input type="checkbox" checked={marcados.has(c.id)} onChange={() => alternar(c.id)} onClick={(e) => e.stopPropagation()} /></td>
            <td>{c.nro_candidato}</td><td>{c.apellido}</td><td>{c.nombre}</td><td>{c.tipo_documento} {c.nro_documento}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
