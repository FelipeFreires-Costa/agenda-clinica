from abc import ABC, abstractmethod

from app.dominio.consulta import Consulta
from app.dominio.entidades import Medico, Paciente


class RepositorioDePacientes(ABC):
    @abstractmethod
    def salvar(self, paciente: Paciente) -> None:
        raise NotImplementedError

    @abstractmethod
    def buscar_por_id(self, paciente_id: str) -> Paciente | None:
        raise NotImplementedError

    @abstractmethod
    def buscar_por_cpf(self, cpf: str) -> Paciente | None:
        raise NotImplementedError

    @abstractmethod
    def listar(self) -> list[Paciente]:
        raise NotImplementedError


class RepositorioDeMedicos(ABC):
    @abstractmethod
    def salvar(self, medico: Medico) -> None:
        raise NotImplementedError

    @abstractmethod
    def buscar_por_id(self, medico_id: str) -> Medico | None:
        raise NotImplementedError

    @abstractmethod
    def buscar_por_crm(self, crm: str) -> Medico | None:
        raise NotImplementedError

    @abstractmethod
    def listar(self) -> list[Medico]:
        raise NotImplementedError


class RepositorioDeConsultas(ABC):
    @abstractmethod
    def salvar(self, consulta: Consulta) -> None:
        raise NotImplementedError

    @abstractmethod
    def buscar_por_id(self, consulta_id: str) -> Consulta | None:
        raise NotImplementedError

    @abstractmethod
    def listar(self) -> list[Consulta]:
        raise NotImplementedError
