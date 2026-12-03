from datetime import datetime

from app.dominio.consulta import Consulta, estado_pelo_nome
from app.dominio.documentos import Cpf, Crm
from app.dominio.entidades import Medico, Paciente


def paciente_para_dict(paciente: Paciente) -> dict:
    return {
        "id": paciente.id,
        "nome": paciente.nome,
        "cpf": paciente.cpf.valor,
        "telefone": paciente.telefone,
    }


def paciente_de_dict(dados: dict) -> Paciente:
    return Paciente(
        id=dados["id"],
        nome=dados["nome"],
        cpf=Cpf(dados["cpf"]),
        telefone=dados["telefone"],
    )


def medico_para_dict(medico: Medico) -> dict:
    return {
        "id": medico.id,
        "nome": medico.nome,
        "especialidade": medico.especialidade,
        "crm": medico.crm.valor,
    }


def medico_de_dict(dados: dict) -> Medico:
    return Medico(
        id=dados["id"],
        nome=dados["nome"],
        especialidade=dados["especialidade"],
        crm=Crm(dados["crm"]),
    )


def consulta_para_dict(consulta: Consulta) -> dict:
    return {
        "id": consulta.id,
        "paciente_id": consulta.paciente_id,
        "medico_id": consulta.medico_id,
        "inicio": consulta.inicio.isoformat(timespec="minutes"),
        "fim": consulta.fim.isoformat(timespec="minutes"),
        "status": consulta.status,
    }


def consulta_de_dict(dados: dict) -> Consulta:
    return Consulta(
        id=dados["id"],
        paciente_id=dados["paciente_id"],
        medico_id=dados["medico_id"],
        inicio=datetime.fromisoformat(dados["inicio"]),
        fim=datetime.fromisoformat(dados["fim"]),
        estado=estado_pelo_nome(dados["status"]),
    )
