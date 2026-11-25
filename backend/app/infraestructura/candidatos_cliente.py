"""Cliente REST del Sistema de Gestión de Candidatos y CV — CU006 y CU007.

ESQUELETO: la importación/exportación no forma parte de las etapas 7 y 8.
Los candidatos de prueba se cargan con app/seed.py.
"""
from app.config import get_settings


class CandidatosCliente:
    def __init__(self):
        self.base_url = get_settings().candidatos_url

    def importar_candidatos(self, archivo_csv: bytes) -> list[dict]:
        raise NotImplementedError("CU006 - Importar candidatos: fuera del alcance de esta entrega.")

    def exportar_resultados(self, resultados: list[dict]) -> None:
        raise NotImplementedError("CU007 - Exportar resultados: fuera del alcance de esta entrega.")
