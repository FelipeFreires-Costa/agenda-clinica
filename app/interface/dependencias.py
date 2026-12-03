from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request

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


@dataclass
class Dependencias:
    cadastrar_paciente: CadastrarPaciente
    listar_pacientes: ListarPacientes
    obter_paciente: ObterPaciente
    cadastrar_medico: CadastrarMedico
    listar_medicos: ListarMedicos
    obter_medico: ObterMedico
    agendar_consulta: AgendarConsulta
    listar_consultas: ListarConsultas
    obter_consulta: ObterConsulta
    cancelar_consulta: CancelarConsulta
    concluir_consulta: ConcluirConsulta


def obter_dependencias(request: Request) -> Dependencias:
    return request.app.state.dependencias


Deps = Annotated[Dependencias, Depends(obter_dependencias)]
