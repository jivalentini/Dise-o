// Marco común de cada pantalla: título, subtítulo con el CU y contenido.
export default function Pantalla({ titulo, cu, children, acciones }) {
  return (
    <section className="pantalla">
      <header className="pantalla-encabezado">
        <div>
          <h2>{titulo}</h2>
          {cu && <span className="cu">{cu}</span>}
        </div>
        {acciones && <div className="acciones">{acciones}</div>}
      </header>
      {children}
    </section>
  )
}
