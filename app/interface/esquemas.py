from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.dominio.consulta import Consulta
from app.dominio.entidades import Medico, Paciente

# Os mesmos identificadores da semente de demonstração.
EXEMPLO_PACIENTE = "11111111-1111-1111-1111-111111111111"
EXEMPLO_MEDICO = "22222222-2222-2222-2222-222222222221"


def formatar_telefone(digitos: str) -> str:
    if len(digitos) == 11:
        return f"({digitos[0:2]}) {digitos[2:7]}-{digitos[7:]}"
    if len(digitos) == 10:
        return f"({digitos[0:2]}) {digitos[2:6]}-{digitos[6:]}"
    return digitos


class CriarPaciente(BaseModel):
    nome: str = Field(examples=["Maria Oliveira"])
    cpf: str = Field(examples=["529.982.247-25"])
    telefone: str = Field(examples=["88999990001"])

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"nome": "Carla Mendes", "cpf": "111.444.777-35", "telefone": "88977770003"}
            ]
        }
    )


class PacienteSaida(BaseModel):
    id: str
    nome: str
    cpf: str
    telefone: str

    @classmethod
    def de(cls, paciente: Paciente) -> "PacienteSaida":
        return cls(
            id=paciente.id,
            nome=paciente.nome,
            cpf=paciente.cpf.formatado,
            telefone=formatar_telefone(paciente.telefone),
        )


class CriarMedico(BaseModel):
    nome: str = Field(examples=["Ana Souza"])
    especialidade: str = Field(examples=["Clínico geral"])
    crm: str = Field(examples=["CRM/CE 12345"])


class MedicoSaida(BaseModel):
    id: str
    nome: str
    especialidade: str
    crm: str

    @classmethod
    def de(cls, medico: Medico) -> "MedicoSaida":
        return cls(
            id=medico.id,
            nome=medico.nome,
            especialidade=medico.especialidade,
            crm=medico.crm.valor,
        )


class CriarConsulta(BaseModel):
    paciente_id: str = Field(examples=[EXEMPLO_PACIENTE])
    medico_id: str = Field(examples=[EXEMPLO_MEDICO])
    inicio: datetime = Field(examples=["2026-12-10T14:00:00"])

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "paciente_id": EXEMPLO_PACIENTE,
                    "medico_id": EXEMPLO_MEDICO,
                    "inicio": "2026-12-10T14:00:00",
                }
            ]
        }
    )


class ConsultaSaida(BaseModel):
    id: str
    paciente_id: str
    medico_id: str
    inicio: datetime
    fim: datetime
    status: str

    @classmethod
    def de(cls, consulta: Consulta) -> "ConsultaSaida":
        return cls(
            id=consulta.id,
            paciente_id=consulta.paciente_id,
            medico_id=consulta.medico_id,
            inicio=consulta.inicio,
            fim=consulta.fim,
            status=consulta.status,
        )
