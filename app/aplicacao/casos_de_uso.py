"""Casos de uso da aplicação.

Cada classe é um controlador de caso de uso (GRASP): coordena domínio
e repositórios e não conhece HTTP.
"""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import uuid4

from app.dominio.consulta import Consulta, status_reconhecido
from app.dominio.documentos import Cpf, Crm
from app.dominio.entidades import Medico, Paciente
from app.dominio.erros import CadastroDuplicado, DadosInvalidos, NaoEncontrado
from app.dominio.fabrica_consulta import FabricaDeConsulta
from app.dominio.politica_agenda import PoliticaDeAgenda
from app.dominio.repositorios import (
    RepositorioDeConsultas,
    RepositorioDeMedicos,
    RepositorioDePacientes,
)


@dataclass
class CadastrarPaciente:
    pacientes: RepositorioDePacientes

    def executar(self, nome: str, cpf: str, telefone: str) -> Paciente:
        documento = Cpf(cpf)
        paciente = Paciente(id=str(uuid4()), nome=nome, cpf=documento, telefone=telefone)
        if self.pacientes.buscar_por_cpf(documento.valor) is not None:
            raise CadastroDuplicado("Já existe um paciente com esse CPF.")
        self.pacientes.salvar(paciente)
        return paciente


@dataclass
class ListarPacientes:
    pacientes: RepositorioDePacientes

    def executar(self) -> list[Paciente]:
        return sorted(self.pacientes.listar(), key=lambda paciente: paciente.nome)


@dataclass
class ObterPaciente:
    pacientes: RepositorioDePacientes

    def executar(self, paciente_id: str) -> Paciente:
        paciente = self.pacientes.buscar_por_id(paciente_id)
        if paciente is None:
            raise NaoEncontrado("Paciente não encontrado.")
        return paciente


@dataclass
class CadastrarMedico:
    medicos: RepositorioDeMedicos

    def executar(self, nome: str, especialidade: str, crm: str) -> Medico:
        registro = Crm(crm)
        medico = Medico(id=str(uuid4()), nome=nome, especialidade=especialidade, crm=registro)
        if self.medicos.buscar_por_crm(registro.valor) is not None:
            raise CadastroDuplicado("Já existe um médico com esse CRM.")
        self.medicos.salvar(medico)
        return medico


@dataclass
class ListarMedicos:
    medicos: RepositorioDeMedicos

    def executar(self) -> list[Medico]:
        return sorted(self.medicos.listar(), key=lambda medico: medico.nome)


@dataclass
class ObterMedico:
    medicos: RepositorioDeMedicos

    def executar(self, medico_id: str) -> Medico:
        medico = self.medicos.buscar_por_id(medico_id)
        if medico is None:
            raise NaoEncontrado("Médico não encontrado.")
        return medico


@dataclass
class AgendarConsulta:
    pacientes: RepositorioDePacientes
    medicos: RepositorioDeMedicos
    consultas: RepositorioDeConsultas
    fabrica: FabricaDeConsulta
    politica: PoliticaDeAgenda

    def executar(self, paciente_id: str, medico_id: str, inicio: datetime) -> Consulta:
        if self.pacientes.buscar_por_id(paciente_id) is None:
            raise NaoEncontrado("Paciente não encontrado.")
        if self.medicos.buscar_por_id(medico_id) is None:
            raise NaoEncontrado("Médico não encontrado.")
        consulta = self.fabrica.criar(paciente_id, medico_id, inicio)
        self.politica.validar(consulta, self.consultas.listar())
        self.consultas.salvar(consulta)
        return consulta


@dataclass
class ListarConsultas:
    consultas: RepositorioDeConsultas
    pacientes: RepositorioDePacientes
    medicos: RepositorioDeMedicos

    def executar(
        self,
        medico_id: str | None = None,
        paciente_id: str | None = None,
        status: str | None = None,
        dia: date | None = None,
    ) -> list[Consulta]:
        if medico_id is not None and self.medicos.buscar_por_id(medico_id) is None:
            raise NaoEncontrado("Médico não encontrado.")
        if paciente_id is not None and self.pacientes.buscar_por_id(paciente_id) is None:
            raise NaoEncontrado("Paciente não encontrado.")
        if status is not None and not status_reconhecido(status):
            raise DadosInvalidos("Status inválido. Use agendada, cancelada ou concluida.")

        resultado = self.consultas.listar()
        if medico_id is not None:
            resultado = [consulta for consulta in resultado if consulta.medico_id == medico_id]
        if paciente_id is not None:
            resultado = [consulta for consulta in resultado if consulta.paciente_id == paciente_id]
        if status is not None:
            resultado = [consulta for consulta in resultado if consulta.status == status]
        if dia is not None:
            resultado = [consulta for consulta in resultado if consulta.inicio.date() == dia]
        return sorted(resultado, key=lambda consulta: consulta.inicio)


@dataclass
class ObterConsulta:
    consultas: RepositorioDeConsultas

    def executar(self, consulta_id: str) -> Consulta:
        consulta = self.consultas.buscar_por_id(consulta_id)
        if consulta is None:
            raise NaoEncontrado("Consulta não encontrada.")
        return consulta


@dataclass
class CancelarConsulta:
    consultas: RepositorioDeConsultas

    def executar(self, consulta_id: str) -> Consulta:
        consulta = self._buscar(consulta_id)
        consulta.cancelar()
        self.consultas.salvar(consulta)
        return consulta

    def _buscar(self, consulta_id: str) -> Consulta:
        consulta = self.consultas.buscar_por_id(consulta_id)
        if consulta is None:
            raise NaoEncontrado("Consulta não encontrada.")
        return consulta


@dataclass
class ConcluirConsulta:
    consultas: RepositorioDeConsultas

    def executar(self, consulta_id: str) -> Consulta:
        consulta = self.consultas.buscar_por_id(consulta_id)
        if consulta is None:
            raise NaoEncontrado("Consulta não encontrada.")
        consulta.concluir()
        self.consultas.salvar(consulta)
        return consulta
