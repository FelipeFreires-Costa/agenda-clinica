from datetime import date

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

from app.interface.dependencias import Deps
from app.interface.esquemas import (
    ConsultaSaida,
    CriarConsulta,
    CriarMedico,
    CriarPaciente,
    MedicoSaida,
    PacienteSaida,
)

router = APIRouter()


@router.get("/", include_in_schema=False)
def raiz() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@router.get("/saude", tags=["Sistema"], summary="Verificar se a API está no ar")
def saude() -> dict[str, str]:
    return {"status": "ok", "servico": "agenda-clinica"}


@router.post("/pacientes", response_model=PacienteSaida, status_code=201, tags=["Pacientes"], summary="Cadastrar paciente")
def criar_paciente(entrada: CriarPaciente, deps: Deps) -> PacienteSaida:
    paciente = deps.cadastrar_paciente.executar(entrada.nome, entrada.cpf, entrada.telefone)
    return PacienteSaida.de(paciente)


@router.get("/pacientes", response_model=list[PacienteSaida], tags=["Pacientes"], summary="Listar pacientes")
def listar_pacientes(deps: Deps) -> list[PacienteSaida]:
    return [PacienteSaida.de(paciente) for paciente in deps.listar_pacientes.executar()]


@router.get("/pacientes/{paciente_id}", response_model=PacienteSaida, tags=["Pacientes"], summary="Buscar paciente")
def obter_paciente(paciente_id: str, deps: Deps) -> PacienteSaida:
    return PacienteSaida.de(deps.obter_paciente.executar(paciente_id))


@router.post("/medicos", response_model=MedicoSaida, status_code=201, tags=["Médicos"], summary="Cadastrar médico")
def criar_medico(entrada: CriarMedico, deps: Deps) -> MedicoSaida:
    medico = deps.cadastrar_medico.executar(entrada.nome, entrada.especialidade, entrada.crm)
    return MedicoSaida.de(medico)


@router.get("/medicos", response_model=list[MedicoSaida], tags=["Médicos"], summary="Listar médicos")
def listar_medicos(deps: Deps) -> list[MedicoSaida]:
    return [MedicoSaida.de(medico) for medico in deps.listar_medicos.executar()]


@router.get("/medicos/{medico_id}", response_model=MedicoSaida, tags=["Médicos"], summary="Buscar médico")
def obter_medico(medico_id: str, deps: Deps) -> MedicoSaida:
    return MedicoSaida.de(deps.obter_medico.executar(medico_id))


@router.post("/consultas", response_model=ConsultaSaida, status_code=201, tags=["Consultas"], summary="Agendar consulta")
def agendar(entrada: CriarConsulta, deps: Deps) -> ConsultaSaida:
    consulta = deps.agendar_consulta.executar(entrada.paciente_id, entrada.medico_id, entrada.inicio)
    return ConsultaSaida.de(consulta)


@router.get("/consultas", response_model=list[ConsultaSaida], tags=["Consultas"], summary="Listar consultas e consultar a agenda")
def listar_consultas(
    deps: Deps,
    medico_id: str | None = None,
    paciente_id: str | None = None,
    status: str | None = None,
    dia: date | None = None,
) -> list[ConsultaSaida]:
    consultas = deps.listar_consultas.executar(medico_id, paciente_id, status, dia)
    return [ConsultaSaida.de(consulta) for consulta in consultas]


@router.get("/consultas/{consulta_id}", response_model=ConsultaSaida, tags=["Consultas"], summary="Buscar consulta")
def obter_consulta(consulta_id: str, deps: Deps) -> ConsultaSaida:
    return ConsultaSaida.de(deps.obter_consulta.executar(consulta_id))


@router.post(
    "/consultas/{consulta_id}/cancelar",
    response_model=ConsultaSaida,
    tags=["Consultas"],
    summary="Cancelar consulta agendada",
)
def cancelar(consulta_id: str, deps: Deps) -> ConsultaSaida:
    return ConsultaSaida.de(deps.cancelar_consulta.executar(consulta_id))


@router.post(
    "/consultas/{consulta_id}/concluir",
    response_model=ConsultaSaida,
    tags=["Consultas"],
    summary="Concluir consulta agendada",
)
def concluir(consulta_id: str, deps: Deps) -> ConsultaSaida:
    return ConsultaSaida.de(deps.concluir_consulta.executar(consulta_id))
