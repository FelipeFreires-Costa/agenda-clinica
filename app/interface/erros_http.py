from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.dominio.erros import ErroDeDominio

STATUS_HTTP = {
    "dados_invalidos": 400,
    "nao_encontrado": 404,
    "conflito": 409,
    "transicao_invalida": 409,
    "regra_de_negocio": 422,
}


def registrar_erros(app: FastAPI) -> None:
    @app.exception_handler(ErroDeDominio)
    async def tratar_dominio(_request: Request, exc: ErroDeDominio) -> JSONResponse:
        return JSONResponse(
            status_code=STATUS_HTTP.get(exc.codigo, 400),
            content={"erro": exc.mensagem, "codigo": exc.codigo},
        )

    @app.exception_handler(RequestValidationError)
    async def tratar_corpo(_request: Request, exc: RequestValidationError) -> JSONResponse:
        detalhes = []
        for item in exc.errors():
            campo = ".".join(
                str(parte) for parte in item["loc"] if parte not in ("body", "query", "path")
            )
            detalhes.append({"campo": campo or "requisicao", "mensagem": _traduzir(item["msg"])})
        return JSONResponse(
            status_code=422,
            content={"erro": "Dados inválidos.", "codigo": "dados_invalidos", "detalhes": detalhes},
        )


def _traduzir(mensagem: str) -> str:
    if mensagem == "Field required":
        return "Campo obrigatório."
    if "valid datetime" in mensagem or "valid date" in mensagem:
        return "Data ou hora inválida. Exemplo: 2026-12-10T14:00:00."
    return mensagem
