# Requisitos

## Problema

Em consultório pequeno a agenda ainda passa por caderno ou conversa de mensagem. O prejuízo direto é marcar duas pessoas no mesmo horário e não saber, no fim do dia, o que foi cancelado e o que foi atendido.

O MVP trata só desse fluxo. Quem usa o sistema, nesta versão, é a atendente. Paciente e médico aparecem nos cadastros, mas não entram com login.

## Escopo

Entram no MVP:

- cadastro de paciente e de médico
- agendamento de consulta com duração fixa de 30 minutos
- consulta da agenda por médico, paciente, status e dia
- cancelamento e conclusão

Ficam fora, de propósito:

- login e perfis
- prontuário, exame e receita
- pagamento e convênio
- encaixe e lista de espera
- tela gráfica: a defesa usa o Swagger em `/docs`
- várias unidades da clínica

A duração fixa e a grade de hora cheia ou meia hora existem para o MVP ser demonstrável. A verificação de conflito compara intervalos, então a regra continua válida se a duração mudar depois.

## Atores

| Ator | Papel |
| --- | --- |
| Atendente | Único usuário do MVP. Cadastra, agenda, cancela e conclui. |
| Paciente | Interessado. Não acessa a API. |
| Médico | Interessado. A agenda é consultada pela atendente. |

## Requisitos funcionais

| ID | Requisito |
| --- | --- |
| RF01 | Cadastrar paciente com nome, CPF e telefone |
| RF02 | Listar e buscar paciente |
| RF03 | Cadastrar médico com nome, especialidade e CRM |
| RF04 | Listar e buscar médico |
| RF05 | Agendar consulta para um paciente, um médico e um horário futuro |
| RF06 | Listar consultas, com filtro de agenda por médico, paciente, status e dia |
| RF07 | Cancelar consulta agendada |
| RF08 | Concluir consulta agendada |

## Regras de negócio

| ID | Regra |
| --- | --- |
| RN01 | CPF válido e único |
| RN02 | CRM com ao menos 4 dígitos e único |
| RN03 | Telefone com DDD: 10 ou 11 dígitos |
| RN04 | Consulta dura 30 minutos |
| RN05 | Início na hora cheia ou na meia hora, sem segundos |
| RN06 | Horário futuro |
| RN07 | O médico não pode ter dois horários sobrepostos que ainda ocupam a agenda |
| RN08 | O paciente também não |
| RN09 | No máximo 8 consultas que ocupam horário, por médico, no mesmo dia |
| RN10 | Só uma consulta agendada pode ser cancelada ou concluída |
| RN11 | Consulta cancelada ou concluída deixa de ocupar horário |

## Requisitos não funcionais

| ID | Requisito |
| --- | --- |
| RNF01 | API HTTP com JSON |
| RNF02 | Regras no domínio; casos de uso sem FastAPI e sem acesso a arquivo |
| RNF03 | Erro com mensagem e código estável |
| RNF04 | Documentação OpenAPI em `/docs` |
| RNF05 | Persistência em arquivo local, sem instalar servidor de banco |
| RNF06 | Testes automáticos das regras e do fluxo HTTP |

## Rastreio até a API

| Requisito | Caso de uso | Endpoint |
| --- | --- | --- |
| RF01 | Cadastrar paciente | `POST /pacientes` |
| RF02 | Consultar paciente | `GET /pacientes` e `GET /pacientes/{id}` |
| RF03 | Cadastrar médico | `POST /medicos` |
| RF04 | Consultar médico | `GET /medicos` e `GET /medicos/{id}` |
| RF05 | Agendar consulta | `POST /consultas` |
| RF06 | Consultar agenda | `GET /consultas` |
| RF07 | Cancelar consulta | `POST /consultas/{id}/cancelar` |
| RF08 | Concluir consulta | `POST /consultas/{id}/concluir` |

Os dados de demonstração, gravados na primeira execução, são:

| Pessoa | Identificador | Documento |
| --- | --- | --- |
| Maria Oliveira | `11111111-1111-1111-1111-111111111111` | CPF 529.982.247-25 |
| João Lima | `11111111-1111-1111-1111-111111111112` | CPF 390.533.447-05 |
| Ana Souza, clínico geral | `22222222-2222-2222-2222-222222222221` | CRM/CE 12345 |
| Bruno Alves, cardiologia | `22222222-2222-2222-2222-222222222222` | CRM/CE 54321 |
