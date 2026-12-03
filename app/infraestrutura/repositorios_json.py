from app.dominio.consulta import Consulta
from app.dominio.entidades import Medico, Paciente
from app.dominio.repositorios import (
    RepositorioDeConsultas,
    RepositorioDeMedicos,
    RepositorioDePacientes,
)
from app.infraestrutura.banco_json import BancoJson
from app.infraestrutura.mapeadores import (
    consulta_de_dict,
    consulta_para_dict,
    medico_de_dict,
    medico_para_dict,
    paciente_de_dict,
    paciente_para_dict,
)


class RepositorioDePacientesJson(RepositorioDePacientes):
    def __init__(self, banco: BancoJson) -> None:
        self._banco = banco

    def salvar(self, paciente: Paciente) -> None:
        def alterar(itens: list[dict]) -> list[dict]:
            restantes = [item for item in itens if item["id"] != paciente.id]
            restantes.append(paciente_para_dict(paciente))
            return restantes

        self._banco.atualizar("pacientes", alterar)

    def buscar_por_id(self, paciente_id: str) -> Paciente | None:
        for dados in self._banco.listar("pacientes"):
            if dados["id"] == paciente_id:
                return paciente_de_dict(dados)
        return None

    def buscar_por_cpf(self, cpf: str) -> Paciente | None:
        for dados in self._banco.listar("pacientes"):
            if dados["cpf"] == cpf:
                return paciente_de_dict(dados)
        return None

    def listar(self) -> list[Paciente]:
        return [paciente_de_dict(dados) for dados in self._banco.listar("pacientes")]


class RepositorioDeMedicosJson(RepositorioDeMedicos):
    def __init__(self, banco: BancoJson) -> None:
        self._banco = banco

    def salvar(self, medico: Medico) -> None:
        def alterar(itens: list[dict]) -> list[dict]:
            restantes = [item for item in itens if item["id"] != medico.id]
            restantes.append(medico_para_dict(medico))
            return restantes

        self._banco.atualizar("medicos", alterar)

    def buscar_por_id(self, medico_id: str) -> Medico | None:
        for dados in self._banco.listar("medicos"):
            if dados["id"] == medico_id:
                return medico_de_dict(dados)
        return None

    def buscar_por_crm(self, crm: str) -> Medico | None:
        for dados in self._banco.listar("medicos"):
            if dados["crm"] == crm:
                return medico_de_dict(dados)
        return None

    def listar(self) -> list[Medico]:
        return [medico_de_dict(dados) for dados in self._banco.listar("medicos")]


class RepositorioDeConsultasJson(RepositorioDeConsultas):
    def __init__(self, banco: BancoJson) -> None:
        self._banco = banco

    def salvar(self, consulta: Consulta) -> None:
        def alterar(itens: list[dict]) -> list[dict]:
            restantes = [item for item in itens if item["id"] != consulta.id]
            restantes.append(consulta_para_dict(consulta))
            return restantes

        self._banco.atualizar("consultas", alterar)

    def buscar_por_id(self, consulta_id: str) -> Consulta | None:
        for dados in self._banco.listar("consultas"):
            if dados["id"] == consulta_id:
                return consulta_de_dict(dados)
        return None

    def listar(self) -> list[Consulta]:
        return [consulta_de_dict(dados) for dados in self._banco.listar("consultas")]
