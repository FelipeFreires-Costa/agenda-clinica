"""Repete o roteiro da defesa contra a API já em execução.

Uso: .venv\\Scripts\\python scripts\\demonstrar.py
"""

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta

BASE = "http://127.0.0.1:8000"


def chamar(metodo: str, caminho: str, corpo: dict | None = None) -> tuple[int, dict | list]:
    dados = None if corpo is None else json.dumps(corpo).encode("utf-8")
    requisicao = urllib.request.Request(
        BASE + caminho,
        data=dados,
        method=metodo,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(requisicao) as resposta:
            return resposta.status, json.loads(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as erro:
        return erro.code, json.loads(erro.read().decode("utf-8"))


def mostrar(titulo: str, status: int, corpo: dict | list) -> None:
    print(f"\n{titulo}")
    print(f"HTTP {status}")
    print(json.dumps(corpo, ensure_ascii=False, indent=2))


def main() -> None:
    try:
        status, corpo = chamar("GET", "/saude")
    except urllib.error.URLError:
        print("A API não está no ar. Suba com:")
        print(r".venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000")
        sys.exit(1)

    mostrar("1. API no ar", status, corpo)
    _, pacientes = chamar("GET", "/pacientes")
    _, medicos = chamar("GET", "/medicos")
    maria = next(pessoa["id"] for pessoa in pacientes if pessoa["nome"] == "Maria Oliveira")
    joao = next(pessoa["id"] for pessoa in pacientes if pessoa["nome"] == "João Lima")
    ana = next(pessoa["id"] for pessoa in medicos if pessoa["nome"] == "Ana Souza")
    bruno = next(pessoa["id"] for pessoa in medicos if pessoa["nome"] == "Bruno Alves")

    amanha = (datetime.now() + timedelta(days=1)).replace(second=0, microsecond=0)
    inicio = None
    criada = None
    for hora in range(8, 18):
        for minuto in (0, 30):
            candidato = amanha.replace(hour=hora, minute=minuto)
            status, corpo = chamar(
                "POST",
                "/consultas",
                {"paciente_id": maria, "medico_id": ana, "inicio": candidato.isoformat(timespec="seconds")},
            )
            if status == 201:
                inicio = candidato
                criada = corpo
                break
        if criada:
            break
    if not criada or not isinstance(criada, dict):
        print("\nNão encontrei horário livre amanhã. Apague data/banco.json e suba a API de novo.")
        sys.exit(1)

    mostrar(f"2. Maria com Ana em {inicio:%d/%m %H:%M}", 201, criada)
    status, corpo = chamar(
        "POST",
        "/consultas",
        {
            "paciente_id": joao,
            "medico_id": ana,
            "inicio": inicio.isoformat(timespec="seconds"),
        },
    )
    mostrar("3. Mesmo horário para o mesmo médico", status, corpo)
    status, corpo = chamar(
        "POST",
        "/consultas",
        {
            "paciente_id": joao,
            "medico_id": bruno,
            "inicio": inicio.isoformat(timespec="seconds"),
        },
    )
    mostrar("4. Mesmo horário com outro médico", status, corpo)
    status, corpo = chamar("POST", f"/consultas/{criada['id']}/cancelar")
    mostrar("5. Cancelar libera o horário", status, corpo)
    status, corpo = chamar(
        "POST",
        "/consultas",
        {
            "paciente_id": maria,
            "medico_id": ana,
            "inicio": inicio.isoformat(timespec="seconds"),
        },
    )
    mostrar("6. Remarcar o horário liberado", status, corpo)
    if status != 201 or not isinstance(corpo, dict):
        sys.exit(1)
    status, concluida = chamar("POST", f"/consultas/{corpo['id']}/concluir")
    mostrar("7. Concluir", status, concluida)
    status, recusa = chamar("POST", f"/consultas/{corpo['id']}/cancelar")
    mostrar("8. Concluída não pode ser cancelada", status, recusa)
    print("\nDemonstração concluída.")


if __name__ == "__main__":
    main()
