from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.dto.dtos import ConfiguracionDTO
from app.entidades.modelos import ParametroConfiguracion

VALORES_POR_DEFECTO = {
    "tiempo_maximo_activo_min": ("4320", "Minutos que un cuestionario puede estar en estado Activo (3 días)."),
    "tiempo_maximo_cuestionario_min": ("120", "Minutos máximos desde el primer ingreso para completar el cuestionario."),
    "cantidad_maxima_accesos": ("5", "Cantidad máxima de accesos permitidos al candidato."),
    "cantidad_preguntas_por_bloque": ("4", "Cantidad de preguntas por paso del wizard."),
    "instrucciones": (
        "Lea atentamente cada pregunta y seleccione UNA sola opción. Las preguntas se presentan en bloques: "
        "una vez que avanza al bloque siguiente no podrá volver a ver ni modificar sus respuestas anteriores. "
        "Puede retirarse y continuar más tarde, siempre que no supere el tiempo máximo ni la cantidad máxima de accesos.",
        "Instrucciones que se muestran al candidato antes de comenzar.",
    ),
}


class RepositorioConfiguracionDAO(BaseDAO):
    def obtener_parametros(self) -> ConfiguracionDTO:
        valores = {p.clave: p.valor for p in self.db.scalars(select(ParametroConfiguracion))}
        datos = {clave: valores.get(clave, defecto) for clave, (defecto, _) in VALORES_POR_DEFECTO.items()}
        return ConfiguracionDTO(
            tiempo_maximo_activo_min=int(datos["tiempo_maximo_activo_min"]),
            tiempo_maximo_cuestionario_min=int(datos["tiempo_maximo_cuestionario_min"]),
            cantidad_maxima_accesos=int(datos["cantidad_maxima_accesos"]),
            cantidad_preguntas_por_bloque=int(datos["cantidad_preguntas_por_bloque"]),
            instrucciones=datos["instrucciones"],
        )

    def asegurar_valores_por_defecto(self) -> None:
        existentes = set(self.db.scalars(select(ParametroConfiguracion.clave)))
        for clave, (valor, descripcion) in VALORES_POR_DEFECTO.items():
            if clave not in existentes:
                self.db.add(ParametroConfiguracion(clave=clave, valor=valor, descripcion=descripcion))
        self.db.flush()

    def actualizar(self, clave: str, valor: str) -> None:
        parametro = self.db.get(ParametroConfiguracion, clave)
        if parametro is None:
            parametro = ParametroConfiguracion(clave=clave, valor=valor)
            self.db.add(parametro)
        else:
            parametro.valor = valor
        self.db.flush()
