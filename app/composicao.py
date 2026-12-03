"""Ponto único de montagem da aplicação.

Aqui as interfaces do domínio recebem implementações concretas.
Os casos de uso não importam esta camada.
"""

from pathlib import Path

from fastapi import FastAPI

from app.aplicacao.casos_de_uso import (
    AgendarConsulta,
    CadastrarMedico,
    CadastrarPaciente,
    CancelarConsulta,
    ConcluirConsulta,
    ListarConsultas,
    ListarMedicos,
    ListarPacientes,
    ObterConsulta,
    ObterMedico,
    ObterPaciente,
)
from app.dominio.fabrica_consulta import FabricaDeConsulta
from app.dominio.politica_agenda import (
    LIMITE_CONSULTAS_POR_DIA,
    PoliticaLimiteDiario,
    PoliticaSemSobreposicao,
    PoliticasCombinadas,
)
from app.dominio.relogio import RelogioDoSistema
from app.infraestrutura.banco_json import BancoJson
from app.infraestrutura.repositorios_json import (
    RepositorioDeConsultasJson,
    RepositorioDeMedicosJson,
    RepositorioDePacientesJson,
)
from app.infraestrutura.semente import semear_demonstracao
from app.interface.dependencias import Dependencias
from app.interface.erros_http import registrar_erros
from app.interface.rotas import router


def criar_aplicacao(caminho_banco: Path | None = None, semear: bool = True) -> FastAPI:
    caminho = caminho_banco or Path(__file__).resolve().parents[1] / "data" / "banco.json"
    banco = BancoJson(caminho)
    pacientes = RepositorioDePacientesJson(banco)
    medicos = RepositorioDeMedicosJson(banco)
    consultas = RepositorioDeConsultasJson(banco)
    if semear:
        semear_demonstracao(pacientes, medicos)

    politica = PoliticasCombinadas(
        [
            PoliticaSemSobreposicao("medico_id", "O médico já possui consulta nesse horário."),
            PoliticaSemSobreposicao("paciente_id", "O paciente já possui consulta nesse horário."),
            PoliticaLimiteDiario(LIMITE_CONSULTAS_POR_DIA),
        ]
    )
    fabrica = FabricaDeConsulta(RelogioDoSistema())
    app = FastAPI(
        title="Agenda Clínica",
        summary="MVP de agendamento de consultas",
        description=(
            "API do MVP de agendamento de consultas. "
            "UniCatólica — Análise e Projeto de Sistemas II."
        ),
        version="1.0.0",
    )
    app.state.dependencias = Dependencias(
        cadastrar_paciente=CadastrarPaciente(pacientes),
        listar_pacientes=ListarPacientes(pacientes),
        obter_paciente=ObterPaciente(pacientes),
        cadastrar_medico=CadastrarMedico(medicos),
        listar_medicos=ListarMedicos(medicos),
        obter_medico=ObterMedico(medicos),
        agendar_consulta=AgendarConsulta(pacientes, medicos, consultas, fabrica, politica),
        listar_consultas=ListarConsultas(consultas, pacientes, medicos),
        obter_consulta=ObterConsulta(consultas),
        cancelar_consulta=CancelarConsulta(consultas),
        concluir_consulta=ConcluirConsulta(consultas),
    )
    registrar_erros(app)
    app.include_router(router)
    return app
