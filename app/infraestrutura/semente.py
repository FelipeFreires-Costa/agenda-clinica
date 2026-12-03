from app.dominio.documentos import Cpf, Crm
from app.dominio.entidades import Medico, Paciente
from app.dominio.repositorios import RepositorioDeMedicos, RepositorioDePacientes

ID_MARIA = "11111111-1111-1111-1111-111111111111"
ID_JOAO = "11111111-1111-1111-1111-111111111112"
ID_ANA = "22222222-2222-2222-2222-222222222221"
ID_BRUNO = "22222222-2222-2222-2222-222222222222"


def semear_demonstracao(
    pacientes: RepositorioDePacientes,
    medicos: RepositorioDeMedicos,
) -> None:
    if pacientes.listar() or medicos.listar():
        return

    pacientes.salvar(
        Paciente(
            id=ID_MARIA,
            nome="Maria Oliveira",
            cpf=Cpf("529.982.247-25"),
            telefone="88999990001",
        )
    )
    pacientes.salvar(
        Paciente(
            id=ID_JOAO,
            nome="João Lima",
            cpf=Cpf("390.533.447-05"),
            telefone="88988880002",
        )
    )
    medicos.salvar(
        Medico(
            id=ID_ANA,
            nome="Ana Souza",
            especialidade="Clínico geral",
            crm=Crm("CRM/CE 12345"),
        )
    )
    medicos.salvar(
        Medico(
            id=ID_BRUNO,
            nome="Bruno Alves",
            especialidade="Cardiologia",
            crm=Crm("CRM/CE 54321"),
        )
    )
