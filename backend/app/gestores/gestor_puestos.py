"""Búsqueda de puestos para CU025 (paso 8) y CU028 (pasos 3-4)."""
from sqlalchemy.orm import Session

from app.dao.cuestionario_dao import CuestionarioDAO
from app.dao.evaluacion_dao import EvaluacionDAO
from app.dao.puesto_dao import PuestoDAO
from app.dto.dtos import CaracteristicaPuestoDTO, PuestoCriteriosDTO, PuestoDTO, PuestoResumenDTO
from app.entidades.modelos import Puesto
from app.gestores.errores import ErrorNegocio


def a_puesto_dto(p: Puesto) -> PuestoDTO:
    return PuestoDTO(
        id=p.id,
        codigo=p.codigo,
        nombre=p.nombre,
        empresa=p.empresa,
        descripcion=p.descripcion,
        caracteristicas=[
            CaracteristicaPuestoDTO(
                competencia_id=c.competencia_id, competencia=c.competencia.nombre, ponderacion_minima=c.ponderacion_minima
            )
            for c in p.caracteristicas
        ],
    )


class GestorPuestos:
    def __init__(self, db: Session):
        self.puesto_dao = PuestoDAO(db)
        self.evaluacion_dao = EvaluacionDAO(db)
        self.cuestionario_dao = CuestionarioDAO(db)

    def buscar_puesto(self, criterios: PuestoCriteriosDTO) -> list[PuestoDTO]:
        """CU025: lista de puestos con sus competencias y ponderaciones (CaracteristicaPuestoDTO)."""
        return [a_puesto_dto(p) for p in self.puesto_dao.buscar(criterios)]

    def buscar_puesto_con_resumen(self, criterios: PuestoCriteriosDTO) -> list[PuestoResumenDTO]:
        """CU028 paso 3-4: exige al menos un criterio y arma el resumen por puesto."""
        if criterios.vacio():
            raise ErrorNegocio("CriteriosVacios", "Debe ingresar al menos un criterio de búsqueda.")
        resultado = []
        for puesto in self.puesto_dao.buscar(criterios):
            resultado.append(
                PuestoResumenDTO(
                    id=puesto.id,
                    codigo=puesto.codigo,
                    nombre_puesto=puesto.nombre,
                    empresa=puesto.empresa,
                    cantidad_candidatos=self.evaluacion_dao.contar_candidatos(puesto),
                    cantidad_evaluaciones_completas=self.cuestionario_dao.contar_completos_por_puesto(puesto),
                )
            )
        return resultado
