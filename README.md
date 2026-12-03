# Agenda Clínica

Centro Universitário Católica de Quixadá — UniCatólica  
Curso de Sistemas de Informação  
Análise e Projeto de Sistemas II — 2026.2

API REST de um consultório pequeno. A atendente cadastra pacientes e médicos, marca consultas de 30 minutos e cancela ou conclui o que já foi marcado. O sistema recusa horário ocupado, horário no passado e mais de 8 consultas no mesmo dia para o mesmo médico.

## Equipe

| Nome | Matrícula | Parte da defesa |
| --- | --- | --- |
| Felipe Freires da Costa | 2023010627 | Problema, requisitos, casos de uso e demonstração da API |
| Gabriel da Silva Lopes | 2022010469 | Diagramas, camadas, SOLID e padrões no código |

## Subir o projeto

Na pasta do trabalho, no PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abrir [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). O Swagger já vem com dois pacientes e dois médicos.

Para repetir o roteiro pela linha de comando, em outro terminal:

```powershell
.venv\Scripts\python scripts\demonstrar.py
```

Python 3.11 ou superior. Não precisa de banco instalado: os dados ficam em `data/banco.json`.

## Documentos

| Arquivo | Conteúdo |
| --- | --- |
| [docs/01-requisitos.md](docs/01-requisitos.md) | Problema, escopo, requisitos e regras |
| [docs/02-modelagem-uml.md](docs/02-modelagem-uml.md) | Casos de uso, classes e sequência |
| [docs/03-arquitetura-e-padroes.md](docs/03-arquitetura-e-padroes.md) | Camadas, SOLID, GoF e GRASP |
| [docs/04-api.md](docs/04-api.md) | Endpoints, erros e exemplos |
| [docs/05-roteiro-defesa.md](docs/05-roteiro-defesa.md) | Falas do Felipe e do Gabriel, na ordem da defesa |
| [docs/Roteiro-da-Defesa.pdf](docs/Roteiro-da-Defesa.pdf) | O mesmo roteiro em PDF, para abrir ou imprimir |
| [docs/diagramas.html](docs/diagramas.html) | Diagramas para abrir no projetor |

Os diagramas estão em Mermaid, no mesmo repositório do código. Para levar um PNG ao slide, copie o bloco em [mermaid.live](https://mermaid.live) e exporte a imagem.

## O que a banca encontra no código

```
app/
  dominio/           regras, entidades, State e Strategy
  aplicacao/         um caso de uso por classe
  infraestrutura/    arquivo JSON e tradução entidade ↔ dicionário
  interface/         rotas, JSON de entrada e saída, erros HTTP
  composicao.py      única montagem das dependências
  main.py            sobe a API
tests/               regras de domínio, fluxo HTTP e fronteira das camadas
```

A primeira execução grava Maria Oliveira, João Lima, Ana Souza (clínico geral) e Bruno Alves (cardiologia). Para voltar a esses dados, pare a API, apague `data/banco.json` e suba de novo.
