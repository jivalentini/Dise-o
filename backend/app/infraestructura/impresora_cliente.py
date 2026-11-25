"""Spool de impresión (IPP) — CU028 paso 9.

ESQUELETO: en la versión web la impresión se resuelve desde el navegador del
consultor (diálogo de impresión del sistema operativo, con hoja de estilos
específica). Se deja esta clase para una futura impresión del lado servidor.
"""


class ImpresoraCliente:
    def imprimir(self, contenido: bytes, nombre_trabajo: str) -> None:
        raise NotImplementedError("Impresión del lado servidor no implementada: se imprime desde el navegador.")
