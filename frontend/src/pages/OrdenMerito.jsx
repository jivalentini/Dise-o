import { useState } from 'react'
import { api } from '../services/api.js'
import { fechaHora, mayus, puntaje } from '../services/formato.js'
import { Aviso } from '../components/Modal.jsx'
import { IconoBuscar } from '../components/Iconos.jsx'
import Pantalla from '../components/Pantalla.jsx'

// CU028 - Emitir orden de mérito. Wireframes págs. 41 a 45.
export default function OrdenMerito({ volver }) {
  const [criterios, setCriterios] = useState({ codigo: '', nombre: '', empresa: '' })
  const [puestos, setPuestos] = useState(null)
  const [seleccionado, setSeleccionado] = useState(null)
  const [seleccion, setSeleccion] = useState(null) // { puesto, evaluaciones, marcadas:Set, todas }
  const [reporte, setReporte] = useState(null)
  const [aviso, setAviso] = useState(null)

  const error = (texto) => setAviso({ intro: texto })

  const buscar = async (e) => {
    e.preventDefault()
    if (!Object.values(criterios).some((v) => v.trim())) return error('Debe ingresar al menos un criterio de búsqueda.')
    try { setPuestos(await api.get('/api/orden-merito/puestos', criterios)); setSeleccionado(null); setAviso(null) } catch (err) { error(err.message) }
  }

  const emitir = async (puesto) => {
    if (!puesto) return error('Seleccione un puesto de la grilla.')
    try {
      const evaluaciones = await api.get(`/api/orden-merito/puestos/${puesto.id}/evaluaciones`)
      setAviso(null)
      setSeleccion({ puesto, evaluaciones, marcadas: new Set(), todas: false })
    } catch (err) { error(err.message) } // 6.A: el CU continúa en la grilla de puestos
  }

  const alternar = (id) => {
    const m = new Set(seleccion.marcadas)
    m.has(id) ? m.delete(id) : m.add(id)
    setSeleccion({ ...seleccion, marcadas: m, todas: m.size === seleccion.evaluaciones.length })
  }
  const alternarTodas = (v) => setSeleccion({ ...seleccion, todas: v, marcadas: v ? new Set(seleccion.evaluaciones.map((e) => e.id)) : new Set() })

  const confirmar = async () => {
    if (!seleccion.todas && seleccion.marcadas.size === 0) return error('Seleccione al menos una opción.')
    try {
      const om = await api.post('/api/orden-merito', { puesto_id: seleccion.puesto.id, evaluacion_ids: [...seleccion.marcadas], todas: seleccion.todas })
      setSeleccion(null)
      setAviso(null)
      setReporte(om)
    } catch (err) { error(err.message) }
  }

  if (reporte) return <Reporte om={reporte} onVolver={() => setReporte(null)} />

  return (
    <Pantalla
      titulo="Orden de Mérito"
      onCerrar={volver}
      pie={<>
        <button className="btn btn-gris" onClick={volver}>Cancelar</button>
        <button className="btn btn-primario" onClick={() => emitir(seleccionado)}>Aceptar</button>
      </>}
    >
      <div className="dos-columnas">
        <form className="criterios" onSubmit={buscar}>
          <h3>Criterios para emitir orden de mérito</h3>
          <p className="ayuda">Ingrese al menos un campo</p>
          <label className="campo"><span>Código</span><input placeholder="Ingresar" value={criterios.codigo} onChange={(e) => setCriterios({ ...criterios, codigo: mayus(e.target.value) })} /></label>
          <label className="campo"><span>Nombre del puesto</span><input placeholder="Ingresar" value={criterios.nombre} onChange={(e) => setCriterios({ ...criterios, nombre: mayus(e.target.value) })} /></label>
          <label className="campo"><span>Empresa</span><input placeholder="Ingresar" value={criterios.empresa} onChange={(e) => setCriterios({ ...criterios, empresa: mayus(e.target.value) })} /></label>
          <div><button className="btn btn-contorno"><IconoBuscar /> Buscar</button></div>
        </form>

        {puestos !== null && (
          <section className="resultados">
            {puestos.length === 0 ? <p className="vacio">No se encontraron puestos con esos criterios.</p> : (
              <table className="grilla">
                <thead><tr><th>Nombre del puesto:</th><th>Código:</th><th>Empresa:</th><th>Candidatos:</th><th>Evaluaciones:</th><th></th></tr></thead>
                <tbody>
                  {puestos.map((p) => (
                    <tr key={p.id} className={`clic ${seleccionado?.id === p.id ? 'sel' : ''}`} onClick={() => setSeleccionado(p)}>
                      <td>{p.nombre_puesto}</td><td>{p.codigo}</td><td>{p.empresa}</td>
                      <td className="num">{p.cantidad_candidatos}</td><td className="num">{p.cantidad_evaluaciones_completas}</td>
                      <td className="acciones-celda"><button className="btn btn-primario btn-pildora" onClick={(e) => { e.stopPropagation(); setSeleccionado(p); emitir(p) }}>Emitir orden</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            {puestos.length > 0 && <p className="tenue" style={{ marginTop: '.5rem' }}>Evaluaciones: cantidad de cuestionarios completos del puesto.</p>}
          </section>
        )}
      </div>

      {seleccion && (
        <div className="velo" role="dialog" aria-modal="true">
          <div className="dialogo dialogo-seleccion">
            <button className="x" onClick={() => setSeleccion(null)} aria-label="Cerrar">×</button>
            <h3>Seleccione para qué evaluaciones se emitirá la orden de mérito</h3>
            <p className="tenue">Seleccione al menos una opción</p>
            <div className="checks">
              {seleccion.evaluaciones.map((e, i) => (
                <label key={e.id}>
                  <input type="checkbox" checked={seleccion.marcadas.has(e.id)} onChange={() => alternar(e.id)} />
                  Evaluación {i + 1} <span className="tenue">({fechaHora(e.fecha_creacion)} · {e.cantidad_cuestionarios} candidatos)</span>
                </label>
              ))}
              <label><input type="checkbox" checked={seleccion.todas} onChange={(ev) => alternarTodas(ev.target.checked)} /> TODAS</label>
            </div>
            <div className="fila-botones">
              <button className="btn btn-gris" onClick={() => setSeleccion(null)}>Cancelar</button>
              <button className="btn btn-primario" onClick={confirmar}>Aceptar</button>
            </div>
          </div>
        </div>
      )}
      {aviso && <Aviso tipo="error" {...aviso} onCerrar={() => setAviso(null)} />}
    </Pantalla>
  )
}

function Reporte({ om, onVolver }) {
  return (
    <Pantalla
      titulo="Orden de Mérito"
      onCerrar={onVolver}
      pie={<>
        <button className="btn btn-gris" onClick={onVolver}>Volver</button>
        <button className="btn btn-primario" onClick={() => window.print()}>Imprimir</button>
      </>}
    >
      <p className="reporte-meta">
        <strong>{om.puesto.codigo} · {om.puesto.nombre} · {om.puesto.empresa}</strong><br />
        Emitido el {fechaHora(om.fecha_emision)} · Mínimos: {om.puesto.caracteristicas.map((c) => `${c.competencia} ${c.ponderacion_minima}`).join(' · ')}
      </p>
      <h4 className="reporte-grupo">Orden de mérito (alcanzan las ponderaciones mínimas)</h4>
      <TablaReporte filas={om.orden_merito} />
      <h4 className="reporte-grupo">No alcanzan las ponderaciones mínimas</h4>
      <TablaReporte filas={om.no_superan_minimos} />
      {om.otros_estados.map((g) => (
        <div key={g.estado}>
          <h4 className="reporte-grupo">Cuestionarios en estado “{g.estado}”</h4>
          <TablaReporte filas={g.candidatos} />
        </div>
      ))}
    </Pantalla>
  )
}

function TablaReporte({ filas }) {
  if (!filas.length) return <p className="tenue">Sin candidatos.</p>
  return (
    <table className="grilla">
      <thead><tr><th>Tipo de doc.:</th><th>Número de doc.:</th><th>Apellido:</th><th>Nombre:</th><th>Puntaje obtenido:</th><th>Datos adicionales:</th></tr></thead>
      <tbody>
        {filas.map((c) => (
          <tr key={c.tipo_documento + c.nro_documento}>
            <td>{c.tipo_documento}</td><td>{c.nro_documento}</td><td>{c.apellido}</td><td>{c.nombre}</td>
            <td className="num" title={Object.entries(c.puntajes_competencia || {}).map(([k, v]) => `${k}: ${v}`).join('\n')}>{puntaje(c.puntaje_total)}</td>
            <td className="chico">
              {c.estado_cuestionario === 'Completo'
                ? <>Inicio: {fechaHora(c.fecha_inicio)}<br />Fin: {fechaHora(c.fecha_fin)}<br />Accesos: {c.cantidad_accesos}</>
                : <>Inicio: {fechaHora(c.fecha_inicio)}<br />Último ingreso: {fechaHora(c.ultimo_ingreso)}<br />Accesos: {c.cantidad_accesos}</>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
