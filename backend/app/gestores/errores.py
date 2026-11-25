"""Excepción de negocio que los gestores lanzan y la interfaz traduce a HTTP."""


class ErrorNegocio(Exception):
    def __init__(self, codigo: str, mensaje: str, detalles: list | dict | None = None, status: int = 400):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.detalles = detalles
        self.status = status
