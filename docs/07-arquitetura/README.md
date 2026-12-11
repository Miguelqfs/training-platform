# Arquitetura

A documentação canônica permanece nos caminhos históricos:

- [Arquitetura lógica, física e decisões relacionadas aos RNFs](../arquitetura.md).
- [Projeto e padrões](../08-projeto.md).
- [ADRs](../adr/), incluindo [ADR 0005](../adr/0005-treinos-fachada.md), [ADR 0009](../adr/0009-fachada-command.md), [ADR 0010](../adr/0010-persistencia-memento.md) e [ADR 0011](../adr/0011-contrato-desfazer-treino.md).

Este índice atende à organização da Entrega 2 sem mover documentos nem duplicar
decisões. Componentes futuros estão identificados na arquitetura.

## Modelo C4

A arquitetura final é apresentada nos quatro níveis do modelo C4, do mais
amplo ao mais detalhado. Os níveis 3 e 4 usam as mesmas cores por padrão de
projeto da tabela de [padrões implementados](../08-projeto.md#padrões-implementados).

### Nível 1 — Contexto

![C4 contexto](../diagramas/c4-contexto.png)

[Fonte PlantUML](../diagramas/c4-contexto.puml). Aluno e administrador usam o
Training Platform. O agente de IA aparece como sistema externo futuro, sem
implementação.

### Nível 2 — Containers

![C4 containers](../diagramas/c4-containers.png)

[Fonte PlantUML](../diagramas/c4-containers.puml). A API FastAPI é o único
container executável; a documentação interativa (`/docs`) é servida por ela.
RAM e SQLite são alternativas escolhidas na inicialização por `USER_STORAGE`.
O log de acessos usa o `logging` da biblioteca padrão.

### Nível 3 — Componentes da API

![C4 componentes](../diagramas/c4-componentes.png)

[Fonte PlantUML](../diagramas/c4-componentes.puml). As rotas chamam a fachada
Singleton, que executa comandos sobre os serviços. Os serviços dependem só das
interfaces de repositório; a fábrica cria a família RAM ou SQLite. Depois do
commit, o publicador (Observer) notifica cada observador envolvido pelo
Decorator, e o Adapter grava no log.

### Nível 4 — Código

![Diagrama de classes final](../diagramas/diagrama-classes-final.png)

O nível de código é o [diagrama de classes final](../diagramas/diagrama-classes-final.puml),
com os 11 padrões identificados por cor e legenda
([ADR 0012](../adr/0012-padroes-adicionais.md)).
