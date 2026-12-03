class ErroDeDominio(Exception):
    """Falha de negócio. A camada HTTP escolhe o status a partir de `codigo`."""

    codigo = "regra_de_negocio"

    def __init__(self, mensagem: str) -> None:
        self.mensagem = mensagem
        super().__init__(mensagem)


class DadosInvalidos(ErroDeDominio):
    codigo = "dados_invalidos"


class NaoEncontrado(ErroDeDominio):
    codigo = "nao_encontrado"


class ConflitoDeAgenda(ErroDeDominio):
    codigo = "conflito"


class CadastroDuplicado(ErroDeDominio):
    codigo = "conflito"


class TransicaoInvalida(ErroDeDominio):
    codigo = "transicao_invalida"


class RegraDeNegocio(ErroDeDominio):
    codigo = "regra_de_negocio"
