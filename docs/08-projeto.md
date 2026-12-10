# Projeto: usuários, treinos, eventos e padrões de projeto

## Pacotes e responsabilidades

| Módulo | Responsabilidade |
| --- | --- |
| `app/main.py` | Resolver armazenamento, criar a família de repositórios via fábrica e compor `ApplicationContext`. |
| `app/repositories.py` | Abstract Factory (`RepositoryFactory`), agregado `Repositories` e unidades de trabalho RAM/SQLite. |
| `app/commands.py` | Comandos imutáveis da fachada. Cada um guarda só os argumentos e delega ao serviço do contexto recebido em `execute`. |
| `app/accesses/domain.py` | Entidade `AccessEvent`, normalização UTC e intervalo semiaberto. |
| `app/accesses/ports.py`, `app/users/ports.py`, `app/workouts/ports.py` | Protocolos consumidos pelos serviços (camada de negócio). |
| `app/accesses/repository.py`, `app/users/repository.py`, `app/workouts/repository.py` | Implementações RAM/SQLite; módulos antigos reexportam os protocolos. |
| `app/dependencies.py` | Obter o contexto da aplicação que recebeu a requisição. |
| `app/routers/`, `app/schemas.py`, `app/workouts/schemas.py` | Validar o contrato HTTP e publicar somente os campos públicos. |
| `app/unit_of_work.py` | Contrato de negócio para escrita coordenada de treino, Memento e evento. |
| `app/facade.py` | Fachada única por processo. Cada método cria um comando e chama `execute` com o contexto da requisição; não guarda dados. |
| `app/users/service.py`, `app/users/credentials.py` | Regras de usuários, normalização e hash. |
| `app/users/password_policy.py` | Strategy da política de senha: `PasswordPolicy`, política padrão e personalizada do IAM. |
| `app/workouts/service.py`, `app/workouts/policy.py` | Regras e limites de treinos. No `PUT`, captura o Memento; no desfazer, consome e restaura. Evento e log após commit. |
| `app/workouts/domain.py` | `Workout` cria e restaura `WorkoutMemento`. `WorkoutUndoUnavailableError` sinaliza ausência de histórico. |
| `app/accesses/logging_adapter.py` | `LoggingAccessLogAdapter` adapta `AccessLogPort` ao `logging.Logger` da biblioteca padrão. |
| `app/accesses/publisher.py` | Observer: `AccessEventPublisher` repassa eventos confirmados aos observadores inscritos. |
| `app/accesses/fail_safe.py` | Decorator: `FailSafeAccessLog` isola a falha de cada observador. |
| `app/reports/domain.py`, `app/reports/template.py`, `app/reports/service.py` | Contratos imutáveis, agregação, Template Method e seleção de formato na camada de negócio. |
| `app/reports/renderers.py`, `app/reports/schemas.py` | Renderização HTML/ReportLab PDF e validação RFC 3339 na fronteira HTTP. |
| `app/users/factory.py` | Resolver `USER_STORAGE` / `USER_DATABASE`; preservar `create_user_repository` para testes legados. |
| `app/storage.py` | Abrir/fechar conexões SQLite, ativar FK e delimitar transações. |
| `app/error_handlers.py` | Traduzir validação (422), ausência (404), desfazer sem histórico (409) e indisponibilidade (503) sem expor dados internos. |

## Diagrama de classes de projeto

### Diagrama de classes final

![Diagrama de classes final com padrões por cor](diagramas/diagrama-classes-final.png)

