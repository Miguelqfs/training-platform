# ADR 0012: Padrões adicionais da entrega final (Strategy, Observer e Decorator)

## Status

Aceito para a entrega final. Complementa o [ADR 0003](0003-validacao-persistencia.md)
(política de senha) e o [ADR 0007](0007-adapter-log-eventos.md) (log de eventos).

## Contexto

A entrega final pede três padrões de projeto ainda não exigidos nas sprints,
coerentes com o documento de requisitos. Os oito padrões das sprints (Singleton,
Facade, Repository, Abstract Factory, Adapter, Template Method, Command e Memento)
já estão no [projeto](../08-projeto.md). Unit of Work também existe, mas não é
do catálogo GoF e não foi contado como padrão adicional.

Os candidatos foram escolhidos onde já havia uma variação ou responsabilidade
real no código, sem criar funcionalidade nova:

- A regra de senha (RF03) estava fixa em funções de `credentials.py`, embora o
  enunciado cite a política do AWS IAM, que tem uma forma padrão e uma
  personalizada, sem dizer qual adotar.
- `WorkoutService` chamava diretamente um único log depois do commit (RF19,
  ADR 0007). Novos interessados nos eventos exigiriam mudar o serviço.
- O isolamento de falhas do log era um `try/except` dentro do serviço, e uma
  falha no primeiro observador impediria os seguintes.

## Decisão

### Strategy: política de senha

| Papel | Participante |
| --- | --- |
| Strategy | `PasswordPolicy` (Protocol) em `app/users/password_policy.py` |
| ConcreteStrategy | `AwsIamDefaultPasswordPolicy` (8 a 128 caracteres, 3 de 4 categorias) e `AwsIamCustomPasswordPolicy` (mínimo de 6 a 128 e categorias obrigatórias) |
| Context | `UserService`, que recebe a política no construtor |
| Configuração | `create_app(password_policy=...)`; sem argumento, a política padrão |

A aplicação continua usando a política padrão, com as mesmas mensagens da
Sprint 2. As duas estratégias mantêm a regra de não repetir login ou e-mail.

### Observer: eventos de acesso confirmados

| Papel | Participante |
| --- | --- |
| Subject | `AccessEventPublisher` (`subscribe`, `unsubscribe`, `record`) em `app/accesses/publisher.py` |
| Observer | `AccessLogPort` (Protocol) |
| ConcreteObserver | `LoggingAccessLogAdapter`, inscrito por padrão |
| Fonte do evento | `WorkoutService`, que publica somente depois do commit |

O publicador fica em `ApplicationContext.access_events`. Observadores são
notificados na ordem de inscrição; inscrição repetida é ignorada.

### Decorator: observador à prova de falha

| Papel | Participante |
| --- | --- |
| Component | `AccessLogPort` |
| ConcreteComponent | qualquer observador, como `LoggingAccessLogAdapter` |
| Decorator | `FailSafeAccessLog` em `app/accesses/fail_safe.py` |
| Clientes | `AccessEventPublisher`, que envolve cada observador, e `WorkoutService`, que envolve o observador recebido |

O decorator mantém a interface `record(event)` e contém exceções do observador
envolvido, sem registrá-las em log, porque o próprio log pode ser o que falhou.

## Alternativas consideradas

- **Chain of Responsibility para as regras de login:** encaixaria na semântica
  de "primeira regra violada", mas as três regras de login são fixas e não variam.
- **Builder, Prototype ou State:** não há objeto de construção complexa, cópia
  de protótipos nem ciclo de vida com estados no domínio atual.
- **Proxy de autorização:** dependeria de autenticação, que está fora do escopo
  do protótipo.
- **Contar Unit of Work como adicional:** não é GoF; foi mantido como apoio ao
  Repository e ao Memento.

## Consequências

Os contratos HTTP, as mensagens e os códigos de status não mudam. Uma nova
política de senha ou um novo interessado nos eventos de acesso (métricas, o
futuro agente de IA) entra sem alterar `UserService` ou `WorkoutService`. O
custo é uma classe a mais por padrão. Os testes ficam em
`tests/test_password_policy.py`, `tests/test_access_observer.py` e
`tests/test_access_fail_safe.py`.
