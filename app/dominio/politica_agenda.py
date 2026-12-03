"""Regras da agenda nos padrões Strategy e Composite.

O caso de uso depende só de PoliticaDeAgenda. Cada regra concreta
faz uma verificação. PoliticasCombinadas junta várias regras e se
comporta como se fosse uma só.
"""

from abc import ABC, abstractmethod

from app.dominio.consulta import Consulta
from app.dominio.erros import ConflitoDeAgenda

LIMITE_CONSULTAS_POR_DIA = 8


class PoliticaDeAgenda(ABC):
    @abstractmethod
    def validar(self, nova: Consulta, existentes: list[Consulta]) -> None:
        raise NotImplementedError


class PoliticaSemSobreposicao(PoliticaDeAgenda):
    def __init__(self, campo: str, mensagem: str) -> None:
        if campo not in {"medico_id", "paciente_id"}:
            raise ValueError("Campo de sobreposição desconhecido.")
        self._campo = campo
        self._mensagem = mensagem

    def validar(self, nova: Consulta, existentes: list[Consulta]) -> None:
        chave = getattr(nova, self._campo)
        for atual in existentes:
            if atual.id == nova.id or not atual.ocupa_horario:
                continue
            if getattr(atual, self._campo) != chave:
                continue
            if atual.sobrepoe(nova):
                raise ConflitoDeAgenda(self._mensagem)


class PoliticaLimiteDiario(PoliticaDeAgenda):
    def __init__(self, maximo: int = LIMITE_CONSULTAS_POR_DIA) -> None:
        if maximo < 1:
            raise ValueError("O limite diário deve ser positivo.")
        self.maximo = maximo

    def validar(self, nova: Consulta, existentes: list[Consulta]) -> None:
        dia = nova.inicio.date()
        ocupadas = [
            atual
            for atual in existentes
            if atual.id != nova.id
            and atual.medico_id == nova.medico_id
            and atual.ocupa_horario
            and atual.inicio.date() == dia
        ]
        if len(ocupadas) >= self.maximo:
            raise ConflitoDeAgenda(
                f"O médico já atingiu o limite de {self.maximo} consultas neste dia."
            )


class PoliticasCombinadas(PoliticaDeAgenda):
    def __init__(self, politicas: list[PoliticaDeAgenda]) -> None:
        self._politicas = list(politicas)

    def validar(self, nova: Consulta, existentes: list[Consulta]) -> None:
        for politica in self._politicas:
            politica.validar(nova, existentes)
