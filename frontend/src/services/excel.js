// Genera el archivo .xls de CU025 (formato XML Spreadsheet 2003, lo abre Excel / LibreOffice).
// Nombre: aaaa-mm-dd-hh-mm-NombreFunción.xls

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

export function nombreArchivoClaves(nombreFuncion, fecha = new Date()) {
  const p = (n) => String(n).padStart(2, '0')
  const marca = `${fecha.getFullYear()}-${p(fecha.getMonth() + 1)}-${p(fecha.getDate())}-${p(fecha.getHours())}-${p(fecha.getMinutes())}`
  return `${marca}-${nombreFuncion.replace(/[\\/:*?"<>|]/g, '')}.xls`
}

export function contenidoXls(filas) {
  const encabezado = ['Apellido', 'Nombre', 'Tipo documento', 'Nro documento', 'Clave de ingreso']
  const celda = (v) => `<Cell><Data ss:Type="String">${esc(v)}</Data></Cell>`
  const fila = (vals) => `<Row>${vals.map(celda).join('')}</Row>`
  return `<?xml version="1.0" encoding="UTF-8"?>
<?mso-application progid="Excel.Sheet"?>
<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">
<Worksheet ss:Name="Candidatos"><Table>
${fila(encabezado)}
${filas.map((c) => fila([c.apellido, c.nombre, c.tipo_documento, c.nro_documento, c.clave])).join('\n')}
</Table></Worksheet></Workbook>`
}

// Paso 15-17: el usuario elige la carpeta y guarda. Devuelve false si cancela (16.A).
export async function guardarXls(filas, nombreFuncion) {
  const nombre = nombreArchivoClaves(nombreFuncion)
  const blob = new Blob([contenidoXls(filas)], { type: 'application/vnd.ms-excel' })
  if (window.showSaveFilePicker) {
    try {
      const handle = await window.showSaveFilePicker({
        suggestedName: nombre,
        types: [{ description: 'Libro de Excel 97-2003', accept: { 'application/vnd.ms-excel': ['.xls'] } }],
      })
      const w = await handle.createWritable()
      await w.write(blob)
      await w.close()
      return true
    } catch (e) {
      if (e.name === 'AbortError') return false
      throw e
    }
  }
  // Navegadores sin selector de carpeta: se descarga en la carpeta de descargas.
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = nombre
  a.click()
  URL.revokeObjectURL(a.href)
  return true
}
