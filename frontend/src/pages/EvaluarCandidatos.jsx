import { useEffect, useMemo, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import { guardarXls } from '../services/excel.js'
import Modal from '../components/Modal.jsx'
import { IconoBuscar } from '../components/Iconos.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU025 - Evaluar a candidatos. Wireframe pág. 27 (pantalla única con 3 secciones numeradas).
// Los flujos alternativos del CU (4.A, 6.A, 9.A, 10.A, 12.A, 14.A, 16.A) se resuelven con diálogos.
export default function EvaluarCandidatos({ volver }) {
  const [puestos, setPuestos] = useState([])
  const [filtroPuesto, setFiltroPuesto] = useState({ nombre: '', empresa: '' })
  const [resultadosPuestos, setResultadosPuestos] = useState(null)
  const [puesto, setPuesto] = useState(null)

  const [filtroCand, setFiltroCand] = useState({ apellido: '', nombre: '', nro_candidato: '' })
  const [candidatos, setCandidatos] = useState([])
  const [marcados, setMarcados] = useState(new Map()) // id -> CandidatoDTO (se conservan entre búsquedas)

  const [dialogo, setDialogo] = useState(null)
  const [confirmacion, setConfirmacion] = useState(null) // { filas, creada }

  useEffect(() => {
    api.get('/api/puestos').then(setPuestos)
    api.get('/api/candidatos').then(setCandidatos)
  }, [])

  const empresas = useMemo(() => [...new Set(puestos.map((p) => p.empresa))].sort(), [puestos])
  const nombres = useMemo(() => puestos.filter((p) => !filtroPuesto.empresa || p.empresa === filtroPuesto.empresa).map((p) => p.nombre), [puestos, filtroPuesto.empresa])

  const cerrar = () => setDialogo(null)
  const error = (lineas) => setDialogo({ tipo: 'error', titulo: 'ERROR', detalles: lineas, botones: [{ texto: 'Aceptar', primario: true, accion: cerrar }] })

  // ---------------------------------------------------------------- 1 y 2: puesto / función
  const buscarPuestos = async () => {
    try {
      setResultadosPuestos(await api.get('/api/puestos', { nombre: filtroPuesto.nombre, empresa: filtroPuesto.empresa }))
      setPuesto(null)
    } catch (e) { error([e.message]) }
  }

  const seleccionarPuesto = async (p) => {
    setPuesto(p)
    try {
      const noEvaluables = await api.get(`/api/puestos/${p.id}/competencias-no-evaluables`)
      if (noEvaluables.length) { // 9.A: el CU finaliza y vuelve a la pantalla principal
        setDialogo({
          tipo: 'error', titulo: 'Competencias no evaluables',
          mensaje: 'Las siguientes competencias del puesto no poseen al menos un factor con 2 preguntas y no pueden ser evaluadas:',
          detalles: noEvaluables.map((c) => c.nombre),
          botones: [{ texto: 'Aceptar', primario: true, accion: () => { cerrar(); volver() } }],
        })
      }
    } catch (e) { error([e.message]) }
  }

  // ---------------------------------------------------------------- 3: candidatos
  const buscarCandidatos = async () => {
    try { setCandidatos(await api.get('/api/candidatos', filtroCand)) } catch (e) { error([e.message]) }
  }
  const alternar = (c) => {
    const m = new Map(marcados)
    m.has(c.id) ? m.delete(c.id) : m.set(c.id, c)
    setMarcados(m)
  }
  const seleccionarTodos = () => { const m = new Map(marcados); candidatos.forEach((c) => m.set(c.id, c)); setMarcados(m) }
  const limpiarSeleccion = () => setMarcados(new Map())

  // ---------------------------------------------------------------- Evaluar -> confirmación -> Finalizar
  const evaluar = async () => {
    const faltas = []
    if (!puesto) faltas.push('Debe seleccionar un puesto / función.') // 10.A
    if (marcados.size === 0) faltas.push('Debe seleccionar al menos un candidato para evaluar.') // 4.A
    if (faltas.length) return error(faltas)
    try {
      const ocupados = await api.post('/api/evaluaciones/verificar-candidatos', { candidato_ids: [...marcados.keys()] })
      if (ocupados.length) { // 6.A
        return setDialogo({
          tipo: 'error', titulo: 'ERROR',
          mensaje: 'Los siguientes candidatos poseen cuestionarios activos o en proceso y no pueden ser evaluados nuevamente:',
          detalles: ocupados.map((c) => `${c.apellido}, ${c.nombre}`),
          botones: [{ texto: 'Aceptar', primario: true, accion: cerrar }],
        })
      }
      setConfirmacion({ filas: [...marcados.values()].sort((a, b) => a.apellido.localeCompare(b.apellido)), creada: null })
    } catch (e) { error([e.message]) }
  }

  const finalizar = async () => {
    try {
      const creada = await api.post('/api/evaluaciones', { puesto_id: puesto.id, candidato_ids: [...marcados.keys()] })
      setConfirmacion({ filas: creada.claves, creada })
    } catch (e) { setConfirmacion(null); error([e.message, ...(e.detalles || [])]) }
  }

  const exportar = async () => {
    try {
      const guardado = await guardarXls(confirmacion.creada.claves, confirmacion.creada.nombre_puesto)
      if (!guardado) return // 16.A: vuelve a la pregunta de exportación (paso 14)
      setConfirmacion(null)
      setDialogo({ tipo: 'exito', titulo: '¡ÉXITO!', mensaje: 'El archivo Excel se guardó correctamente.', botones: [{ texto: 'Aceptar', primario: true, accion: () => { cerrar(); volver() } }] })
    } catch (e) { error([`No se pudo guardar el archivo: ${e.message}`]) }
  }

  return (
    <Pantalla
      titulo="Evaluar a candidatos"
      onCerrar={volver}
      pie={<>
        <button className="btn btn-gris" onClick={volver}>Cancelar</button>
        <button className="btn btn-primario" onClick={evaluar}>Evaluar</button>
      </>}
    >
      <section className="seccion">
        <h3>1. Buscar puesto / función</h3>
        <div className="fila-filtros">
          <label className="campo"><span>Nombre del Puesto *</span>
            <select value={filtroPuesto.nombre} onChange={(e) => setFiltroPuesto({ ...filtroPuesto, nombre: e.target.value })}>
              <option value="">Seleccione</option>
              {nombres.map((n) => <option key={n}>{n}</option>)}
            </select>
          </label>
          <label className="campo"><span>Empresa *</span>
            <select value={filtroPuesto.empresa} onChange={(e) => setFiltroPuesto({ nombre: '', empresa: e.target.value })}>
              <option value="">Seleccione</option>
              {empresas.map((n) => <option key={n}>{n}</option>)}
            </select>
          </label>
          <button className="btn btn-gris" onClick={buscarPuestos}>Buscar</button>
        </div>
      </section>

      <section className="seccion">
        <h3>2. Resultados de puestos</h3>
        {resultadosPuestos === null ? <p className="tenue">Seleccione nombre y/o empresa y presione Buscar.</p> : resultadosPuestos.length === 0 ? <p className="tenue">No se encontraron puestos.</p> : (
          <table className="tabla-simple">
            <thead><tr><th></th><th>Código</th><th>Puesto / Función</th><th>Empresa</th><th>Descripción</th></tr></thead>
            <tbody>
              {resultadosPuestos.map((p) => (
                <tr key={p.id} className={`clic ${puesto?.id === p.id ? 'sel' : ''}`} onClick={() => seleccionarPuesto(p)}>
                  <td className="centro"><input type="radio" name="puesto" checked={puesto?.id === p.id} onChange={() => seleccionarPuesto(p)} /></td>
                  <td className="centro">{p.codigo}</td><td>{p.nombre}</td><td>{p.empresa}</td><td>{p.descripcion}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {puesto && (
          <div className="competencias">
            <strong>{puesto.nombre} — {puesto.empresa}.</strong> Competencias requeridas y ponderación:{' '}
            {puesto.caracteristicas.map((c) => <span key={c.competencia_id}>{c.competencia}: {c.ponderacion_minima}</span>)}
          </div>
        )}
      </section>

      <section className="seccion">
        <h3>3. Seleccionar candidatos a evaluar</h3>
        <div className="fila-filtros" style={{ marginBottom: '.8rem' }}>
          <label className="campo"><span>Apellido</span><input placeholder="Ingresar" value={filtroCand.apellido} onChange={(e) => setFiltroCand({ ...filtroCand, apellido: mayus(e.target.value) })} /></label>
          <label className="campo"><span>Nombre</span><input placeholder="Ingresar" value={filtroCand.nombre} onChange={(e) => setFiltroCand({ ...filtroCand, nombre: mayus(e.target.value) })} /></label>
          <label className="campo"><span>Número de candidato</span><input placeholder="Ingresar" inputMode="numeric" value={filtroCand.nro_candidato} onChange={(e) => setFiltroCand({ ...filtroCand, nro_candidato: e.target.value.replace(/\D/g, '') })} /></label>
          <button className="btn btn-contorno" onClick={buscarCandidatos}><IconoBuscar /> Buscar</button>
        </div>
        <table className="tabla-simple">
          <thead><tr><th></th><th>Candidato</th><th>DNI</th><th>Email</th><th>Nº candidato</th></tr></thead>
          <tbody>
            {candidatos.map((c) => (
              <tr key={c.id} className={`clic ${marcados.has(c.id) ? 'sel' : ''}`} onClick={() => alternar(c)}>
                <td className="centro"><input type="checkbox" checked={marcados.has(c.id)} onChange={() => alternar(c)} onClick={(e) => e.stopPropagation()} /></td>
                <td>{c.apellido}, {c.nombre}</td><td className="centro">{c.nro_documento}</td><td>{c.email}</td><td className="centro">{c.nro_candidato}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="enlaces">
          <button onClick={seleccionarTodos}>Seleccionar todos</button> | <button onClick={limpiarSeleccion}>Limpiar selección</button>
          <span className="tenue"> · {marcados.size} candidato(s) seleccionado(s)</span>
        </div>
      </section>

      {confirmacion && (
        <div className="velo" role="dialog" aria-modal="true">
          <div className="dialogo dialogo-chico" style={{ width: 'min(680px, 94vw)' }}>
            <div className="cabecera" style={{ color: confirmacion.creada ? 'var(--verde)' : 'inherit' }}>
              {confirmacion.creada ? '¡ÉXITO!' : `Candidatos a evaluar en ${puesto.nombre} — ${puesto.empresa}`}
            </div>
            {confirmacion.creada && (
              <p className="mensaje">La evaluación de candidatos se ha iniciado correctamente. Se generaron los cuestionarios para los candidatos seleccionados.</p>
            )}
            <table className="tabla-simple" style={{ margin: '.8rem 0' }}>
              <thead><tr><th>Apellido</th><th>Nombre</th><th>Tipo documento</th><th>Nro documento</th><th>Clave de ingreso</th></tr></thead>
              <tbody>
                {confirmacion.filas.map((c) => (
                  <tr key={c.tipo_documento + c.nro_documento}>
                    <td>{c.apellido}</td><td>{c.nombre}</td><td className="centro">{c.tipo_documento}</td><td className="centro">{c.nro_documento}</td>
                    <td className="centro">{c.clave ? <span className="clave">{c.clave}</span> : <span className="tenue">Se genera al finalizar</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {confirmacion.creada ? (
              <>
                <p className="mensaje">¿Desea exportar la lista de candidatos con sus claves a un archivo Excel?</p>
                <div className="fila-botones">
                  <button className="btn btn-gris" onClick={() => { setConfirmacion(null); volver() }}>NO</button>
                  <button className="btn btn-primario" autoFocus onClick={exportar}>SI</button>
                </div>
              </>
            ) : (
              <div className="fila-botones">
                <button className="btn btn-gris" onClick={() => { setConfirmacion(null); volver() }}>Cancelar</button>
                <button className="btn btn-primario" autoFocus onClick={finalizar}>Finalizar</button>
              </div>
            )}
          </div>
        </div>
      )}
      {dialogo && <Modal {...dialogo} />}
    </Pantalla>
  )
}
