from abc import ABC, abstractmethod
from datetime import datetime


class Relogio(ABC):
    @abstractmethod
    def agora(self) -> datetime:
        raise NotImplementedError


class RelogioDoSistema(Relogio):
    def agora(self) -> datetime:
        return datetime.now()
