from dataclasses import dataclass

from app.dominio.documentos import Cpf, Crm
from app.dominio.erros import DadosInvalidos


def _texto_limpo(valor: str) -> str:
    return " ".join(valor.split())


@dataclass(frozen=True)
class Paciente:
    id: str
    nome: str
    cpf: Cpf
    telefone: str

    def __post_init__(self) -> None:
        nome = _texto_limpo(self.nome)
        telefone = "".join(caractere for caractere in self.telefone if caractere.isdigit())
        if len(nome) < 3 or len(nome) > 120:
            raise DadosInvalidos("O nome deve ter entre 3 e 120 caracteres.")
        if len(telefone) not in (10, 11):
            raise DadosInvalidos("Informe o telefone com DDD. Exemplo: 88999990000.")
        object.__setattr__(self, "nome", nome)
        object.__setattr__(self, "telefone", telefone)


@dataclass(frozen=True)
class Medico:
    id: str
    nome: str
    especialidade: str
    crm: Crm

    def __post_init__(self) -> None:
        nome = _texto_limpo(self.nome)
        especialidade = _texto_limpo(self.especialidade)
        if len(nome) < 3 or len(nome) > 120:
            raise DadosInvalidos("O nome deve ter entre 3 e 120 caracteres.")
        if len(especialidade) < 3 or len(especialidade) > 80:
            raise DadosInvalidos("A especialidade deve ter entre 3 e 80 caracteres.")
        object.__setattr__(self, "nome", nome)
        object.__setattr__(self, "especialidade", especialidade)
