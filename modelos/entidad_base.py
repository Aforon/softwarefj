import uuid
from abc import ABC, abstractmethod
from datetime import datetime


class EntidadBase(ABC):
    def __init__(self):
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._fecha_creacion: datetime = datetime.now()
        self._activo: bool = True

    @abstractmethod
    def validar(self) -> bool:
        pass

    @abstractmethod
    def descripcion(self) -> str:
        pass

    @property
    def id(self) -> str:
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        return self._fecha_creacion

    @property
    def activo(self) -> bool:
        return self._activo

    def desactivar(self):
        self._activo = False

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self._id})"