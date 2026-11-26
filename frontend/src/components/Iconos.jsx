// Íconos simples en SVG (los mismos que aparecen en los wireframes).
const base = { className: 'icono', viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 2, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true }

export const IconoX = () => <svg {...base}><path d="M5 5l14 14M19 5L5 19" /></svg>
export const IconoBuscar = () => <svg {...base}><circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" /></svg>
export const IconoBasura = () => <svg {...base}><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13" /></svg>
export const IconoLapiz = () => <svg {...base}><path d="M4 20h4L19 9l-4-4L4 16v4z" /></svg>
export const IconoError = () => <svg {...base}><circle cx="12" cy="12" r="9" /><path d="M9 9l6 6M15 9l-6 6" /></svg>
export const IconoCheck = () => <svg {...base}><path d="M5 12l5 5L20 7" /></svg>
export const IconoInfo = () => <svg {...base}><circle cx="12" cy="12" r="9" /><path d="M12 11v5M12 8h.01" /></svg>
export const IconoIA = () => <svg {...base}><circle cx="12" cy="12" r="3" /><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1" /></svg>
