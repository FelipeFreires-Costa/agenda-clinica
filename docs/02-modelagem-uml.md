# Modelagem UML

Há três visões: o caso de uso do problema, o diagrama de classes do código e a sequência de agendar e de cancelar. Os nomes das classes são os mesmos do pacote `app`.

## Casos de uso

A atendente é o único ator. Agendar consulta inclui, na prática, conferir se paciente e médico existem e aplicar as regras da agenda. Isso aparece no diagrama de sequência, para o caso de uso não ficar com setas `include` demais.

```mermaid
flowchart LR
  atendente((Atendente))
  atendente --> uc1([Cadastrar paciente])
  atendente --> uc2([Cadastrar médico])
  atendente --> uc3([Agendar consulta])
  atendente --> uc4([Consultar agenda])
  atendente --> uc5([Cancelar consulta])
  atendente --> uc6([Concluir consulta])
```

## Modelo do problema

No domínio, um paciente e um médico se relacionam com várias consultas. No código a consulta guarda o identificador, não o objeto inteiro. Quem garante que os dois existem é o caso de uso `AgendarConsulta`.

```mermaid
classDiagram
  class Paciente {
    nome
    cpf
    telefone
  }
  class Medico {
    nome
    especialidade
    crm
  }
  class Consulta {
    inicio
    fim
    status
  }
  Paciente "1" --> "*" Consulta : agenda
  Medico "1" --> "*" Consulta : atende
```

## Diagrama de classes do projeto

Esta é a visão que liga o modelo aos padrões. `EstadoConsulta` é o State. `PoliticaDeAgenda` é a Strategy. `PoliticasCombinadas` é o Composite: o caso de uso enxerga várias regras como uma política só.

```mermaid
classDiagram
  class Cpf
  class Crm
  class Paciente
  class Medico
  class Consulta {
    +cancelar()
    +concluir()
    +sobrepoe(outra) bool
  }
  class EstadoConsulta {
    <<abstract>>
    +cancelar(consulta)
    +concluir(consulta)
  }
  class EstadoAgendada
  class EstadoCancelada
  class EstadoConcluida
  class PoliticaDeAgenda {
    <<abstract>>
    +validar(nova, existentes)
  }
  class PoliticaSemSobreposicao
  class PoliticaLimiteDiario
  class PoliticasCombinadas
  class FabricaDeConsulta {
    +criar(paciente, medico, inicio) Consulta
  }
  class AgendarConsulta {
    +executar(paciente, medico, inicio) Consulta
  }
  class RepositorioDeConsultas {
    <<abstract>>
  }

  Paciente --> Cpf
  Medico --> Crm
  Consulta --> EstadoConsulta
  EstadoConsulta <|-- EstadoAgendada
  EstadoConsulta <|-- EstadoCancelada
  EstadoConsulta <|-- EstadoConcluida
  PoliticaDeAgenda <|-- PoliticaSemSobreposicao
  PoliticaDeAgenda <|-- PoliticaLimiteDiario
  PoliticaDeAgenda <|-- PoliticasCombinadas
  PoliticasCombinadas o-- PoliticaDeAgenda
  FabricaDeConsulta ..> Consulta : cria
  AgendarConsulta --> FabricaDeConsulta
  AgendarConsulta --> PoliticaDeAgenda
  AgendarConsulta --> RepositorioDeConsultas
  RepositorioDeConsultas ..> Consulta
```

`RepositorioDePacientes` e `RepositorioDeMedicos` seguem o mesmo desenho: abstração no domínio, implementação JSON na infraestrutura. Ficaram de fora deste quadro para ele caber na defesa.

## Sequência: agendar consulta

```mermaid
sequenceDiagram
  actor Atendente
  participant Rota
  participant Caso as AgendarConsulta
  participant Fabrica as FabricaDeConsulta
  participant Politica as PoliticaDeAgenda
  participant Repo as RepositorioDeConsultas

  Atendente->>Rota: POST /consultas
  Rota->>Caso: executar(paciente, medico, inicio)
  Caso->>Caso: confirma que paciente e médico existem
  Caso->>Fabrica: criar(...)
  Fabrica-->>Caso: Consulta agendada
  Caso->>Repo: listar()
  Caso->>Politica: validar(nova, existentes)
  alt horário livre
    Politica-->>Caso: ok
    Caso->>Repo: salvar(consulta)
    Rota-->>Atendente: 201
  else conflito ou horário inválido
    Politica-->>Caso: erro de negócio
    Rota-->>Atendente: 409 ou 422
  end
```

Horário no passado e minuto fora da grade falham dentro da fábrica, antes da política. O `alt` da figura concentra a resposta de erro para a leitura ficar curta.

## Sequência: cancelar consulta

Aqui o State aparece na chamada. A consulta não decide sozinha com `if status == agendada`. Ela entrega a decisão ao objeto de estado.

```mermaid
sequenceDiagram
  actor Atendente
  participant Rota
  participant Caso as CancelarConsulta
  participant Repo as RepositorioDeConsultas
  participant Consulta
  participant Estado as EstadoAgendada

  Atendente->>Rota: POST /consultas/{id}/cancelar
  Rota->>Caso: executar(id)
  Caso->>Repo: buscar_por_id(id)
  Repo-->>Caso: Consulta
  Caso->>Consulta: cancelar()
  Consulta->>Estado: cancelar(consulta)
  Estado->>Consulta: definir_estado(Cancelada)
  Caso->>Repo: salvar(consulta)
  Rota-->>Atendente: 200
```

Se o estado já for `EstadoConcluida` ou `EstadoCancelada`, a mesma chamada `cancelar()` levanta `TransicaoInvalida` e a rota responde 409. O caso de uso não ganha um `if` novo.
