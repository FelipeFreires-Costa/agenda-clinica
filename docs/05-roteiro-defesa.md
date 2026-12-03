# Roteiro falado da defesa

Tempo total: cerca de 10 minutos. Leiam em voz alta uma vez em casa. Na sala, usem este arquivo como cola: a frase em destaque é o que se diz, e o que está entre colchetes é o que se faz na tela.

Equipe na frente:

- Felipe Freires da Costa, matrícula 2023010627: abre, explica o problema e demonstra a API.
- Gabriel da Silva Lopes, matrícula 2022010469: explica os diagramas, as camadas e o código.

## Antes de chamar a banca

Os dois fazem isso juntos, com a sala ainda vazia.

1. Na pasta do trabalho, apaguem `data/banco.json` se o arquivo existir.
2. Subam a API:

```powershell
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

3. Abram http://127.0.0.1:8000/docs e deixem essa aba pronta.
4. Abram `docs/diagramas.html` em outra aba. Se a página estiver sem internet, usem `docs/02-modelagem-uml.md`.
5. No editor, deixem abertos, nesta ordem: `app/dominio/consulta.py`, `app/dominio/politica_agenda.py`, `app/aplicacao/casos_de_uso.py` e `app/composicao.py`.
6. Aumentem a letra do editor e do navegador.

A data da demonstração neste roteiro é **10/12/2026 às 14:00**. Se esse dia já tiver passado no dia da defesa, troquem só a data e mantenham `T14:00:00`.

## 1. Felipe — problema e requisitos (cerca de 2 minutos)

Felipe fala olhando para a banca. A tela pode ficar no Swagger, sem clicar ainda.

> Bom dia. Nós somos Felipe Freires da Costa e Gabriel da Silva Lopes, de Análise e Projeto de Sistemas II.
>
> O problema é a agenda de um consultório pequeno. Ela ainda fica no caderno ou na mensagem. Aí dois pacientes caem no mesmo horário e, no fim do dia, ninguém sabe o que foi cancelado e o que já foi atendido.
>
> O nosso MVP é a API dessa atendente. Ela cadastra o paciente, cadastra o médico, agenda a consulta, olha a agenda, cancela e conclui. A consulta dura 30 minutos, começa na hora cheia ou na meia hora, e o horário precisa ser futuro. Médico e paciente não podem ficar com horários cruzados, e cada médico tem no máximo 8 consultas no mesmo dia. Quando a consulta é cancelada ou concluída, aquele horário volta a ficar livre.
>
> Login, prontuário, pagamento e tela ficaram de fora. O trabalho pede a API funcionando, então o recorte foi a agenda.
>
> Eu falo do problema. O Gabriel mostra o modelo e o código. No final eu demonstro os endpoints.

Felipe passa a vez:

> Gabriel, fica com os diagramas.

## 2. Gabriel — diagramas (cerca de 2 minutos)

Gabriel abre `docs/diagramas.html` e desce na ordem: casos de uso, modelo, classes, sequência de cancelar.

> A atendente é a única usuária do MVP. Os casos de uso dela são cadastrar paciente, cadastrar médico, agendar, consultar a agenda, cancelar e concluir. Paciente e médico existem no sistema, mas não entram com usuário.

[Mostra o modelo simples.]

> Um paciente agenda várias consultas. Um médico atende várias. No código, a consulta guarda o identificador dos dois. Quem confirma que eles existem é o caso de uso AgendarConsulta.

[Mostra o diagrama de classes.]

> Aqui estão os padrões. EstadoConsulta tem três estados: agendada, cancelada e concluída. PoliticaDeAgenda é a Strategy: uma regra de sobreposição do médico, uma do paciente e o limite de 8 por dia. PoliticasCombinadas junta as três. Para o caso de uso, isso é uma política só. Esse é o Composite.
>
> AgendarConsulta depende da política e do repositório abstrato. A classe que grava o JSON não aparece aqui, porque ela fica na infraestrutura.

[Mostra a sequência de cancelar.]

> No cancelamento, a rota chama CancelarConsulta. O caso de uso chama consulta.cancelar(). Quem decide se pode é o estado atual. Se já estiver concluída, o estado recusa e a API responde 409. O caso de uso não ganha um if novo.

Gabriel passa para o código:

> Agora eu mostro isso nos arquivos.

## 3. Gabriel — código, SOLID e padrões (cerca de 3 minutos)

Abre os arquivos nesta ordem e aponta a função, sem ler o arquivo inteiro.

[Abre `app/dominio/consulta.py`. Aponte `EstadoAgendada` e `EstadoConcluida`.]

> Este é o State. EstadoAgendada aceita cancelar e concluir, e troca o estado. EstadoConcluida recusa o cancelamento com a mensagem "Não é possível cancelar uma consulta concluída". A consulta só repassa a chamada para o estado que ela tem agora.

[Abre `app/dominio/politica_agenda.py`. Aponte `PoliticaSemSobreposicao` e `PoliticasCombinadas`.]

> Esta é a Strategy. Cada classe valida uma regra. PoliticasCombinadas percorre a lista e se comporta como uma política só. O caso de uso chama validar e não conhece as três regras por dentro.

[Abre `app/aplicacao/casos_de_uso.py`, método `AgendarConsulta.executar`.]

> Este é o controller do GRASP. Ele confirma paciente e médico, pede a consulta para a fábrica, valida a política e só então salva. A rota do FastAPI fica em outro arquivo: ela traduz o HTTP. Ela não é o controller do caso de uso.

[Abre `app/composicao.py`, a lista dentro de `PoliticasCombinadas`.]

> E aqui está a inversão de dependência. Este é o único lugar que conhece o arquivo JSON e a lista concreta de regras. Se entrar uma regra nova, ela entra nesta lista. AgendarConsulta permanece igual. Isso é o aberto/fechado.
>
> Os outros SOLID estão no mesmo desenho. Cada classe tem uma responsabilidade. Estados e políticas se substituem, então vale Liskov. São três repositórios pequenos, então a interface de cancelar não enxerga método de paciente.

Gabriel devolve a vez:

> Felipe, pode demonstrar a API.

## 4. Felipe — demonstração (cerca de 3 minutos)

Felipe volta para http://127.0.0.1:8000/docs. Fala uma frase, clica, espera a resposta, segue.

> A API já está no ar. O Swagger é a documentação viva dos endpoints. Os pacientes Maria e João e os médicos Ana e Bruno já vêm gravados.

[Abre GET /saude, Execute.]

> Saúde responde ok. O processo está de pé.

[Abre GET /medicos, Execute.]

> Aqui estão a Ana, clínico geral, e o Bruno, cardiologia.

[Abre POST /consultas. Cole este JSON. Se a data 10/12/2026 já passou, mude o dia.]

```json
{
  "paciente_id": "11111111-1111-1111-1111-111111111111",
  "medico_id": "22222222-2222-2222-2222-222222222221",
  "inicio": "2026-12-10T14:00:00"
}
```

> Marco a Maria com a Ana às 14:00. A resposta é 201, status agendada, e o fim fica 14:30. A duração de 30 minutos já veio da fábrica.

[Copie o `id` dessa resposta. Abra POST /consultas de novo e troque só o paciente para o João.]

```json
{
  "paciente_id": "11111111-1111-1111-1111-111111111112",
  "medico_id": "22222222-2222-2222-2222-222222222221",
  "inicio": "2026-12-10T14:00:00"
}
```

> O João com a Ana, no mesmo horário, volta 409. A mensagem diz que o médico já possui consulta nesse horário.

[Troque o médico para o Bruno e mantenha o João.]

```json
{
  "paciente_id": "11111111-1111-1111-1111-111111111112",
  "medico_id": "22222222-2222-2222-2222-222222222222",
  "inicio": "2026-12-10T14:00:00"
}
```

> O mesmo horário com o Bruno passa, porque é outro médico.

[Abra POST /consultas/{consulta_id}/cancelar. No id, cole o id da primeira consulta, a da Maria. Execute.]

> Cancelo a consulta da Maria. O status vai para cancelada. O horário dela deixa de ocupar a agenda.

[Volte ao POST /consultas e repita Maria com Ana às 14:00, o primeiro JSON.]

> Por isso eu consigo marcar de novo. O horário voltou.

[Copie o id novo. Abra POST /consultas/{consulta_id}/concluir e execute.]

> Concluo essa consulta. Status concluída.

[No mesmo id, abra POST /consultas/{consulta_id}/cancelar e execute.]

> Cancelar agora responde 409. O código é transicao_invalida. É o State que o Gabriel mostrou: consulta concluída não cancela.

Felipe fecha:

> É isso. A agenda impede o horário duplicado e guarda o que foi cancelado ou concluído. Podemos ir às perguntas.

## Se algo quebrar na hora

| O que aconteceu | O que fazer | O que dizer |
| --- | --- | --- |
| 409 logo no primeiro agendamento | A data já foi usada no ensaio. Troque para 15:00 ou 16:00 no mesmo dia. | "Esse horário já está ocupado do ensaio. Sigo para o próximo livre." |
| A API não abre | No terminal da pasta, suba o uvicorn de novo. | "Vou subir o processo de novo." |
| O diagrama não desenha | Fale a explicação da parte 2 sem a figura. Os nomes estão neste roteiro. | Continua a fala normal. |
| Esqueceu um id | GET /pacientes e GET /medicos devolvem os quatro. | "Busco o identificador na listagem." |

Para zerar a agenda no meio da defesa: pare a API, apague `data/banco.json`, suba de novo. Maria, João, Ana e Bruno voltam sozinhos.

## Perguntas — quem responde

Felipe responde sobre o problema, a regra de negócio e o que a tela acabou de mostrar. Gabriel responde sobre padrão, SOLID, camada e código. Se a pergunta cair no meio, um completa o outro com uma frase.

**Por que não tem tela?** Felipe.  
A disciplina pede o MVP da API e a demonstração dos endpoints. A tela ficaria na frente da regra. O Swagger é o cliente desta entrega.

**O que ficou de fora?** Felipe.  
Login, prontuário, pagamento e encaixe. O risco que o consultório tem hoje é o horário duplicado, e a API cobre esse risco.

**Por que arquivo JSON e não PostgreSQL?** Gabriel.  
Para a defesa rodar sem instalar banco. O caso de uso só conhece RepositorioDeConsultas. Trocar o arquivo por um banco muda a infraestrutura e a montagem em composicao.py.

**A rota é o Controller do GRASP?** Gabriel.  
A rota traduz HTTP. O controller do caso de uso é AgendarConsulta, em app/aplicacao.

**Quais padrões GoF vocês usaram?** Gabriel.  
State na consulta, Strategy nas regras da agenda e Composite em PoliticasCombinadas. FabricaDeConsulta é uma fábrica simples, do Creator, para criar a consulta já válida.

**Onde está cada SOLID?** Gabriel.  
Uma responsabilidade por classe. Regra nova entra na lista, sem editar o caso de uso. Estados e políticas se substituem. Três repositórios separados. A classe concreta do JSON só aparece em composicao.py.

**E se duas atendentes marcarem juntas o mesmo horário?** Gabriel.  
Neste MVP há um processo. A trava do arquivo organiza a gravação, e a conferência completa ficaria numa transação do repositório. AgendarConsulta continuaria igual.

**Como testaram?** Felipe começa, Gabriel completa se pedirem o arquivo.  
O pytest cobre as regras, o fluxo que acabamos de mostrar e um teste que impede o domínio de importar o FastAPI. O comando está no README.

**Por que 30 minutos e hora cheia?** Felipe.  
Para o MVP ser demonstrável e a agenda ficar previsível. A sobreposição compara o intervalo, então a regra continua valendo se a duração mudar depois.
