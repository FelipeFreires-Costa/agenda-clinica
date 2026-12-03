# Arquitetura e padrões

A API segue camadas no sentido da Clean Architecture: a regra de negócio fica no centro e o detalhe técnico fica na borda. Há noção de DDD no que importa para o MVP: entidade, objeto de valor, invariante e a linguagem da clínica (agendar, cancelar, concluir, agenda).

## Camadas

```mermaid
flowchart TB
  cliente[Swagger ou outro cliente HTTP]
  subgraph interfaceHttp [Interface]
    rotas[Rotas e esquemas JSON]
  end
  subgraph aplicacaoCamada [Aplicação]
    casos[Casos de uso]
  end
  subgraph dominioCamada [Domínio]
    regras[Entidades, State e Strategy]
    portas[Repositórios abstratos]
  end
  subgraph infraCamada [Infraestrutura]
    arquivo[Banco JSON]
  end
  cliente --> rotas --> casos --> regras
  casos --> portas
  arquivo -. implementa .-> portas
```

| Pasta | Responsabilidade | Não faz |
| --- | --- | --- |
| `app/dominio` | CPF, CRM, consulta, estados, políticas, contratos dos repositórios | HTTP, JSON, FastAPI |
| `app/aplicacao` | Um caso de uso por classe | HTTP e arquivo |
| `app/infraestrutura` | Grava e lê `data/banco.json` | Decidir se o horário pode ser marcado |
| `app/interface` | Traduz pedido HTTP e erro de negócio em status | Regra da clínica |
| `app/composicao.py` | Liga interface abstrata à classe concreta | Regra da clínica |

O teste `tests/test_arquitetura.py` lê os `import` do domínio e da aplicação e falha se essas pastas passarem a depender de FastAPI, Pydantic ou das outras camadas.

## Por que arquivo JSON

Na sala de aula a API precisa subir sem instalar PostgreSQL. O arquivo `data/banco.json` abre no bloco de notas: depois de um `POST /consultas` dá para mostrar o registro gravado, com acentos preservados.

A troca por um banco de verdade fica na infraestrutura. `AgendarConsulta` depende de `RepositorioDeConsultas`, que é uma classe abstrata. Uma implementação nova entra em `composicao.py` e os casos de uso permanecem.

Limitação conhecida: a trava do arquivo protege um único processo. Duas instâncias da API gravando o mesmo arquivo podem se atropelar. No MVP há um processo. Uma transação de banco entraria no mesmo ponto, o repositório, sem mudar a regra.

## SOLID

**Responsabilidade única.** `PoliticaLimiteDiario` só conta o teto do dia. `CancelarConsulta` só cancela. A rota só traduz HTTP. O mapeador só converte entidade em dicionário.

**Aberto/fechado.** Uma regra nova de agenda é outra classe de `PoliticaDeAgenda`, acrescentada na lista de `composicao.py`. `AgendarConsulta.executar` não muda. Incluir um quarto status de consulta pede uma classe de estado nova e uma linha no mapa `estado_pelo_nome`: o ponto de criação fica concentrado, em vez de espalhar `if` pela API.

**Substituição de Liskov.** Qualquer `PoliticaDeAgenda` pode ocupar o lugar da política combinada. Qualquer estado concreto responde a `cancelar` e `concluir`; os que não permitem a transição respondem com erro, não com um método ausente.

**Segregação de interface.** São três repositórios. O caso de uso de cancelar recebe só `RepositorioDeConsultas`. Ele não enxerga método de paciente.

**Inversão de dependência.** O caso de uso pede `RepositorioDeConsultas` e `PoliticaDeAgenda`. Quem instancia `RepositorioDeConsultasJson` e `PoliticasCombinadas` é `composicao.py`.

## Padrões GoF usados

Os três padrões abaixo estão no código porque o problema pede variação. Não há padrão decorativo.

**State** em `app/dominio/consulta.py`. O comportamento de cancelar e concluir depende do status. Cada status é um objeto (`EstadoAgendada`, `EstadoCancelada`, `EstadoConcluida`). A consulta delega. Consulta cancelada ou concluída também deixa de ocupar horário, e as políticas leem `ocupa_horario` em vez de comparar string.

**Strategy** em `app/dominio/politica_agenda.py`. Sobreposição do médico, sobreposição do paciente e limite diário são políticas intercambiáveis. `AgendarConsulta` chama `politica.validar` e não conhece as três regras.

**Composite** na mesma pasta. `PoliticasCombinadas` implementa `PoliticaDeAgenda` e guarda uma lista de políticas. Para o caso de uso, o conjunto é uma política só.

`FabricaDeConsulta` e `estado_pelo_nome` são fábricas simples: a primeira cria a consulta já válida; a segunda recria o objeto de estado quando o JSON é lido. Isso é Creator (GRASP), não o Factory Method do GoF, que exigiria subclasses trocando o produto criado. Na defesa, o nome certo é fábrica simples.

## GRASP

| Princípio | Onde está |
| --- | --- |
| Information Expert | `Consulta.sobrepoe`, validação de `Cpf` e `Crm`, transição dentro do estado |
| Creator | `FabricaDeConsulta` cria a consulta porque conhece duração, grade e estado inicial. Os casos de uso criam paciente e médico |
| Controller | Cada classe em `app/aplicacao/casos_de_uso.py`. A rota FastAPI é adaptador HTTP, não o controller do GRASP |
| Baixo acoplamento | Casos de uso dependem de abstrações |
| Alta coesão | Cada política verifica uma regra |
| Polimorfismo | Estados e políticas |
| Pure Fabrication | Repositórios, mapeadores e `BancoJson`: não existem na clínica, existem para o software ficar coeso |
| Indirection | Rota → caso de uso → repositório. Também a política combinada entre o caso de uso e as regras |
| Protected Variations | Trocar o JSON ou incluir política sem editar os casos de uso |

## Erros

O domínio levanta `ErroDeDominio` com um `codigo`. A interface escolhe o HTTP em `app/interface/erros_http.py`. Status HTTP não aparece nas entidades.

| Código | HTTP | Situação |
| --- | --- | --- |
| `dados_invalidos` | 400 ou 422 | CPF, CRM, nome, corpo malformado. Corpo inválido do FastAPI também usa 422 |
| `nao_encontrado` | 404 | Id inexistente |
| `conflito` | 409 | CPF ou CRM repetido, horário sobreposto, limite do dia |
| `transicao_invalida` | 409 | Cancelar ou concluir no status errado |
| `regra_de_negocio` | 422 | Horário passado ou fora da grade |

## Testes

`tests/test_dominio.py` cobre CPF, grade de horário, sobreposição, limite, cancelamento que libera a vaga e transições ilegais.

`tests/test_api.py` percorre o fluxo que será mostrado na defesa: conflito de médico, conflito de paciente, outro médico no mesmo horário, cancelar, remarcar, concluir e o teto de 8 consultas.

`tests/test_arquitetura.py` protege a direção das dependências.
