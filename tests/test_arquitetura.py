import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] / "app"


def importacoes(pacote: str) -> list[str]:
    modulos = []
    for arquivo in (RAIZ / pacote).rglob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                modulos.extend(alias.name for alias in no.names)
            elif isinstance(no, ast.ImportFrom) and no.module:
                modulos.append(no.module)
    return modulos


def test_dominio_nao_conhece_framework_nem_outras_camadas():
    proibidos = ("fastapi", "pydantic", "uvicorn", "app.aplicacao", "app.infraestrutura", "app.interface")
    for modulo in importacoes("dominio"):
        assert not any(modulo.startswith(proibido) for proibido in proibidos), modulo


def test_casos_de_uso_nao_conhecem_http_nem_banco():
    proibidos = ("fastapi", "pydantic", "uvicorn", "app.infraestrutura", "app.interface")
    for modulo in importacoes("aplicacao"):
        assert not any(modulo.startswith(proibido) for proibido in proibidos), modulo
