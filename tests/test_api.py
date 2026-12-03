from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.composicao import criar_aplicacao
from app.infraestrutura.banco_json import BancoJson
from app.infraestrutura.semente import ID_ANA, ID_BRUNO, ID_JOAO, ID_MARIA


@pytest.fixture
def cliente(tmp_path: Path):
    app = criar_aplicacao(tmp_path / "banco.json", semear=False)
    with TestClient(app) as test_client:
        yield test_client


def horario(hora: int, minuto: int = 0) -> str:
    momento = (datetime.now() + timedelta(days=1)).replace(
        hour=hora, minute=minuto, second=0, microsecond=0
    )
    return momento.isoformat(timespec="seconds")


def criar_pessoa(cliente: TestClient, caminho: str, corpo: dict) -> str:
    resposta = cliente.post(caminho, json=corpo)
    assert resposta.status_code == 201, resposta.text
    return resposta.json()["id"]


def test_saude_e_documentacao(cliente: TestClient):
    assert cliente.get("/saude").json()["status"] == "ok"
    pagina = cliente.get("/docs")
    assert pagina.status_code == 200
    assert "swagger" in pagina.text.lower()


def test_rejeita_corpo_incompleto_e_cpf_invalido(cliente: TestClient):
    incompleto = cliente.post("/pacientes", json={"nome": "Ana"})
    assert incompleto.status_code == 422
    assert incompleto.json()["codigo"] == "dados_invalidos"

    cpf = cliente.post(
        "/pacientes",
        json={"nome": "Ana Lima", "cpf": "111.111.111-11", "telefone": "88999990001"},
    )
    assert cpf.status_code == 400
    assert cpf.json()["codigo"] == "dados_invalidos"

    agenda = cliente.get("/consultas", params={"status": "remarcada"})
    assert agenda.status_code == 400


def test_fluxo_de_agenda(cliente: TestClient):
    maria = criar_pessoa(
        cliente,
        "/pacientes",
        {"nome": "Maria Oliveira", "cpf": "529.982.247-25", "telefone": "(88) 99999-0001"},
    )
    joao = criar_pessoa(
        cliente,
        "/pacientes",
        {"nome": "João Lima", "cpf": "39053344705", "telefone": "88988880002"},
    )
    ana = criar_pessoa(
        cliente,
        "/medicos",
        {"nome": "Ana Souza", "especialidade": "Clínico geral", "crm": "crm/ce 12345"},
    )
    bruno = criar_pessoa(
        cliente,
        "/medicos",
        {"nome": "Bruno Alves", "especialidade": "Cardiologia", "crm": "CRM/CE 54321"},
    )

    paciente = cliente.get(f"/pacientes/{maria}").json()
    assert paciente["cpf"] == "529.982.247-25"
    assert paciente["telefone"] == "(88) 99999-0001"
    assert cliente.get(f"/medicos/{ana}").json()["crm"] == "CRM/CE 12345"

    duplicado = cliente.post(
        "/pacientes",
        json={"nome": "Outra Maria", "cpf": "52998224725", "telefone": "85988887777"},
    )
    assert duplicado.status_code == 409

    inicio = horario(14, 0)
    primeira = cliente.post("/consultas", json={"paciente_id": maria, "medico_id": ana, "inicio": inicio})
    assert primeira.status_code == 201, primeira.text
    consulta = primeira.json()
    assert consulta["status"] == "agendada"
    assert consulta["fim"].startswith(inicio[:11] + "14:30")

    assert cliente.post(
        "/consultas", json={"paciente_id": joao, "medico_id": ana, "inicio": inicio}
    ).status_code == 409
    assert cliente.post(
        "/consultas", json={"paciente_id": maria, "medico_id": bruno, "inicio": inicio}
    ).status_code == 409

    outro_medico = cliente.post(
        "/consultas", json={"paciente_id": joao, "medico_id": bruno, "inicio": inicio}
    )
    assert outro_medico.status_code == 201

    cancelada = cliente.post(f"/consultas/{consulta['id']}/cancelar")
    assert cancelada.status_code == 200
    assert cancelada.json()["status"] == "cancelada"

    remarcada = cliente.post("/consultas", json={"paciente_id": maria, "medico_id": ana, "inicio": inicio})
    assert remarcada.status_code == 201, remarcada.text
    concluida = cliente.post(f"/consultas/{remarcada.json()['id']}/concluir")
    assert concluida.json()["status"] == "concluida"
    recusada = cliente.post(f"/consultas/{remarcada.json()['id']}/cancelar")
    assert recusada.status_code == 409
    assert recusada.json()["codigo"] == "transicao_invalida"

    seguinte = cliente.post(
        "/consultas", json={"paciente_id": maria, "medico_id": ana, "inicio": horario(14, 30)}
    )
    assert seguinte.status_code == 201

    dia = inicio[:10]
    agenda = cliente.get("/consultas", params={"medico_id": ana, "dia": dia, "status": "agendada"})
    assert agenda.status_code == 200
    assert [item["id"] for item in agenda.json()] == [seguinte.json()["id"]]
    assert cliente.get("/consultas/nao-existe").status_code == 404


def test_regras_de_horario_e_limite(cliente: TestClient):
    maria = criar_pessoa(
        cliente,
        "/pacientes",
        {"nome": "Maria Oliveira", "cpf": "529.982.247-25", "telefone": "88999990001"},
    )
    ana = criar_pessoa(
        cliente,
        "/medicos",
        {"nome": "Ana Souza", "especialidade": "Clínico geral", "crm": "CRM/CE 12345"},
    )
    passado = datetime.now().replace(minute=0, second=0, microsecond=0) - timedelta(hours=1)
    recusado = cliente.post(
        "/consultas",
        json={"paciente_id": maria, "medico_id": ana, "inicio": passado.isoformat(timespec="seconds")},
    )
    assert recusado.status_code == 422

    quebrado = cliente.post(
        "/consultas",
        json={"paciente_id": maria, "medico_id": ana, "inicio": horario(14, 15)},
    )
    assert quebrado.status_code == 422
    assert cliente.post(
        "/consultas", json={"paciente_id": "ausente", "medico_id": ana, "inicio": horario(16, 0)}
    ).status_code == 404

    for hora in range(8, 12):
        for minuto in (0, 30):
            resposta = cliente.post(
                "/consultas",
                json={"paciente_id": maria, "medico_id": ana, "inicio": horario(hora, minuto)},
            )
            assert resposta.status_code == 201, resposta.text
    limite = cliente.post(
        "/consultas",
        json={"paciente_id": maria, "medico_id": ana, "inicio": horario(12, 0)},
    )
    assert limite.status_code == 409
    assert "limite" in limite.json()["erro"]


def test_semente_e_arquivo_legivel(tmp_path: Path):
    caminho = tmp_path / "banco.json"
    app = criar_aplicacao(caminho, semear=True)
    with TestClient(app) as cliente:
        pacientes = cliente.get("/pacientes").json()
        medicos = cliente.get("/medicos").json()
    assert [pessoa["id"] for pessoa in pacientes] == [ID_JOAO, ID_MARIA]
    assert {medico["id"] for medico in medicos} == {ID_ANA, ID_BRUNO}
    assert "Maria Oliveira" in caminho.read_text(encoding="utf-8")
    texto = str(app.openapi())
    assert ID_MARIA in texto
    assert ID_ANA in texto


def test_banco_recusa_arquivo_ilegivel(tmp_path: Path):
    caminho = tmp_path / "banco.json"
    caminho.write_text("{", encoding="utf-8")
    with pytest.raises(RuntimeError):
        BancoJson(caminho)
