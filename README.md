# Training Plataform

Projeto da disciplina de Métodos de Projetos de Software. O produto pretende reunir o acompanhamento de treinos e, em etapas futuras, usar um agente de IA para ajudar o aluno a ajustar seus treinos. A Sprint 3 entrega CRUD de planos de treino vinculados a usuários, fachada única com Singleton/Facade e contagem de entidades, preservando cadastro de usuários e armazenamento em RAM ou SQLite. A Sprint 4 acrescenta eventos de acesso e relatório HTML/PDF. A Sprint 5 desfaz a última atualização de um treino: a fachada encaminha cada operação por Command e o estado anterior fica em um Memento. A tag desta entrega é `v0.4.0`. Os tipos de usuário são aluno (`student`) e administrador (`admin`). O treinador será um agente de IA em uma etapa futura.

## Equipe

| Integrante | Matrícula | GitHub |
| --- | --- | --- |
| Artur Coelho Batista Guedes Pereira | 20240007863 | [@arturpereira12](https://github.com/arturpereira12) |
| Davi de Oliveira Gurgel | 20240007881 | [@Davi-Gurgel](https://github.com/Davi-Gurgel) |
| Luigi Emanuel Martins Schmitt | 20240008047 | [@luigischmitt](https://github.com/luigischmitt) |
| Miguel de Queiroz Fernandes Soares | 20240008109 | [@Miguelqfs](https://github.com/Miguelqfs) |
| Rafael Torres Nobrega Gomes | 20240097646 | [@rafaeltorresng](https://github.com/rafaeltorresng) |

## Documentação de requisitos

- [Visão e descrição geral](docs/01-visao.md)
- [Glossário](docs/02-glossario.md)
- [Elicitação e evidências](docs/03-elicitacao.md)
- [Requisitos funcionais de usuários](openspec/specs/usuarios/spec.md)
- [Requisitos de treinos](openspec/specs/treinos/spec.md) e [fachada](openspec/specs/fachada/spec.md)
- [Interface proposta](docs/06-interface/README.md) e [arquitetura](docs/07-arquitetura/README.md)
- [Requisitos não funcionais](openspec/specs/rnf/)
- [Casos de uso](docs/04-casos-de-uso/README.md), [análise](docs/05-analise.md) e [projeto](docs/08-projeto.md)

## Executar a API

O projeto requer Python 3.12 e usa `pip` para instalar as dependências.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`. Use `POST /users/` para cadastrar e `GET /users/` para listar. Exemplo de cadastro:

```json
{"username": "maria", "email": "maria@example.com", "role": "student", "password": "Abcdef12"}
```

O campo `role` é opcional e assume `student`. Em RAM, os usuários e treinos são perdidos quando a API reinicia. Ainda não há autenticação ou autorização; a API deve ser usada somente como protótipo local.

## Verificar

Instale as ferramentas de desenvolvimento para executar os mesmos checks do CI:

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

O [Ruff](https://docs.astral.sh/ruff/configuration/) verifica erros comuns,
imports, práticas de Python e compatibilidade com Python 3.12. A configuração
fica em `ruff.toml`. Para formatar e aplicar correções automáticas:

```bash
python -m ruff check --fix .
python -m ruff format .
```

As regras da sprint estão em [docs/specs/usuarios.md](docs/specs/usuarios.md), os diagramas em [docs/diagramas/](docs/diagramas/), a estrutura planejada em [docs/arquitetura.md](docs/arquitetura.md) e a decisão da primeira sprint em [docs/adr/0001-usuarios-em-memoria.md](docs/adr/0001-usuarios-em-memoria.md).

## Regras de usuários preservadas da Sprint 2

`username` representa o login: de 1 a 12 caracteres após remover espaços externos,
sem números (incluindo números Unicode). A senha é obrigatória e segue a
[política padrão do AWS IAM](https://docs.aws.amazon.com/pt_br/IAM/latest/UserGuide/id_credentials_passwords_account-policy.html):
8 a 128 caracteres, pelo menos três categorias entre `A-Z`, `a-z`, `0-9` e os
símbolos `!@#$%^&*()_+-=[]{}|'`. Não pode ser igual ao login ou e-mail normalizados.
A senha não é aparada, não expira e nunca aparece nas respostas. Somente um hash
PBKDF2-HMAC-SHA256 com salt aleatório e 600.000 iterações é armazenado.

A escolha de persistência acontece ao iniciar o processo. O padrão é `memory`.
Para manter os dados após reiniciar, use SQLite (biblioteca padrão, sem servidor):

```bash
USER_STORAGE=sqlite USER_DATABASE=users.sqlite3 python -m uvicorn app.main:app
```

O diretório do banco deve existir. SQLite mantém IDs e unicidade também entre
processos. `USER_STORAGE` inválido ou banco inacessível/corrompido interrompem a
inicialização; falhas de leitura ou escrita durante requisições retornam `503`
com mensagem genérica. Uma gravação malsucedida é revertida pela transação.
Entradas inválidas retornam `422` e duplicidades retornam `409`.

O cadastro agora exige `password`, alterando o contrato anterior. A decisão e
as suposições estão no [ADR 0003](docs/adr/0003-validacao-persistencia.md).


## Sprint 3

Treino é um plano com nome e descrição ligado a um usuário existente. Não há
exercícios, execução ou histórico. Nome: 1–100 caracteres; descrição: até 1.000;
espaços externos são removidos. Nomes repetidos são permitidos. O ID do usuário
é inteiro JSON positivo; campos desconhecidos são recusados.

Depois de cadastrar o usuário, envie:

```json
{"user_id": 1, "name": "Peito", "description": "supino"}
```

| Operação | Endpoint | Sucesso | Erros |
| --- | --- | --- | --- |
| Cadastrar treino | POST /workouts/ | 201 | 422, 404 usuário, 503 |
| Listar treinos | GET /workouts/ | 200, lista em ordem de ID | 503 |
| Consultar treino | GET /workouts/{id} | 200 | 422, 404, 503 |
| Atualizar treino | PUT /workouts/{id} | 200 | 422, 404, 503 |
| Excluir treino | DELETE /workouts/{id} | 204 sem corpo | 422, 404, 503 |
| Contar entidades | GET /statistics/entities | 200, `{"total": N}` | 503 |

PUT aceita somente `name` e `description`; omitir descrição grava `""`.
`id` e `user_id` no corpo são recusados mesmo sem mudança de valor. Exclusão
repetida retorna 404. IDs confirmados de treinos não são reutilizados depois de
exclusão. SQLite preserva usuários e treinos no mesmo arquivo já configurado,
inclusive ao iniciar com um banco da Sprint 2.

`FacadeSingletonController.get_instance().count_entities(context)` retorna um
inteiro: usuários dos dois papéis + treinos. A fachada é única por processo e
não guarda dados. Cada aplicação tem seu contexto; RAM e arquivos diferentes
são independentes, enquanto o mesmo SQLite compartilha registros confirmados.
Decisões: [ADR 0005](docs/adr/0005-treinos-fachada.md).

## Sprint 4

A change arquivada [relatorio-de-acessos](openspec/changes/archive/2026-11-17-relatorio-de-acessos/proposal.md) acrescenta
eventos nas operações bem-sucedidas de treino (criar, consultar individual, atualizar,
excluir) e relatório por período. Persistência de eventos, Factory e Unit of Work já
estão implementados ([ADR 0006](docs/adr/0006-repository-factory.md)). O serviço de
treinos registra eventos e usa o Adapter de log após o commit
([ADR 0007](docs/adr/0007-adapter-log-eventos.md)). O Template Method gera relatórios
HTML/PDF pela fachada e API ([ADR 0008](docs/adr/0008-relatorio-template-method.md));
os guias estão em [docs/sprint4/](docs/sprint4/README.md).

| Operação | Endpoint | Situação |
| --- | --- | --- |
| Evento após UC03, UC04, UC05 e UC07 | criar, consultar por ID, atualizar e excluir em `/workouts/` | implementado; listagens sem evento |
| Relatório HTML/PDF | `GET /statistics/accesses?start=&end=&format=html\|pdf` | implementado; agregação única nos dois formatos |
| Contar entidades | `GET /statistics/entities` | implementado (sem eventos) |

Parâmetros de período: RFC 3339 com fuso explícito; intervalo semiaberto `[start, end)`.
A consulta do relatório não registra evento. Detalhes: [UC09](docs/04-casos-de-uso/UC09-gerar-relatorio-acessos.md).

O relatório mostra período UTC, total e contagens por proprietário e operação.
Sem eventos, retorna 200 com total zero. Parâmetros ausentes ou inválidos retornam
422; falha de leitura/geração retorna 503 com mensagem genérica. O identificador
do proprietário não representa um cliente autenticado.

Com a API local iniciada, gerar PDF do dia 11/11/2026 no fuso de São Paulo:

```bash
curl --get 'http://127.0.0.1:8000/statistics/accesses' \
  --data-urlencode 'start=2026-11-11T00:00:00-03:00' \
  --data-urlencode 'end=2026-11-12T00:00:00-03:00' \
  --data-urlencode 'format=pdf' \
  --output /tmp/relatorio-acessos.pdf
```

Para HTML, usar `format=html` e salvar com extensão `.html`. ReportLab gera PDF
em memória, sem navegador ou conversor externo; as fontes são incorporadas.
`pypdf` é dependência apenas de testes para conferir conteúdo e paginação.

## Sprint 5

A change arquivada [desfazer-atualizacao](openspec/changes/archive/2026-11-25-desfazer-atualizacao/proposal.md) restaura nome e descrição anteriores à última
atualização bem-sucedida de um treino. Há no máximo um estado anterior por
treino. Desfazer consome esse estado; um novo `PUT` bem-sucedido cria outra
chance de desfazer. Não há refazer, nem desfazer de cadastro ou de exclusão.
A fachada continua única por processo e sem dados: `undo_workout` cria
`UndoWorkoutCommand` e chama `execute` com o contexto da requisição
([ADR 0009](docs/adr/0009-fachada-command.md)). O Memento vive no mesmo
armazenamento do treino ([ADR 0010](docs/adr/0010-persistencia-memento.md)).
O contrato HTTP está no [ADR 0011](docs/adr/0011-contrato-desfazer-treino.md).

| Operação | Endpoint | Sucesso | Erros |
| --- | --- | --- | --- |
| Desfazer última atualização | POST /workouts/{id}/undo | 200, treino restaurado | 409 sem histórico, 404 ausente, 422 ID, 503 |

O corpo não é enviado. A resposta de sucesso tem os mesmos quatro campos de
uma consulta: `id`, `user_id`, `name` e `description`. Identificador e
proprietário não mudam. Treino recém-criado, ou já desfeito sem um `PUT`
posterior, responde 409 com `Nenhuma atualização disponível para desfazer`.
Excluir o treino apaga o Memento; desfazer esse ID responde 404.

Um `PUT` válido grava o estado anterior mesmo quando os textos repetem os
atuais. Um `PUT` inválido não mexe no Memento. Treino, Memento e evento `undo`
entram na mesma transação. O relatório HTML/PDF passa a contar cinco operações,
incluindo `undo` com zero quando não houve desfazer. RAM perde o estado
anterior ao reiniciar; SQLite o mantém no arquivo configurado, inclusive em
bancos criados antes desta sprint, que começam sem Memento.

Detalhe do fluxo: [UC10](docs/04-casos-de-uso/UC10-desfazer-atualizacao.md).
Participantes e diagrama: [projeto](docs/08-projeto.md).

## Entrega final: padrões de projeto

O projeto implementa 11 padrões: Singleton, Facade, Command, Memento,
Repository, Abstract Factory, Adapter, Template Method e, na entrega final,
Strategy (política de senha do IAM trocável), Observer (publicação dos eventos
de acesso confirmados) e Decorator (isolamento de falhas de cada observador).
Nenhum contrato HTTP mudou. A tabela com cor, classes participantes e objetivo
de cada padrão está no [projeto](docs/08-projeto.md#padrões-implementados), o
diagrama colorido em [docs/diagramas/](docs/diagramas/diagrama-classes-final.png)
a decisão no [ADR 0012](docs/adr/0012-padroes-adicionais.md) e a arquitetura em
modelo C4 em [docs/07-arquitetura/](docs/07-arquitetura/README.md#modelo-c4).

### Verificar a documentação

Com Node.js 20.19 ou superior, instale as versões usadas pelo CI em um diretório
temporário (sem dependências novas para executar a API):

```bash
npm install --prefix /tmp/training-platform-docs --no-save @fission-ai/openspec@1.14.3 yaml@2.8.2
DOCS_TOOLS_DIR=/tmp/training-platform-docs/node_modules node scripts/check-docs.mjs
```

A verificação faz parsing e valida o conteúdo da configuração YAML, confere
links locais e executa `openspec validate --all`. Também exige IDs únicos,
prioridades e referências a casos de uso no formato da disciplina nas specs em
vigor. Os testes desse verificador rodam no CI e podem ser executados com
`node --test scripts/check-specs.test.mjs`. As especificações usam DEVE
em português: o OpenSpec emite avisos por esperar SHALL/MUST. Dois avisos de
texto longo já existem em RF03/NF-USA-01. Esses avisos são relatados; não se usa
`--strict` para confundi-los com falhas nem se dispensa validação por causa deles.
O script funciona também após o arquivamento da change.
