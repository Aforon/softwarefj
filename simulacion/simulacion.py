import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modelos.cliente import Cliente
from modelos.reserva import Reserva
from servicios.servicio import ReservaDeSala, AlquilerDeEquipo, AsesoriaEspecializada
from excepciones.errores import *
from utils.logger import Logger
from utils.gestor_sistema import GestorSistema

def titulo(numero, texto):
    print(f"OPERACIÓN {numero:02d}: {texto}")

def exito(mensaje):
    print(f"Éxito: {mensaje}")


def fallo(mensaje):
    print(f"Error: {mensaje}")


def info(mensaje):
    print(f"Info: {mensaje}")

def ejecutar_simulacion():
    log = Logger("sistema.log", escribir_consola=True)
    gestor = GestorSistema()

    clientes_creados = []
    servicios_creados = []
    reservas_creadas = []

    titulo(1, "Registrar clientes válidos")

    clientes_data = [
        ("Juan Perez", "juan@gmail.com", "3001234567", "CC12345"),
        ("Maria Gomez", "maria@gmail.com", "3009876543", "CC54321"),
        ("Carlos Ruiz", "carlos@gmail.com", "3014567890", "CC99999"),
    ]

    for nombre, correo, telefono, identificacion in clientes_data:
        try:
            c = Cliente(nombre, correo, telefono, identificacion)
            gestor.registrar_cliente(c)
            clientes_creados.append(c)
            exito(f"Cliente creado: {c}")
            log.info(f"Cliente creado: {c}")
        except Exception as e:
            fallo(str(e))

    titulo(2, "Registrar clientes inválidos")

    casos_invalidos = [
        ("", "correo@gmail.com", "3001111111", "CC11111"),
        ("AB", "correo@gmail.com", "3001111111", "CC22222"),
        ("Juan", "correo_malo", "3001111111", "CC33333"),
        ("Juan", "juan@gmail.com", "123", "CC44444"),
        ("Juan", "juan@gmail.com", "3001111111", "ID"),
    ]

    for datos in casos_invalidos:
        try:
            c = Cliente(*datos)
            gestor.registrar_cliente(c)
            fallo("Se esperaba error pero no ocurrió")
        except Exception as e:
            exito(f"Error capturado: {e}")

    titulo(3, "Crear servicios válidos")

    try:
        sala_a = ReservaDeSala("Sala Bogotá", 80000)
        gestor.registrar_servicio(sala_a)
        servicios_creados.append(sala_a)
        exito(f"Servicio creado: {sala_a}")

        sala_b = ReservaDeSala("Sala Medellín", 60000)
        gestor.registrar_servicio(sala_b)
        servicios_creados.append(sala_b)
        exito(f"Servicio creado: {sala_b}")

        equipo = AlquilerDeEquipo("Laptop HP", 25000)
        gestor.registrar_servicio(equipo)
        servicios_creados.append(equipo)
        exito(f"Servicio creado: {equipo}")

        asesoria1 = AsesoriaEspecializada("Consultoría Ciberseguridad", 150000)
        gestor.registrar_servicio(asesoria1)
        servicios_creados.append(asesoria1)
        exito(f"Servicio creado: {asesoria1}")

        asesoria2 = AsesoriaEspecializada("Asesoría Desarrollo Web", 90000)
        gestor.registrar_servicio(asesoria2)
        servicios_creados.append(asesoria2)
        exito(f"Servicio creado: {asesoria2}")

    except Exception as e:
        fallo(str(e))

    titulo(4, "Crear servicios inválidos")

    casos_servicios = [
        lambda: ReservaDeSala("", 50000),
        lambda: ReservaDeSala("Sala X", -1000),
        lambda: AlquilerDeEquipo("", 20000),
        lambda: AsesoriaEspecializada("Asesoría", -5000),
    ]

    for caso in casos_servicios:
        try:
            s = caso()
            fallo("Se esperaba error")
        except Exception as e:
            exito(f"Error capturado: {e}")

    titulo(5, "Reservas válidas")

    cliente1 = clientes_creados[0]
    cliente2 = clientes_creados[1]

    try:
        r1 = Reserva(cliente1, sala_a, 3)
        gestor.crear_reserva(r1)
        costo = r1.confirmar()
        reservas_creadas.append(r1)
        exito(f"Reserva confirmada: ${costo:,.2f}")

        r2 = Reserva(cliente2, equipo, 4, seguro=True)
        gestor.crear_reserva(r2)
        costo = r2.confirmar()
        reservas_creadas.append(r2)
        exito(f"Reserva confirmada: ${costo:,.2f}")

        r3 = Reserva(cliente1, asesoria1, 2, descuento=10)
        gestor.crear_reserva(r3)
        costo = r3.confirmar()
        reservas_creadas.append(r3)
        exito(f"Reserva confirmada: ${costo:,.2f}")

    except Exception as e:
        fallo(str(e))

    titulo(6, "Reservas fallidas")

    try:
        Reserva(cliente1, sala_a, 0.2)
        fallo("Se esperaba error")
    except Exception as e:
        exito(f"Error capturado: {e}")

    sala_b.marcar_no_disponible()

    try:
        r = Reserva(cliente1, sala_b, 2)
        r.confirmar()
        fallo("Se esperaba error")
    except Exception as e:
        exito(f"Error capturado: {e}")

    sala_b.marcar_disponible()

    titulo(7, "Cancelar reserva")

    try:
        r = Reserva(cliente2, sala_b, 2)
        gestor.crear_reserva(r)
        r.confirmar()
        r.cancelar("Cliente canceló")
        exito(f"Reserva cancelada: {r.estado.value}")
    except Exception as e:
        fallo(str(e))

    titulo(8, "Estados inválidos")

    try:
        reservas_creadas[0].confirmar()
        fallo("Se esperaba error")
    except Exception as e:
        exito(f"Doble confirmación rechazada: {e}")

    try:
        r = Reserva(cliente1, asesoria2, 2)
        r.procesar()
        fallo("Se esperaba error")
    except Exception as e:
        exito(f"Procesar pendiente rechazado: {e}")

    try:
        r = Reserva(cliente1, asesoria2, 1)
        r.cancelar("Primera")
        r.cancelar("Segunda")
        fallo("Se esperaba error")
    except Exception as e:
        exito(f"Doble cancelación rechazada: {e}")

    titulo(9, "Cálculos de costo")

    try:
        info(f"Sala 3h: ${sala_a.calcular_costo(3):,.2f}")
        info(f"Equipo 4h con seguro: ${equipo.calcular_costo(4, seguro=True):,.2f}")
        info(f"Asesoría 2h descuento 20%: ${asesoria1.calcular_costo(2, descuento=20):,.2f}")

        try:
            asesoria1.calcular_costo(2, descuento=200)
        except Exception as e:
            exito(f"Descuento inválido capturado: {e}")

    except Exception as e:
        fallo(str(e))

    titulo(10, "Ciclo de vida completo")

    try:
        r = Reserva(cliente1, asesoria2, 3, descuento=5)
        gestor.crear_reserva(r)

        info(f"Estado inicial: {r.estado.value}")

        costo = r.confirmar()
        info(f"Confirmada: ${costo:,.2f}")

        r.procesar()
        exito(f"Procesada: {r.estado.value}")

    except Exception as e:
        fallo(str(e))


if __name__ == "__main__":
    ejecutar_simulacion()