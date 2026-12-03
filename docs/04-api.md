# API

Base: `http://127.0.0.1:8000`  
Contrato interativo: `http://127.0.0.1:8000/docs`

O corpo de erro de negócio tem sempre `erro` e `codigo`:

```json
{
  "erro": "O médico já possui consulta nesse horário.",
  "codigo": "conflito"
}
```

Corpo JSON inválido responde 422 com `detalhes` por campo.

## Endpoints

| Método | Caminho | Sucesso | Função |
| --- | --- | --- | --- |
| GET | `/saude` | 200 | Confere se o processo está no ar |
| POST | `/pacientes` | 201 | Cadastra paciente |
| GET | `/pacientes` | 200 | Lista pacientes |
| GET | `/pacientes/{id}` | 200 | Busca um paciente |
| POST | `/medicos` | 201 | Cadastra médico |
| GET | `/medicos` | 200 | Lista médicos |
| GET | `/medicos/{id}` | 200 | Busca um médico |
| POST | `/consultas` | 201 | Agenda |
| GET | `/consultas` | 200 | Lista e filtra a agenda |
| GET | `/consultas/{id}` | 200 | Busca uma consulta |
| POST | `/consultas/{id}/cancelar` | 200 | Cancela, sem corpo |
| POST | `/consultas/{id}/concluir` | 200 | Conclui, sem corpo |

`GET /consultas` aceita `medico_id`, `paciente_id`, `status` (`agendada`, `cancelada`, `concluida`) e `dia` (`AAAA-MM-DD`). Os filtros se combinam. A resposta vem ordenada pelo início.

## Exemplos

Cadastrar paciente:

```json
{
  "nome": "Carla Mendes",
  "cpf": "111.444.777-35",
  "telefone": "88977770003"
}
```

A resposta devolve o CPF formatado e o telefone com DDD, mesmo que a entrada venha só com dígitos.

Cadastrar médico:

```json
{
  "nome": "Ana Souza",
  "especialidade": "Clínico geral",
  "crm": "CRM/CE 12345"
}
```

Agendar, usando os identificadores da semente:

```json
{
  "paciente_id": "11111111-1111-1111-1111-111111111111",
  "medico_id": "22222222-2222-2222-2222-222222222221",
  "inicio": "2026-12-10T14:00:00"
}
```

O horário é local, sem fuso. Se vier com fuso, a API converte para o fuso da máquina. Consultas de demonstração devem usar um dia futuro, em hora cheia ou meia hora.

Resposta:

```json
{
  "id": "gerado",
  "paciente_id": "11111111-1111-1111-1111-111111111111",
  "medico_id": "22222222-2222-2222-2222-222222222221",
  "inicio": "2026-12-10T14:00:00",
  "fim": "2026-12-10T14:30:00",
  "status": "agendada"
}
```

Agenda da Dra. Ana naquele dia:

```
GET /consultas?medico_id=22222222-2222-2222-2222-222222222221&dia=2026-12-10
```

## Horários encostados

14:00–14:30 e 14:30–15:00 podem coexistir para o mesmo médico. O fim de uma é o início da outra, então os intervalos não se cruzam. 14:00 com 14:00 gera conflito.

Depois de cancelar ou concluir, aquele intervalo volta a ficar livre porque o estado deixa de ocupar horário.
