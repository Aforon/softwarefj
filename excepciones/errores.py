class SoftwareFJError(Exception):
    # Excepción base para todos los errores del sistema.
    def __init__(self, mensaje: str, codigo: str = "ERR_GENERICO"):
        self.mensaje = mensaje
        self.codigo = codigo
        super().__init__(f"[{codigo}] {mensaje}")

    def __str__(self):
        return f"[{self.codigo}] {self.mensaje}"


class ClienteInvalidoError(SoftwareFJError):
    # Error cuando los datos de un cliente no son válidos.
    def __init__(self, mensaje: str, campo: str = ""):
        self.campo = campo
        codigo = "ERR_CLIENTE"
        detalle = f"Campo '{campo}': {mensaje}" if campo else mensaje
        super().__init__(detalle, codigo)


class ServicioInvalidoError(SoftwareFJError):
    # Error cuando un servicio tiene datos inválidos.
    def __init__(self, mensaje: str, servicio: str = ""):
        self.servicio = servicio
        codigo = "ERR_SERVICIO"
        detalle = f"Servicio '{servicio}': {mensaje}" if servicio else mensaje
        super().__init__(detalle, codigo)


class ServicioNoDisponibleError(ServicioInvalidoError):
    # Error cuando un servicio no está disponible.
    def __init__(self, nombre_servicio: str, razon: str = ""):
        self.nombre_servicio = nombre_servicio
        mensaje = f"El servicio '{nombre_servicio}' no está disponible"
        if razon:
            mensaje += f": {razon}"
        SoftwareFJError.__init__(self, mensaje, "ERR_NO_DISPONIBLE")


class ReservaInvalidaError(SoftwareFJError):
    # Error cuando una reserva no puede procesarse.
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_RESERVA")


class ReservaNoEncontradaError(ReservaInvalidaError):
    # Error cuando no existe la reserva solicitada.
    def __init__(self, id_reserva: str):
        self.id_reserva = id_reserva
        super().__init__(f"No se encontró la reserva con ID '{id_reserva}'")


class DuracionInvalidaError(SoftwareFJError):
    # Error cuando la duración ingresada no es válida.
    def __init__(self, duracion, minimo: float = None, maximo: float = None):
        self.duracion = duracion
        if minimo is not None and maximo is not None:
            mensaje = (
                f"Duración '{duracion}' inválida. "
                f"Debe estar entre {minimo} y {maximo} horas."
            )
        else:
            mensaje = f"Duración '{duracion}' no es un valor válido."
        super().__init__(mensaje, "ERR_DURACION")


class CostoInvalidoError(SoftwareFJError):
    # Error cuando el costo calculado no es válido.
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_COSTO")


class EstadoInvalidoError(SoftwareFJError):
    # Error cuando una operación no coincide con el estado actual.
    def __init__(self, estado_actual: str, operacion: str):
        self.estado_actual = estado_actual
        self.operacion = operacion
        mensaje = (
            f"No se puede ejecutar '{operacion}' "
            f"cuando el estado es '{estado_actual}'."
        )
        super().__init__(mensaje, "ERR_ESTADO")


class ParametroFaltanteError(SoftwareFJError):
    # Error cuando falta un parámetro obligatorio.
    def __init__(self, parametro: str, contexto: str = ""):
        self.parametro = parametro
        detalle = f"Parámetro obligatorio '{parametro}' no proporcionado"
        if contexto:
            detalle += f" en {contexto}"
        super().__init__(detalle, "ERR_PARAM_FALTANTE")


class OperacionNoPermitidaError(SoftwareFJError):
    # Error cuando una operación no está autorizada.
    def __init__(self, operacion: str, razon: str = ""):
        self.operacion = operacion
        mensaje = f"Operación '{operacion}' no está permitida"
        if razon:
            mensaje += f": {razon}"
        super().__init__(mensaje, "ERR_OP_NO_PERMITIDA")