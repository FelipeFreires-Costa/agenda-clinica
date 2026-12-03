"""Cria a consulta já válida. GRASP Creator: quem conhece horário, duração e estado inicial cria o objeto."""

from datetime import datetime, timedelta
from uuid import uuid4

from app.dominio.consulta import Consulta, EstadoAgendada
from app.dominio.erros import RegraDeNegocio
from app.dominio.relogio import Relogio

DURACAO_PADRAO = timedelta(minutes=30)


class FabricaDeConsulta:
    def __init__(self, relogio: Relogio, duracao: timedelta = DURACAO_PADRAO) -> None:
        self._relogio = relogio
        self._duracao = duracao

    def criar(self, paciente_id: str, medico_id: str, inicio: datetime) -> Consulta:
        inicio = self._normalizar(inicio)
        if inicio.second != 0:
            raise RegraDeNegocio("Informe o horário sem segundos. Exemplo: 14:00.")
        if inicio.minute not in (0, 30):
            raise RegraDeNegocio(
                "As consultas começam na hora cheia ou na meia hora. Exemplo: 14:00 ou 14:30."
            )
        agora = self._relogio.agora().replace(second=0, microsecond=0)
        if inicio <= agora:
            raise RegraDeNegocio("O horário da consulta precisa ser futuro.")
        return Consulta(
            id=str(uuid4()),
            paciente_id=paciente_id,
            medico_id=medico_id,
            inicio=inicio,
            fim=inicio + self._duracao,
            estado=EstadoAgendada(),
        )

    def _normalizar(self, inicio: datetime) -> datetime:
        if inicio.tzinfo is not None:
            inicio = inicio.astimezone().replace(tzinfo=None)
        return inicio.replace(microsecond=0)
