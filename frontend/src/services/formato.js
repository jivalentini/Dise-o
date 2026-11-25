export const mayus = (v) => (v ?? '').toUpperCase()

export function fechaHora(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  const p = (n) => String(n).padStart(2, '0')
  return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}`
}

export function puntaje(n) {
  return n === null || n === undefined ? '—' : Number(n).toFixed(2)
}
