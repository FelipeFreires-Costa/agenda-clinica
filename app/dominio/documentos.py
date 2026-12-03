from dataclasses import dataclass

from app.dominio.erros import DadosInvalidos


def _digitos(texto: str) -> str:
    return "".join(caractere for caractere in texto if caractere.isdigit())


def _cpf_valido(cpf: str) -> bool:
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[indice]) * (tamanho + 1 - indice) for indice in range(tamanho))
        digito = (soma * 10 % 11) % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


@dataclass(frozen=True)
class Cpf:
    valor: str

    def __post_init__(self) -> None:
        digitos = _digitos(self.valor)
        if not _cpf_valido(digitos):
            raise DadosInvalidos("CPF inválido.")
        object.__setattr__(self, "valor", digitos)

    @property
    def formatado(self) -> str:
        valor = self.valor
        return f"{valor[0:3]}.{valor[3:6]}.{valor[6:9]}-{valor[9:11]}"


@dataclass(frozen=True)
class Crm:
    valor: str

    def __post_init__(self) -> None:
        limpo = " ".join(self.valor.upper().split())
        if len(_digitos(limpo)) < 4 or len(limpo) > 20:
            raise DadosInvalidos("CRM inválido. Exemplo: CRM/CE 12345.")
        object.__setattr__(self, "valor", limpo)
