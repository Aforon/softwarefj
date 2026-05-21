import os
from datetime import datetime


class Logger:
    _instancia = None

    def __new__(cls, ruta_log="sistema.log", escribir_consola=True):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializar(ruta_log, escribir_consola)
        return cls._instancia

    def _inicializar(self, ruta_log, escribir_consola):
        self.escribir_consola = escribir_consola

        carpeta_actual = os.path.dirname(os.path.abspath(__file__))

        self.ruta_log = os.path.join(carpeta_actual, ruta_log)

        try:
            if not os.path.exists(self.ruta_log):
                with open(self.ruta_log, "w", encoding="utf-8") as f:
                    f.write("=== LOG SOFTWARE FJ ===\n")
        except Exception:
            self.ruta_log = None

    def _escribir(self, nivel, mensaje):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"[{timestamp}] [{nivel}] {mensaje}"

        if self.ruta_log:
            try:
                with open(self.ruta_log, "a", encoding="utf-8") as f:
                    f.write(linea + "\n")
            except Exception:
                pass

        if self.escribir_consola:
            print(linea)

    def info(self, *mensaje):
        self._escribir("INFO", " ".join(map(str, mensaje)))

    def warning(self, *mensaje):
        self._escribir("WARNING", " ".join(map(str, mensaje)))

    def error(self, *mensaje):
        self._escribir("ERROR", " ".join(map(str, mensaje)))

    def debug(self, *mensaje):
        self._escribir("DEBUG", " ".join(map(str, mensaje)))