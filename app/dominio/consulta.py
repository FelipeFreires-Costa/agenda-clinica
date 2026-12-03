"""Consulta e o padrão State.

Cada status é um objeto. A consulta pede a transição e o estado atual
decide se ela pode acontecer.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from app.dominio.erros import DadosInvalidos, TransicaoInvalida


class EstadoConsulta(ABC):
    nome: str
    ocupa_horario: bool

    @abstractmethod
    def cancelar(self, consulta: "Consulta") -> None:
        raise NotImplementedError

    @abstractmethod
    def concluir(self, consulta: "Consulta") -> None:
        raise NotImplementedError


class EstadoAgendada(EstadoConsulta):
    nome = "agendada"
    ocupa_horario = True

    def cancelar(self, consulta: "Consulta") -> None:
        consulta.definir_estado(EstadoCancelada())

    def concluir(self, consulta: "Consulta") -> None:
        consulta.definir_estado(EstadoConcluida())


class EstadoCancelada(EstadoConsulta):
    nome = "cancelada"
    ocupa_horario = False

    def cancelar(self, consulta: "Consulta") -> None:
        raise TransicaoInvalida("A consulta já está cancelada.")

    def concluir(self, consulta: "Consulta") -> None:
        raise TransicaoInvalida("Não é possível concluir uma consulta cancelada.")


class EstadoConcluida(EstadoConsulta):
    nome = "concluida"
    ocupa_horario = False

    def cancelar(self, consulta: "Consulta") -> None:
        raise TransicaoInvalida("Não é possível cancelar uma consulta concluída.")

    def concluir(self, consulta: "Consulta") -> None:
        raise TransicaoInvalida("A consulta já está concluída.")


_ESTADOS: dict[str, type[EstadoConsulta]] = {
    "agendada": EstadoAgendada,
    "cancelada": EstadoCancelada,
    "concluida": EstadoConcluida,
}


def estado_pelo_nome(nome: str) -> EstadoConsulta:
    """Simple Factory: recria o objeto de estado a partir do que foi gravado."""
    try:
        return _ESTADOS[nome]()
    except KeyError as erro:
        raise DadosInvalidos("Status de consulta desconhecido.") from erro


def status_reconhecido(nome: str) -> bool:
    return nome in _ESTADOS


@dataclass
class Consulta:
    id: str
    paciente_id: str
    medico_id: str
    inicio: datetime
    fim: datetime
    estado: EstadoConsulta

    def __post_init__(self) -> None:
        if self.fim <= self.inicio:
            raise DadosInvalidos("O fim da consulta deve ser depois do início.")

    @property
    def status(self) -> str:
        return self.estado.nome

    @property
    def ocupa_horario(self) -> bool:
        return self.estado.ocupa_horario

    def definir_estado(self, estado: EstadoConsulta) -> None:
        self.estado = estado

    def cancelar(self) -> None:
        self.estado.cancelar(self)

    def concluir(self) -> None:
        self.estado.concluir(self)

    def sobrepoe(self, outra: "Consulta") -> bool:
        return self.inicio < outra.fim and outra.inicio < self.fim
