"""Cliente del Servidor LDAP de la organización (CU001, paso 5).

Modo "mock": valida contra la lista LDAP_USUARIOS_MOCK del .env (desarrollo).
Modo "real": intenta un bind con ldap3 usando el DN configurado en LDAP_DN_USUARIO.
"""
from app.config import get_settings


class LDAPCliente:
    def __init__(self):
        self.settings = get_settings()

    def validar_credenciales(self, usuario: str, contrasena: str) -> bool:
        if self.settings.ldap_modo.lower() == "mock":
            return self._validar_mock(usuario, contrasena)
        return self._validar_real(usuario, contrasena)

    def _validar_mock(self, usuario: str, contrasena: str) -> bool:
        usuarios = {}
        for par in self.settings.ldap_usuarios_mock.split(","):
            if ":" in par:
                u, c = par.split(":", 1)
                usuarios[u.strip().upper()] = c.strip()
        return usuarios.get(usuario.upper()) == contrasena

    def _validar_real(self, usuario: str, contrasena: str) -> bool:
        from ldap3 import Connection, Server
        from ldap3.core.exceptions import LDAPException

        dn = self.settings.ldap_dn_usuario.format(usuario=usuario)
        try:
            conexion = Connection(Server(self.settings.ldap_servidor, connect_timeout=5), user=dn, password=contrasena)
            ok = conexion.bind()
            conexion.unbind()
            return bool(ok)
        except LDAPException:
            return False
