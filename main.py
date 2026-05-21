from simulacion.simulacion import ejecutar_simulacion
from utils.logger import Logger


def main():
    log = Logger("sistema.log", escribir_consola=True)

    log.info("Iniciando sistema Software FJ")

    try:
        ejecutar_simulacion()
        log.info("Simulación finalizada correctamente")

    except Exception as e:
        log.error(f"Error en ejecución: {e}")
        raise


if __name__ == "__main__":
    main()