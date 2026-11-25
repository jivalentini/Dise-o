import { useState } from 'react'
import { api } from '../services/api.js'
import { fechaHora, mayus, puntaje } from '../services/formato.js'
import Modal from '../components/Modal.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU028 - Emitir orden de mérito
export default function OrdenMerito({ volver }) {
  const [criterios, setCriterios] = useState({ codigo: '', nombre: '', empresa: '' })
  const [puestos, setPuestos] = useState(null)
  const [seleccion, setSeleccion] = useState(null) // { puesto, evaluaciones, marcadas:Set, todas }
  const [reporte, setReporte] = useState(null)
  const [mensaje, setMensaje] = useState(null)

  const error = (texto) => setMensaje({ tipo: 'error', titulo: 'ERROR', mensaje: texto, botones: [{ texto: 'Aceptar', primario: true, accion: () => setMensaje(null) }] })

  const buscar = async (e) => {
    e.preventDefault()
    if (!Object.values(criterios).some((v) => v.trim())) return error('Debe ingresar al menos un criterio de búsqueda.')
    try { setPuestos(await api.get('/api/orden-merito/puestos', criterios)) } catch (err) { error(err.message) }
  }

  const emitir = async (puesto) => {
    try {
      const evaluaciones = await api.get(`/api/orden-merito/puestos/${puesto.id}/evaluaciones`)
      setSeleccion({ puesto, evaluaciones, marcadas: new Set(), todas: false })
    } catch (err) { error(err.message) } // 6.A: vuelve a la grilla de puestos
  }

  const alternar = (id) => {
    const m = new Set(seleccion.marcadas)
    m.has(id) ? m.delete(id) : m.add(id)
    setSeleccion({ ...seleccion, marcadas: m, todas: false })
  }

  const confirmar = async () => {
    if (!seleccion.todas && seleccion.marcadas.size === 0) return error('Seleccione al menos una evaluación o la opción TODAS.')
    try {
      const om = await api.post('/api/orden-merito', { puesto_id: seleccion.puesto.id, evaluacion_ids: [...seleccion.marcadas], todas: seleccion.todas })
      setSeleccion(null)
      setReporte(om)
    } catch (err) { error(err.message) }
  }

  if (reporte) return <Reporte om={reporte} onVolver={() => setReporte(null)} onTerminar={volver} />

  return (
    <Pantalla titulo="Orden de Mérito" cu="CU028 · Emitir orden de mérito">
      <div className="dos-columnas">
        <form className="formulario panel" onSubmit={buscar}>
          <h4>Criterios para emitir orden de mérito</h4>
          <p className="tenue">Ingrese al menos un campo</p>
          <label>Código<input value={criterios.codigo} onChange={(e) => setCriterios({ ...criterios, codigo: mayus(e.target.value) })} /></label>
          <label>Nombre del puesto<input value={criterios.nombre} onChange={(e) => setCriterios({ ...criterios, nombre: mayus(e.target.value) })} /></label>
          <label>Empresa<input value={criterios.empresa} onChange={(e) => setCriterios({ ...criterios, empresa: mayus(e.target.value) })} /></label>
          <div className="acciones">
            <button type="button" className="btn btn-secundario" onClick={volver}>Cancelar</button>
            <button className="btn">Buscar</button>
          </div>
        </form>

        <div className="panel">
          <h4>Puestos encontrados {puestos && <span className="badge">{puestos.length}</span>}</h4>
          {puestos === null ? <p className="vacio">Ingrese criterios y presione Buscar.</p> : puestos.length === 0 ? <p className="vacio">No se encontraron puestos.</p> : (
            <table className="grilla">
              <thead><tr><th>Código</th><th>Nombre del puesto</th><th>Empresa</th><th>Candidatos</th><th>Evaluaciones completas</th><th></th></tr></thead>
              <tbody>
                {puestos.map((p) => (
                  <tr key={p.id}>
                    <td>{p.codigo}</td><td>{p.nombre_puesto}</td><td>{p.empresa}</td>
                    <td className="num">{p.cantidad_candidatos}</td><td className="num">{p.cantidad_evaluaciones_completas}</td>
                    <td><button className="btn btn-chico" onClick={() => emitir(p)}>Emitir orden</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {seleccion && (
        <div className="modal-fondo" role="dialog" aria-modal="true">
          <div className="modal">
            <h3>Seleccione para qué evaluaciones se emitirá el orden de mérito</h3>
            <p className="tenue">{seleccion.puesto.nombre_puesto} · {seleccion.puesto.empresa}</p>
            <div className="lista-check">
              {seleccion.evaluaciones.map((e, i) => (
                <label key={e.id} className="check">
                  <input type="checkbox" checked={seleccion.todas || seleccion.marcadas.has(e.id)} disabled={seleccion.todas} onChange={() => alternar(e.id)} />
                  Evaluación {i + 1} — {fechaHora(e.fecha_creacion)} ({e.cantidad_cuestionarios} candidatos)
                </label>
              ))}
              <label className="check fuerte">
                <input type="checkbox" checked={seleccion.todas} onChange={(ev) => setSeleccion({ ...seleccion, todas: ev.target.checked, marcadas: new Set() })} /> TODAS
              </label>
            </div>
            <div className="acciones">
              <button className="btn btn-secundario" onClick={() => setSeleccion(null)}>Cancelar</button>
              <button className="btn" onClick={confirmar}>Aceptar</button>
            </div>
          </div>
        </div>
      )}
      {mensaje && <Modal {...mensaje} />}
    </Pantalla>
  )
}

function Reporte({ om, onVolver, onTerminar }) {
  return (
    <Pantalla
      titulo="Orden de Mérito"
      cu={`${om.puesto.codigo} · ${om.puesto.nombre} · ${om.puesto.empresa}`}
      acciones={<>
        <button className="btn btn-secundario no-imprimir" onClick={onVolver}>Volver</button>
        <button className="btn no-imprimir" onClick={() => window.print()}>Imprimir</button>
      </>}
    >
      <div className="panel reporte">
        <p className="tenue">Emitido el {fechaHora(om.fecha_emision)} · Evaluaciones: {om.evaluaciones.join(', ')}</p>
        <p className="tenue">Mínimos requeridos: {om.puesto.caracteristicas.map((c) => `${c.competencia} ${c.ponderacion_minima}`).join(' · ')}</p>

        <h4>Orden de mérito <span className="badge">{om.orden_merito.length}</span></h4>
        <TablaReporte filas={om.orden_merito} ranking />

        <h4>Completos que no alcanzan las ponderaciones mínimas <span className="badge">{om.no_superan_minimos.length}</span></h4>
        <TablaReporte filas={om.no_superan_minimos} />

        {om.otros_estados.map((g) => (
          <div key={g.estado}>
            <h4>Cuestionarios en estado “{g.estado}” <span className="badge">{g.candidatos.length}</span></h4>
            <TablaReporte filas={g.candidatos} />
          </div>
        ))}
      </div>
      <div className="acciones pie no-imprimir">
        <button className="btn btn-secundario" onClick={onTerminar}>Terminar</button>
      </div>
    </Pantalla>
  )
}

function TablaReporte({ filas, ranking }) {
  if (!filas.length) return <p className="vacio">Sin candidatos.</p>
  return (
    <table className="grilla">
      <thead>
        <tr>{ranking && <th>#</th>}<th>Tipo de doc.</th><th>Número de doc.</th><th>Apellido</th><th>Nombre</th><th>Puntaje obtenido</th><th>Datos adicionales</th></tr>
      </thead>
      <tbody>
        {filas.map((c, i) => (
          <tr key={c.tipo_documento + c.nro_documento}>
            {ranking && <td className="num">{i + 1}</td>}
            <td>{c.tipo_documento}</td><td>{c.nro_documento}</td><td>{c.apellido}</td><td>{c.nombre}</td>
            <td className="num" title={Object.entries(c.puntajes_competencia || {}).map(([k, v]) => `${k}: ${v}`).join('\n')}>{puntaje(c.puntaje_total)}</td>
            <td className="adicionales">
              {c.estado_cuestionario === 'Completo'
                ? <>Inicio: {fechaHora(c.fecha_inicio)} · Fin: {fechaHora(c.fecha_fin)} · Accesos: {c.cantidad_accesos}</>
                : <>Inicio: {fechaHora(c.fecha_inicio)} · Último ingreso: {fechaHora(c.ultimo_ingreso)} · Accesos: {c.cantidad_accesos}</>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
