import sys
import os
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modelos.entidad_base import EntidadBase
from excepciones.errores import ClienteInvalidoError, ParametroFaltanteError


class Cliente(EntidadBase):
    _PATRON_CORREO = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$")
    _PATRON_TELEFONO = re.compile(r"^3\d{9}$")
    def __init__(
        self,
        nombre: str,
        correo: str,
        telefono: str,
        identificacion: str,
    ):
        super().__init__()

        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.identificacion = identificacion

    @property
    def id(self):
        return self._id

    @property
    def activo(self):
        return self._activo

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str):
        if valor is None:
            raise ParametroFaltanteError("nombre", "Cliente")

        valor = str(valor).strip()

        if not valor:
            raise ClienteInvalidoError(
                "El nombre no puede estar vacío", "nombre"
            )

        if len(valor) < 3:
            raise ClienteInvalidoError(
                "El nombre debe tener al menos 3 caracteres", "nombre"
            )

        if not re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]+$", valor):
            raise ClienteInvalidoError(
                "El nombre solo puede contener letras y espacios", "nombre"
            )

        self.__nombre = valor

    @property
    def correo(self) -> str:
        return self.__correo

    @correo.setter
    def correo(self, valor: str):
        if valor is None:
            raise ParametroFaltanteError("correo", "Cliente")

        valor = str(valor).strip().lower()

        if not valor:
            raise ClienteInvalidoError(
                "El correo no puede estar vacío", "correo"
            )

        if not self._PATRON_CORREO.match(valor):
            raise ClienteInvalidoError(
                f"'{valor}' no tiene un formato de correo válido", "correo"
            )

        self.__correo = valor

    @property
    def telefono(self) -> str:
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str):
        if valor is None:
            raise ParametroFaltanteError("telefono", "Cliente")

        valor = str(valor).strip().replace(" ", "").replace("-", "")

        if not valor:
            raise ClienteInvalidoError(
                "El teléfono no puede estar vacío", "telefono"
            )

        if not self._PATRON_TELEFONO.match(valor):
            raise ClienteInvalidoError(
                f"'{valor}' no es un número de teléfono válido",
                "telefono",
            )

        self.__telefono = valor

    @property
    def identificacion(self) -> str:
        return self.__identificacion

    @identificacion.setter
    def identificacion(self, valor: str):
        if valor is None:
            raise ParametroFaltanteError("identificacion", "Cliente")

        valor = str(valor).strip()

        if not valor:
            raise ClienteInvalidoError(
                "La identificación no puede estar vacía",
                "identificacion"
            )

        if not re.match(r"^[a-zA-Z0-9\-]{5,20}$", valor):
            raise ClienteInvalidoError(
                "La identificación debe ser alfanumérica",
                "identificacion"
            )

        self.__identificacion = valor

    def validar(self) -> bool:
        return all([
            self.__nombre,
            self.__correo,
            self.__telefono,
            self.__identificacion
        ])

    def descripcion(self) -> str:
        return (
            f"Cliente [{self.id}]\n"
            f"  Nombre        : {self.__nombre}\n"
            f"  Correo        : {self.__correo}\n"
            f"  Teléfono      : {self.__telefono}\n"
            f"  Identificación: {self.__identificacion}\n"
            f"  Activo        : {'Sí' if self.activo else 'No'}\n"
            f"  Registrado    : "
            f"{self._fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    def __str__(self):
        return f"Cliente({self.__nombre}, {self.__correo})"