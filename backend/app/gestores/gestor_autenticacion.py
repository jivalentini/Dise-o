"""CU001 - Autenticar usuario (consultor contra LDAP / candidato con clave de cuestionario)."""
from sqlalchemy.orm import Session

from app.dao.candidato_dao import CandidatoDAO
from app.dao.cuestionario_dao import CuestionarioDAO
from app.dto.dtos import LoginCandidatoDTO, LoginConsultorDTO, SesionDTO
from app.gestores.errores import ErrorNegocio
from app.infraestructura.ldap_cliente import LDAPCliente
from app.seguridad import PERFIL_CANDIDATO, PERFIL_CONSULTOR, crear_token

MSJ_CONSULTOR_INVALIDO = "El usuario o la contraseña no son válidos"
MSJ_CANDIDATO_INVALIDO = "Los datos ingresados no son válidos o no existe un cuestionario para el Candidato"


class GestorAutenticacion:
    def __init__(self, db: Session, ldap: LDAPCliente | None = None):
        self.db = db
        self.ldap = ldap or LDAPCliente()
        self.candidato_dao = CandidatoDAO(db)
        self.cuestionario_dao = CuestionarioDAO(db)

    def autenticar_consultor(self, datos: LoginConsultorDTO) -> SesionDTO:
        usuario = datos.usuario.strip().upper()  # el identificador SIEMPRE en mayúsculas
        if not usuario or not datos.contrasena or not self.ldap.validar_credenciales(usuario, datos.contrasena):
            raise ErrorNegocio("CredencialesInvalidas", MSJ_CONSULTOR_INVALIDO, status=401)
        return SesionDTO(token=crear_token(usuario, PERFIL_CONSULTOR), perfil=PERFIL_CONSULTOR, nombre=usuario)

    def autenticar_candidato(self, datos: LoginCandidatoDTO) -> SesionDTO:
        candidato = self.candidato_dao.obtener_por_documento(datos.tipo_documento, datos.nro_documento)
        cuestionario = self.cuestionario_dao.obtener_activo_o_en_proceso(candidato) if candidato else None
        if cuestionario is None or cuestionario.clave_ingreso != datos.clave.strip():
            raise ErrorNegocio("CredencialesInvalidas", MSJ_CANDIDATO_INVALIDO, status=401)
        self.cuestionario_dao.registrar_acceso(cuestionario)
        self.db.commit()
        token = crear_token(str(candidato.id), PERFIL_CANDIDATO, cuestionario.id)
        return SesionDTO(token=token, perfil=PERFIL_CANDIDATO, nombre=f"{candidato.apellido}, {candidato.nombre}")
