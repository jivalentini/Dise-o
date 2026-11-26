import { useEffect, useState } from 'react'
import { api } from '../services/api.js'
import { mayus } from '../services/formato.js'
import { Atencion, Aviso } from '../components/Modal.jsx'
import { IconoBasura, IconoBuscar, IconoLapiz } from '../components/Iconos.jsx'
import Pantalla from '../components/Pantalla.jsx'
import PreguntaForm from './PreguntaForm.jsx'

// CU020 - Gestionar Preguntas (extiende a CU021, CU022 y CU023). Wireframes págs. 10 a 14 y 23 a 25.
export default function GestionarPreguntas({ volver }) {
  const [competencias, setCompetencias] = useState([])
  const [factores, setFactores] = useState([])
  const [criterios, setCriterios] = useState({ competencia_id: '', factor_id: '', nombre: '' })
  const [ultimaBusqueda, setUltimaBusqueda] = useState(null)
  const [preguntas, setPreguntas] = useState(null)
  const [subpantalla, setSubpantalla] = useState(null) // {tipo: 'alta'|'modificar', id}
  const [aviso, setAviso] = useState(null)
  const [atencion, setAtencion] = useState(null)

  useEffect(() => { api.get('/api/competencias').then(setCompetencias) }, [])
  useEffect(() => {
    if (!criterios.competencia_id) { setFactores([]); return }
    api.get(`/api/competencias/${criterios.competencia_id}/factores`).then(setFactores)
  }, [criterios.competencia_id])

  const ejecutarBusqueda = async (c) => {
    try {
      setPreguntas(await api.get('/api/preguntas', c))
      setUltimaBusqueda(c)
      setAviso(null)
    } catch (e) { setAviso({ intro: e.message }) }
  }

  const buscar = (e) => {
    e.preventDefault()
    if (!criterios.competencia_id && !criterios.factor_id && !criterios.nombre.trim()) {
      setAviso({ intro: 'Debe ingresar al menos un criterio de búsqueda.' }) // paso 3
      return
    }
    ejecutarBusqueda(criterios)
  }

  // Al volver de CU021 / CU022 / CU023 el sistema actualiza la grilla
  const actualizarGrilla = () => { if (ultimaBusqueda) ejecutarBusqueda(ultimaBusqueda) }
  const terminarSubpantalla = () => { setSubpantalla(null); actualizarGrilla() }

  // CU023 - Dar de baja pregunta
  const eliminar = (p) => setAtencion({
    principal: `Los datos de la pregunta ${p.nombre} serán eliminados del sistema`,
    secundario: '¿Está seguro de eliminar su pregunta?',
    botones: [
      { texto: 'Eliminar', accion: () => confirmarBaja(p) },
      { texto: 'Cancelar', primario: true, accion: () => setAtencion(null) },
    ],
  })

  const confirmarBaja = async (p) => {
    try {
      await api.del(`/api/preguntas/${p.id}`)
      const fin = () => { setAtencion(null); actualizarGrilla() }
      setAtencion({
        principal: `Los datos de la pregunta ${p.nombre} han sido eliminados del sistema`,
        italica: 'Presione cualquier tecla para continuar',
        cualquierTecla: fin,
      })
    } catch (e) { setAtencion(null); setAviso({ intro: e.message }) }
  }

  if (subpantalla) {
    return <PreguntaForm preguntaId={subpantalla.tipo === 'modificar' ? subpantalla.id : null} onTerminar={terminarSubpantalla} />
  }

  return (
    <Pantalla
      titulo="Preguntas"
      onCerrar={volver}
      pie={<>
        <button className="btn btn-gris" onClick={volver}>Salir</button>
        <button className="btn btn-primario" onClick={() => setSubpantalla({ tipo: 'alta' })}>Nuevo</button>
      </>}
    >
      <div className="dos-columnas">
        <form className="criterios" onSubmit={buscar}>
          {preguntas === null && <h3>Ingrese los criterios para su búsqueda</h3>}
          <label className="campo"><span>Competencia</span>
            <select value={criterios.competencia_id} onChange={(e) => setCriterios({ ...criterios, competencia_id: e.target.value, factor_id: '' })}>
              <option value="">Seleccione</option>
              {competencias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
            </select>
          </label>
          <label className="campo"><span>Factor</span>
            <select value={criterios.factor_id} disabled={!criterios.competencia_id} onChange={(e) => setCriterios({ ...criterios, factor_id: e.target.value })}>
              <option value="">Seleccione</option>
              {factores.map((f) => <option key={f.id} value={f.id}>{f.nombre}</option>)}
            </select>
          </label>
          <label className="campo"><span>Nombre de pregunta</span>
            <textarea maxLength={300} placeholder="Ej: Consulta/s sobre el día." value={criterios.nombre}
              onChange={(e) => setCriterios({ ...criterios, nombre: mayus(e.target.value) })}
              onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); buscar(e) } }} />
          </label>
          <div><button className="btn btn-contorno"><IconoBuscar /> Buscar</button></div>
        </form>

        {preguntas !== null && (
          <section className="resultados">
            <h3>Coincidencias:</h3>
            {preguntas.length === 0 ? <p className="vacio">No se encontraron preguntas con esos criterios.</p> : (
              <div className="lista">
                {preguntas.map((p) => (
                  <div className="lista-fila" key={p.id}>
                    <div className="texto">
                      <strong>{p.nombre}</strong>
                      <div className="chico" title={p.texto}>{p.competencia} · {p.factor} · {p.texto}</div>
                    </div>
                    <button className="btn btn-contorno btn-pildora" onClick={() => eliminar(p)}><IconoBasura /> Eliminar</button>
                    <button className="btn btn-primario btn-pildora" onClick={() => setSubpantalla({ tipo: 'modificar', id: p.id })}><IconoLapiz /> Modificar</button>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}
      </div>
      {aviso && <Aviso tipo="error" {...aviso} onCerrar={() => setAviso(null)} />}
      {atencion && <Atencion {...atencion} />}
    </Pantalla>
  )
}
