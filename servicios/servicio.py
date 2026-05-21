import sys
import os
from abc import ABC, abstractmethod

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modelos.entidad_base import EntidadBase

from excepciones.errores import (
    ServicioInvalidoError,
    ServicioNoDisponibleError,
    ParametroFaltanteError,
    DuracionInvalidaError,
    CostoInvalidoError
)

class Servicio(EntidadBase, ABC):

    IMPUESTO_DEFAULT = 0.19

    def __init__(
        self,
        nombre: str,
        precio_hora: float,
        duracion_min: float = 0.5,
        duracion_max: float = 8.0,
    ):
        super().__init__()

        if not nombre or not str(nombre).strip():
            raise ParametroFaltanteError("nombre", "Servicio")

        if precio_hora is None:
            raise ParametroFaltanteError("precio_hora", "Servicio")

        if precio_hora <= 0:
            raise ServicioInvalidoError(
                f"El precio por hora debe ser positivo, se recibió {precio_hora}.",
                nombre
            )

        self._nombre = str(nombre).strip()
        self._precio_hora = float(precio_hora)
        self._disponible = True
        self._duracion_min = duracion_min
        self._duracion_max = duracion_max

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def precio_hora(self) -> float:
        return self._precio_hora

    @property
    def disponible(self) -> bool:
        return self._disponible

    def marcar_no_disponible(self):
        self._disponible = False

    def marcar_disponible(self):
        self._disponible = True

    @abstractmethod
    def calcular_costo(self, duracion: float, **kwargs) -> float:
        pass

    @abstractmethod
    def validar_parametros(self, duracion: float, **kwargs) -> bool:
        pass

    @abstractmethod
    def descripcion(self) -> str:
        pass

    def validar(self) -> bool:
        return bool(self._nombre and self._precio_hora > 0)

    def _validar_duracion(self, duracion: float):
        try:
            duracion = float(duracion)
        except (TypeError, ValueError):
            raise DuracionInvalidaError(duracion)

        if not (self._duracion_min <= duracion <= self._duracion_max):
            raise DuracionInvalidaError(
                duracion,
                self._duracion_min,
                self._duracion_max
            )

        return duracion

    def _verificar_disponibilidad(self):
        if not self._disponible:
            raise ServicioNoDisponibleError(
                self._nombre,
                "El servicio está marcado como no disponible"
            )

    def __str__(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return f"{self.__class__.__name__}('{self._nombre}', ${self._precio_hora}/h, {estado})"

class ReservaDeSala(Servicio):

    def __init__(self, nombre="Reserva de Sala", precio_hora=50000):
        super().__init__(nombre, precio_hora, duracion_min=1, duracion_max=8)

    def validar_parametros(self, duracion: float, **kwargs) -> bool:
        self._verificar_disponibilidad()
        self._validar_duracion(duracion)
        return True

    def calcular_costo(self, duracion: float, **kwargs) -> float:
        self.validar_parametros(duracion)
        costo = duracion * self.precio_hora
        return costo * (1 + self.IMPUESTO_DEFAULT)

    def descripcion(self) -> str:
        return (
            f"Servicio: {self.nombre}\n"
            f"Precio/Hora: ${self.precio_hora}\n"
            f"Disponible: {'Sí' if self.disponible else 'No'}"
        )


class AlquilerDeEquipo(Servicio):

    def __init__(self, nombre="Alquiler de Equipo", precio_hora=30000):
        super().__init__(nombre, precio_hora, duracion_min=1, duracion_max=12)

    def validar_parametros(self, duracion: float, **kwargs) -> bool:
        self._verificar_disponibilidad()
        self._validar_duracion(duracion)
        return True

    def calcular_costo(self, duracion: float, **kwargs) -> float:
        self.validar_parametros(duracion)

        seguro = kwargs.get("seguro", False)

        costo = duracion * self.precio_hora

        if seguro:
            costo += 10000

        return costo * (1 + self.IMPUESTO_DEFAULT)

    def descripcion(self) -> str:
        return (
            f"Servicio: {self.nombre}\n"
            f"Precio/Hora: ${self.precio_hora}\n"
            f"Disponible: {'Sí' if self.disponible else 'No'}"
        )


class AsesoriaEspecializada(Servicio):

    def __init__(self, nombre="Asesoría Especializada", precio_hora=80000):
        super().__init__(nombre, precio_hora, duracion_min=1, duracion_max=6)

    def validar_parametros(self, duracion: float, **kwargs) -> bool:
        self._verificar_disponibilidad()
        self._validar_duracion(duracion)
        return True

    def calcular_costo(self, duracion: float, **kwargs) -> float:
        self.validar_parametros(duracion)

        descuento = kwargs.get("descuento", 0)

        if descuento < 0 or descuento > 100:
            raise CostoInvalidoError(
                f"Descuento inválido: {descuento}"
            )

        costo = duracion * self.precio_hora
        costo -= costo * (descuento / 100)

        return costo * (1 + self.IMPUESTO_DEFAULT)

    def descripcion(self) -> str:
        return (
            f"Servicio: {self.nombre}\n"
            f"Precio/Hora: ${self.precio_hora}\n"
            f"Disponible: {'Sí' if self.disponible else 'No'}"
        )