[Fonte PlantUML](diagramas/diagrama-classes-final.puml). Cada classe tem a cor
do padrão de que participa, conforme a legenda e a tabela de
[padrões implementados](#padrões-implementados). Classes em dois padrões usam
as duas cores em degradê. As vistas abaixo são das sprints anteriores e
continuam válidas.

### Command e Memento

![Command e Memento](diagramas/command-memento.png)

[Fonte PlantUML](diagramas/command-memento.puml). A fachada é o invocador.
`UndoWorkoutCommand` e `UpdateWorkoutCommand` delegam ao serviço de treinos.
`Workout` cria e restaura o Memento; a unidade de trabalho entrega o
repositório que guarda um único estado anterior, em RAM ou SQLite.

### Mapa das camadas

![Diagrama de classes da Sprint 5](diagramas/diagrama-de-classes.png)

[Fonte PlantUML](diagramas/classes-analise-usuarios.puml). O nome histórico do
arquivo foi preservado. Command e Memento estão implementados conforme a tabela
abaixo e os [ADRs 0009](adr/0009-fachada-command.md),
[0010](adr/0010-persistencia-memento.md) e
[0011](adr/0011-contrato-desfazer-treino.md). Adapter e Template Method
permanecem nos [ADRs 0007](adr/0007-adapter-log-eventos.md) e
[0008](adr/0008-relatorio-template-method.md). Os contratos de treinos e fachada
da Sprint 3 permanecem nos [ADRs 0005](adr/0005-treinos-fachada.md) e
[0006](adr/0006-repository-factory.md).

### Validação e tratamento de exceções

![Exceções de usuários e treinos](diagramas/excecoes-validacao.png)

[Fonte PlantUML](diagramas/excecoes-validacao.puml). Esta visão complementar
representa as exceções de validação de usuários e treinos. O relatório responde 503
na geração e 422 no período inválido. `WorkoutService` sinaliza a primeira regra inválida;
erros de ausência são 404, desfazer sem histórico é 409
(`Nenhuma atualização disponível para desfazer`), indisponibilidade é 503 e
duplicidade de usuário continua 409.

## Padrões implementados

São 11 padrões: os oito exigidos nas sprints e os três adicionais da entrega
final ([ADR 0012](adr/0012-padroes-adicionais.md)). A cor de cada linha é a
mesma usada nas classes do [diagrama de classes final](diagramas/diagrama-classes-final.png).
Unit of Work aparece em cinza como apoio ao Repository e ao Memento, sem ser
contado entre os padrões GoF.

| Cor | Padrão | Classes participantes | Objetivo no projeto | Como verificar |
| --- | --- | --- | --- | --- |
| Amarelo `#FFE08A` | Singleton | `FacadeSingletonController` (`_instance`, `_lock`, `__new__`, `get_instance`) | Garantir uma única fachada por processo, criada de forma segura entre threads, sem guardar dados de negócio. | Construtor e accessor retornam a mesma instância; `tests/test_facade.py`. |
| Laranja `#FFB870` | Facade | Clientes: rotas. Fachada: `FacadeSingletonController`. Subsistema: `UserService`, `WorkoutService`, `AccessReportService` | Oferecer às rotas um ponto único para usuários, treinos, desfazer, contagem e relatório, escondendo serviços, repositórios e transações. | Todas as operações passam pela fachada; `tests/test_facade.py`. |
| Vermelho `#F4A6A6` | Command | Command: `Command`. ConcreteCommand: `RegisterUserCommand`, `ListUsersCommand`, `CreateWorkoutCommand`, `GetWorkoutCommand`, `ListWorkoutsCommand`, `UpdateWorkoutCommand`, `UndoWorkoutCommand`, `DeleteWorkoutCommand`, `CountEntitiesCommand`, `GenerateAccessReportCommand`. Invoker: `FacadeSingletonController.execute`. Receiver: serviços do `ApplicationContext` | Encapsular cada operação de negócio como objeto imutável, para que a fachada execute qualquer operação do mesmo modo e novas operações não mudem o invocador. | `tests/test_commands.py`: delegação, imutabilidade, erro propagado e isolamento de contexto. |
| Lilás `#D7B8F3` | Memento | Originator: `Workout`. Memento: `WorkoutMemento`. Caretaker: `WorkoutMementoRepository` (RAM e SQLite) | Guardar nome e descrição anteriores ao último `PUT` de um treino e restaurá-los uma vez, no mesmo armazenamento e na mesma transação. | `tests/test_workout_undo.py` e `tests/test_workout_memento_persistence.py`. |
| Azul claro `#9FD8F7` | Repository | `UserRepository`, `WorkoutRepository`, `WorkoutMementoRepository`, `AccessEventRepository` (Protocols) e implementações `Memory*` e `SQLite*` | Separar a camada de negócio da persistência: os serviços conhecem só as interfaces, e RAM ou SQLite ficam na infraestrutura. | Serviços dependem de protocolos; `tests/test_access_repositories.py`, `tests/test_user_repository.py`. |
| Azul `#8FB8E8` | Abstract Factory | AbstractFactory: `RepositoryFactory`. ConcreteFactory: `MemoryRepositoryFactory`, `SQLiteRepositoryFactory`. Produtos: `Repositories` (repositórios e unidade de trabalho). Seleção: `repository_factory` | Criar de uma vez uma família coerente de repositórios RAM ou SQLite, escolhida no início da execução. | `create_app` seleciona a família; `tests/test_facade.py`. |
| Verde claro `#A8E6A3` | Adapter | Target: `AccessLogPort`. Adapter: `LoggingAccessLogAdapter`. Adaptee: `logging.Logger`. Cliente: `WorkoutService` | Registrar eventos de acesso no `logging` da biblioteca padrão sem que o negócio dependa da API dessa biblioteca. | `tests/test_access_recording.py`. |
| Verde-água `#7FD1B9` | Template Method | AbstractClass: `AccessReportTemplate` (`generate` final e `render` abstrato). ConcreteClass: `HtmlAccessReport`, `PdfAccessReport` | Fixar o algoritmo do relatório de acessos (validar período, ler eventos, agregar e tratar falhas) e variar só a renderização em HTML ou PDF. | `tests/test_access_reports.py`. |
| Rosa `#F7B2D9` | Strategy | Strategy: `PasswordPolicy`. ConcreteStrategy: `AwsIamDefaultPasswordPolicy`, `AwsIamCustomPasswordPolicy`. Context: `UserService` | Tornar a política de senha do AWS IAM trocável (padrão ou personalizada) sem alterar o serviço de usuários. | `tests/test_password_policy.py`. |
| Lima `#C9E58A` | Observer | Subject: `AccessEventPublisher`. Observer: `AccessLogPort`. ConcreteObserver: `LoggingAccessLogAdapter`. Fonte: `WorkoutService` | Avisar, depois do commit, todos os interessados em eventos de acesso sem que o serviço de treinos conheça cada um. | `tests/test_access_observer.py`. |
| Bege `#E3CBA8` | Decorator | Component: `AccessLogPort`. Decorator: `FailSafeAccessLog`. Clientes: `AccessEventPublisher`, `WorkoutService` | Acrescentar isolamento de falhas a qualquer observador sem mudar sua interface, para que um log com defeito não desfaça a operação nem bloqueie os demais. | `tests/test_access_fail_safe.py`. |
| Cinza `#DDDDDD` | Unit of Work (apoio, não GoF) | `UnitOfWork`, `TransactionRepositories`, `MemoryUnitOfWork`, `SQLiteUnitOfWork` | Gravar treino, Memento e evento de acesso de forma atômica. | Testes de commit, rollback e concorrência. |

`ApplicationContext` mantém serviços e o agregado `Repositories` de uma aplicação.
A fachada não guarda contexto nem histórico. `count_entities` soma usuários e
treinos apenas; eventos e Mementos não entram na contagem. Duas aplicações RAM
isolam eventos e estados anteriores; o mesmo arquivo SQLite compartilha o que
foi confirmado.

Cada treino tem no máximo um `WorkoutMemento`, com o nome e a descrição
anteriores ao último `PUT` bem-sucedido. O desfazer consome esse estado uma
vez. Criar treino não cria Memento; excluir o treino apaga o Memento. O comando
não armazena o estado anterior.

Os [ADRs 0003](adr/0003-validacao-persistencia.md)–[0004](adr/0004-revisao-entrega-1.md)
registram entregas anteriores; o [0006](adr/0006-repository-factory.md) registra
Factory e repositório de eventos. O [0007](adr/0007-adapter-log-eventos.md) registra
o Adapter; o [0008](adr/0008-relatorio-template-method.md) registra Template Method.
O [0009](adr/0009-fachada-command.md) registra Command; o
[0010](adr/0010-persistencia-memento.md) registra a persistência do Memento; o
[0011](adr/0011-contrato-desfazer-treino.md) registra o contrato HTTP de desfazer;
o [0012](adr/0012-padroes-adicionais.md) registra Strategy, Observer e Decorator.
Fechamento da sprint anterior: [docs/sprint4/README.md](sprint4/README.md).
Fechamento desta sprint: [docs/sprint5/README.md](sprint5/README.md).
