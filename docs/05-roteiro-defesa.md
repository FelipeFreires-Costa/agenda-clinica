# Roteiro da defesa

Tempo alvo: 10 minutos. A API já está no ar em [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) antes de começar. Se a agenda de demonstração estiver cheia, pare o processo, apague `data/banco.json` e suba de novo.

Quem apresenta olha para a banca e mostra a tela só no momento de apontar diagrama, arquivo ou Swagger.

## 1. Problema e requisitos — Felipe Freires da Costa, cerca de 2 minutos

Consultório pequeno, agenda em caderno ou mensagem, marcações duplicadas. O MVP é a API da atendente: cadastrar, agendar, consultar a agenda, cancelar e concluir.

Mostrar a tabela de requisitos em `docs/01-requisitos.md` e o caso de uso em `docs/02-modelagem-uml.md`. Dizer em uma frase o que ficou de fora: login, prontuário, pagamento e tela. A defesa prova a API, que é o pedido do trabalho.

## 2. Classes e sequência — Gabriel da Silva Lopes, cerca de 2 minutos

Começar pelo modelo simples: paciente e médico têm várias consultas. Passar para o diagrama de classes do projeto e nomear três coisas, apontando no desenho:

- `EstadoConsulta` e as três subclasses
- `PoliticaDeAgenda` com as regras e `PoliticasCombinadas`
- `AgendarConsulta` dependendo da política e do repositório, não da classe JSON

Fechar com a sequência de cancelar: a rota chama o caso de uso, o caso de uso chama `consulta.cancelar()`, o estado atual decide.

## 3. Código — Gabriel da Silva Lopes, cerca de 3 minutos

Abrir só estes arquivos, nesta ordem:

1. `app/dominio/consulta.py` — os três estados. Ler `EstadoAgendada.cancelar` e `EstadoConcluida.cancelar`.
2. `app/dominio/politica_agenda.py` — uma política e a classe que junta as outras.
3. `app/aplicacao/casos_de_uso.py` — o método `AgendarConsulta.executar`.
4. `app/composicao.py` — o ponto em que a lista de políticas e o repositório JSON são montados.

Frase de SOLID que cabe nesse trecho: o caso de uso não muda quando entra uma regra nova; muda a lista em `composicao.py`.

Se sobrar tempo, mostrar `tests/test_arquitetura.py`: um teste impede o domínio de importar FastAPI.

## 4. Demonstração — Felipe Freires da Costa, cerca de 3 minutos

No Swagger, os exemplos de `POST /consultas` já trazem Maria e a Dra. Ana. Trocar a data para um dia futuro, horário `14:00:00`.

| Passo | Ação | Resultado esperado |
| --- | --- | --- |
| 1 | `GET /saude` | `status: ok` |
| 2 | `GET /medicos` | Ana e Bruno |
| 3 | `POST /consultas` Maria com Ana, amanhã 14:00 | 201, `agendada`, fim 14:30 |
| 4 | Repetir João com Ana no mesmo horário | 409, médico ocupado |
| 5 | João com Bruno no mesmo horário | 201, outro médico pode |
| 6 | `POST /consultas/{id}/cancelar` na consulta da Maria | 200, `cancelada` |
| 7 | Marcar de novo Maria com Ana às 14:00 | 201, o horário voltou |
| 8 | `POST .../concluir` nessa consulta | 200, `concluida` |
| 9 | `POST .../cancelar` na mesma | 409, transição inválida |

Identificadores da semente, se o exemplo do Swagger não for usado:

- Maria `11111111-1111-1111-1111-111111111111`
- João `11111111-1111-1111-1111-111111111112`
- Ana `22222222-2222-2222-2222-222222222221`
- Bruno `22222222-2222-2222-2222-222222222222`

Ensaio sem plateia: `scripts/demonstrar.py` executa essa história e imprime o HTTP de cada passo.

Opcional, se pedirem persistência: abrir `data/banco.json` e mostrar a consulta gravada.

## Perguntas previsíveis

**Por que não há PostgreSQL?**  
Porque o MVP precisa rodar na sala sem instalar servidor. O caso de uso fala com `RepositorioDeConsultas`. O arquivo é um detalhe da infraestrutura.

**A rota é o Controller do GRASP?**  
Não. A rota traduz HTTP. O controller do caso de uso é a classe em `app/aplicacao`, por exemplo `AgendarConsulta`.

**Isso é Factory Method?**  
Não. `FabricaDeConsulta` é uma fábrica simples, ligada ao Creator. Os padrões GoF do trabalho são State, Strategy e Composite.

**Onde está cada SOLID?**  
Responsabilidade única nas classes pequenas de política e de caso de uso. Aberto/fechado na lista de políticas. Liskov nos estados e nas políticas, que se substituem. Segregação nos três repositórios. Inversão em `composicao.py`, único lugar que vê a classe concreta do JSON.

**E se duas atendentes marcarem o mesmo horário juntas?**  
Com um processo, a trava do arquivo serializa a gravação, mas a conferência e a gravação não estão na mesma transação. Para o MVP isso basta. A correção definitiva é uma transação no repositório, sem mudar `AgendarConsulta`.

**Como testaram?**  
`pytest` cobre regra de domínio, o fluxo HTTP da demonstração e a fronteira de importação das camadas. O comando está no README.

**O que ficou de fora?**  
Autenticação, prontuário, pagamento e interface gráfica. O recorte deixa o risco principal do consultório coberto: horário duplicado e status da consulta.
