from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from app.dominio.consulta import Consulta, EstadoAgendada, EstadoCancelada
from app.dominio.documentos import Cpf, Crm
from app.dominio.entidades import Medico, Paciente
from app.dominio.erros import ConflitoDeAgenda, DadosInvalidos, RegraDeNegocio, TransicaoInvalida
from app.dominio.fabrica_consulta import FabricaDeConsulta
from app.dominio.politica_agenda import (
    PoliticaLimiteDiario,
    PoliticaSemSobreposicao,
    PoliticasCombinadas,
)
from app.dominio.relogio import Relogio


class RelogioFixo(Relogio):
    def __init__(self, momento: datetime) -> None:
        self.momento = momento

    def agora(self) -> datetime:
        return self.momento


def consulta(inicio: datetime, minutos: int = 30, medico: str = "m1", paciente: str = "p1", estado=None):
    return Consulta(
        id=str(uuid4()),
        paciente_id=paciente,
        medico_id=medico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=minutos),
        estado=estado or EstadoAgendada(),
    )


def test_cpf_aceita_mascara_e_rejeita_invalido():
    assert Cpf("529.982.247-25").valor == "52998224725"
    assert Cpf("52998224725").formatado == "529.982.247-25"
    with pytest.raises(DadosInvalidos):
        Cpf("111.111.111-11")
    with pytest.raises(DadosInvalidos):
        Cpf("123")


def test_crm_normaliza_e_rejeita_curto():
    assert Crm("crm/ce 12345").valor == "CRM/CE 12345"
    with pytest.raises(DadosInvalidos):
        Crm("CE 12")


def test_paciente_limpa_telefone_e_nome():
    paciente = Paciente("1", "  Maria   Oliveira ", Cpf("52998224725"), "(88) 99999-0001")
    assert paciente.nome == "Maria Oliveira"
    assert paciente.telefone == "88999990001"
    with pytest.raises(DadosInvalidos):
        Paciente("1", "Ana", Cpf("52998224725"), "9999")


def test_medico_exige_especialidade():
    with pytest.raises(DadosInvalidos):
        Medico("1", "Ana Souza", "Oi", Crm("CRM/CE 12345"))


def test_fabrica_cria_consulta_de_trinta_minutos():
    relogio = RelogioFixo(datetime(2026, 12, 2, 8, 0))
    criada = FabricaDeConsulta(relogio).criar("p", "m", datetime(2026, 12, 3, 14, 0))
    assert criada.fim - criada.inicio == timedelta(minutes=30)
    assert criada.status == "agendada"
    assert criada.ocupa_horario


def test_fabrica_recusa_passado_minuto_quebrado_e_segundos():
    fabrica = FabricaDeConsulta(RelogioFixo(datetime(2026, 12, 2, 8, 0)))
    with pytest.raises(RegraDeNegocio):
        fabrica.criar("p", "m", datetime(2026, 12, 2, 8, 0))
    with pytest.raises(RegraDeNegocio):
        fabrica.criar("p", "m", datetime(2026, 12, 3, 14, 15))
    with pytest.raises(RegraDeNegocio):
        fabrica.criar("p", "m", datetime(2026, 12, 3, 14, 0, 10))


def test_intervalos_adjacentes_nao_se_sobrepoem_e_parciais_sim():
    base = datetime(2026, 12, 3, 14, 0)
    assert not consulta(base).sobrepoe(consulta(base + timedelta(minutes=30)))
    longa = consulta(base, minutos=60)
    assert longa.sobrepoe(consulta(base + timedelta(minutes=30)))


def test_politica_bloqueia_medico_e_paciente_e_ignora_cancelada():
    inicio = datetime(2026, 12, 3, 14, 0)
    politica = PoliticasCombinadas(
        [
            PoliticaSemSobreposicao("medico_id", "médico"),
            PoliticaSemSobreposicao("paciente_id", "paciente"),
        ]
    )
    ocupada = consulta(inicio, medico="ana", paciente="maria")
    with pytest.raises(ConflitoDeAgenda, match="médico"):
        politica.validar(consulta(inicio, medico="ana", paciente="joao"), [ocupada])
    with pytest.raises(ConflitoDeAgenda, match="paciente"):
        politica.validar(consulta(inicio, medico="bruno", paciente="maria"), [ocupada])
    politica.validar(consulta(inicio, medico="bruno", paciente="joao"), [ocupada])
    ocupada.estado = EstadoCancelada()
    politica.validar(consulta(inicio, medico="ana", paciente="maria"), [ocupada])


def test_limite_diario_considera_so_quem_ocupa_horario():
    dia = datetime(2026, 12, 3, 8, 0)
    politica = PoliticaLimiteDiario(2)
    primeira = consulta(dia, medico="ana")
    segunda = consulta(dia + timedelta(minutes=30), medico="ana")
    terceira = consulta(dia + timedelta(hours=1), medico="ana")
    with pytest.raises(ConflitoDeAgenda, match="limite"):
        politica.validar(terceira, [primeira, segunda])
    segunda.estado = EstadoCancelada()
    politica.validar(terceira, [primeira, segunda])
    outro_dia = consulta(dia + timedelta(days=1), medico="ana")
    politica.validar(outro_dia, [primeira, segunda])


def test_transicoes_de_estado():
    marcada = consulta(datetime(2026, 12, 3, 14, 0))
    marcada.cancelar()
    assert marcada.status == "cancelada"
    assert not marcada.ocupa_horario
    with pytest.raises(TransicaoInvalida):
        marcada.concluir()

    feita = consulta(datetime(2026, 12, 3, 15, 0))
    feita.concluir()
    with pytest.raises(TransicaoInvalida):
        feita.cancelar()
