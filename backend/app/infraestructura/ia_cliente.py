"""Cliente REST del Servicio de IA (GenAI) — CU009 y CU033.

ESQUELETO: los CU que usan IA no forman parte de la implementación de las
etapas 7 y 8. Se deja la interfaz definida según el diagrama de despliegue.
"""
from app.config import get_settings


class IACliente:
    def __init__(self):
        self.base_url = get_settings().ia_url

    def generar_pregunta(self, competencia: str, factor: str) -> dict:
        raise NotImplementedError("CU033 - Generar pregunta con IA: fuera del alcance de esta entrega.")

    def generar_puesto(self, descripcion: str) -> dict:
        raise NotImplementedError("CU009 - Dar de alta puesto con IA: fuera del alcance de esta entrega.")
