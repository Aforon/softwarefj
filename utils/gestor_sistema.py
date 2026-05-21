from typing import List, Optional
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modelos.cliente import Cliente
from modelos.reserva import Reserva
from servicios.servicio import Servicio
from utils.logger import Logger

from excepciones.errores import (
    ClienteInvalidoError,
    ParametroFaltanteError,
    ReservaNoEncontradaError
)


class GestorSistema:
    def __init__(self):
        self._clientes: List[Cliente] = []
        self._servicios: List[Servicio] = []
        self._reservas: List[Reserva] = []
        self._log = Logger("sistema.log", escribir_consola=True)

    def registrar_cliente(self, cliente: Cliente) -> Cliente:
        if cliente is None:
            raise ParametroFaltanteError("cliente", "GestorSistema")

        existente = self.buscar_cliente_por_identificacion(
            cliente.identificacion
        )

        if existente:
            raise ClienteInvalidoError(
                f"Ya existe un cliente con identificación '{cliente.identificacion}'."
            )

        self._clientes.append(cliente)
        self._log.info(f"GestorSistema - Cliente registrado: {cliente}")
        return cliente

    def buscar_cliente_por_id(self, id_cliente: str) -> Optional[Cliente]:
        return next((c for c in self._clientes if c.id == id_cliente), None)

    def buscar_cliente_por_identificacion(
        self,
        identificacion: str
    ) -> Optional[Cliente]:
        return next(
            (c for c in self._clientes if c.identificacion == identificacion),
            None
        )

    def listar_clientes(self) -> List[Cliente]:
        return [c for c in self._clientes if c.activo]

    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        if servicio is None:
            raise ParametroFaltanteError("servicio", "GestorSistema")

        self._servicios.append(servicio)
        self._log.info(f"GestorSistema - Servicio registrado: {servicio}")
        return servicio

    def buscar_servicio_por_id(self, id_servicio: str) -> Optional[Servicio]:
        return next((s for s in self._servicios if s.id == id_servicio), None)

    def listar_servicios(self) -> List[Servicio]:
        return [s for s in self._servicios if s.disponible]

    def crear_reserva(self, reserva: Reserva) -> Reserva:
        if reserva is None:
            raise ParametroFaltanteError("reserva", "GestorSistema")

        self._reservas.append(reserva)
        self._log.info(f"GestorSistema - Reserva agregada: {reserva}")
        return reserva

    def buscar_reserva_por_id(self, id_reserva: str) -> Reserva:
        resultado = next(
            (r for r in self._reservas if r.id == id_reserva),
            None
        )

        if resultado is None:
            raise ReservaNoEncontradaError(id_reserva)

        return resultado

    def listar_reservas(self) -> List[Reserva]:
        return list(self._reservas)
