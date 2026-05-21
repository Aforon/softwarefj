from enum import Enum
from datetime import datetime
from modelos.entidad_base import EntidadBase
from modelos.cliente import Cliente
from servicios.servicio import Servicio

from excepciones.errores import (
    ReservaInvalidaError,
    EstadoInvalidoError,
    DuracionInvalidaError,
    CostoInvalidoError,
    ParametroFaltanteError,
    OperacionNoPermitidaError,
)

from utils.logger import Logger


class EstadoReserva(Enum):
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    PROCESADA = "PROCESADA"
    CANCELADA = "CANCELADA"


class Reserva(EntidadBase):
    _logger = None  

    def __init__(
        self,
        cliente: Cliente,
        servicio: Servicio,
        duracion: float,
        **parametros_extra,
    ):
        super().__init__()
        self._log = Logger()

        if cliente is None:
            raise ParametroFaltanteError("cliente", "Reserva")
        if servicio is None:
            raise ParametroFaltanteError("servicio", "Reserva")
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("El parámetro 'cliente' debe ser una instancia de Cliente")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("El parámetro 'servicio' debe ser una instancia de Servicio")

        try:
            duracion_float = float(duracion)
        except (TypeError, ValueError) as e:
            raise DuracionInvalidaError(duracion) from e

        try:
            servicio.validar_parametros(duracion_float, **parametros_extra)
        except Exception as e:
            raise ReservaInvalidaError(
                f"Los parámetros de la reserva son inválidos: {e}"
            ) from e

        self.__cliente: Cliente = cliente
        self.__servicio: Servicio = servicio
        self.__duracion: float = duracion_float
        self.__estado: EstadoReserva = EstadoReserva.PENDIENTE
        self.__costo_total: float = 0.0
        self.__fecha_confirmacion: datetime = None
        self.__fecha_cancelacion: datetime = None
        self.__parametros_extra: dict = parametros_extra

        self._log.info(
            "Reserva",
            f"Reserva {self._id} creada → Cliente: {cliente}, Servicio: '{servicio.nombre}', "
            f"Duración: {duracion_float}h",
        )

    @property
    def cliente(self) -> Cliente:
        return self.__cliente

    @property
    def servicio(self) -> Servicio:
        return self.__servicio

    @property
    def duracion(self) -> float:
        return self.__duracion

    @property
    def estado(self) -> EstadoReserva:
        return self.__estado

    @property
    def costo_total(self) -> float:
        return self.__costo_total

    @property
    def fecha_confirmacion(self):
        return self.__fecha_confirmacion

    def confirmar(self) -> float:
        try:
            if self.__estado != EstadoReserva.PENDIENTE:
                raise EstadoInvalidoError(self.__estado.value, "confirmar")

            costo = self.__servicio.calcular_costo(
                self.__duracion, **self.__parametros_extra
            )

        except EstadoInvalidoError:
            self._log.error("Reserva", f"Reserva {self._id}: intento inválido de confirmar")
            raise
        except Exception as e:
            self._log.error("Reserva", f"Reserva {self._id}: error al calcular costo", e)
            raise CostoInvalidoError(
                f"No se pudo calcular el costo de la reserva {self._id}: {e}"
            ) from e
        else:
            self.__costo_total = costo
            self.__estado = EstadoReserva.CONFIRMADA
            self.__fecha_confirmacion = datetime.now()
            self._log.info(
                "Reserva",
                f"Reserva {self._id} CONFIRMADA → Costo: ${costo:,.2f} COP",
            )
        finally:
            self._log.info(
                "Reserva",
                f"Reserva {self._id}: intento de confirmación finalizado (estado: {self.__estado.value}).",
            )

        return self.__costo_total

    def cancelar(self, motivo: str = "Sin motivo especificado") -> bool:
        try:
            if not motivo or not str(motivo).strip():
                raise OperacionNoPermitidaError("cancelar", "El motivo no puede estar vacío")
            if self.__estado in (EstadoReserva.CANCELADA, EstadoReserva.PROCESADA):
                raise EstadoInvalidoError(self.__estado.value, "cancelar")

            self.__estado = EstadoReserva.CANCELADA
            self.__fecha_cancelacion = datetime.now()

        except (EstadoInvalidoError, OperacionNoPermitidaError):
            self._log.error(
                "Reserva",
                f"Reserva {self._id}: no se pudo cancelar (estado: {self.__estado.value})",
            )
            raise
        except Exception as e:
            self._log.error("Reserva", f"Reserva {self._id}: error inesperado al cancelar", e)
            raise
        else:
            self._log.info(
                "Reserva",
                f"Reserva {self._id} CANCELADA → Motivo: '{motivo}'",
            )
            return True
        finally:
            self._log.info(
                "Reserva",
                f"Reserva {self._id}: intento de cancelación finalizado (estado: {self.__estado.value})",
            )

    def procesar(self) -> bool:
        try:
            if self.__estado != EstadoReserva.CONFIRMADA:
                raise EstadoInvalidoError(self.__estado.value, "procesar")
            self.__estado = EstadoReserva.PROCESADA

        except EstadoInvalidoError:
            self._log.error("Reserva", f"Reserva {self._id}: no se puede procesar (estado: {self.__estado.value})")
            raise
        except Exception as e:
            self._log.error("Reserva", f"Reserva {self._id}: error inesperado al procesar", e)
            raise
        else:
            self._log.info("Reserva", f"Reserva {self._id} PROCESADA exitosamente")
            return True
        finally:
            self._log.info(
                "Reserva",
                f"Reserva {self._id}: intento de procesamiento finalizado (estado: {self.__estado.value})",
            )

    def validar(self) -> bool:
        return (
            self.__cliente is not None
            and self.__servicio is not None
            and self.__duracion > 0
        )

    def descripcion(self) -> str:
        fecha_conf = (
            self.__fecha_confirmacion.strftime("%Y-%m-%d %H:%M:%S")
            if self.__fecha_confirmacion
            else "—"
        )
        return (
            f"[Reserva] ID: {self._id}\n"
            f"  Cliente       : {self.__cliente}\n"
            f"  Servicio      : {self.__servicio.nombre}\n"
            f"  Duración      : {self.__duracion}h\n"
            f"  Estado        : {self.__estado.value}\n"
            f"  Costo total   : ${self.__costo_total:,.2f} COP\n"
            f"  Confirmada    : {fecha_conf}\n"
            f"  Params extra  : {self.__parametros_extra}\n"
            f"  Creada        : {self._fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    def __str__(self):
        return (
            f"Reserva({self._id}, {self.__cliente}, '{self.__servicio.nombre}', "
            f"{self.__duracion}h, {self.__estado.value})"
        )