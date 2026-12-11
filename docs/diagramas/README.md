# Diagramas

| Fonte editável | Imagem correspondente |
| --- | --- |
| [Classes final com padrões por cor](diagrama-classes-final.puml) | [PNG](diagrama-classes-final.png) |
| [C4 nível 1: contexto](c4-contexto.puml) | [PNG](c4-contexto.png) |
| [C4 nível 2: containers](c4-containers.puml) | [PNG](c4-containers.png) |
| [C4 nível 3: componentes](c4-componentes.puml) | [PNG](c4-componentes.png) |
| [Classes de projeto](classes-analise-usuarios.puml) | [PNG](diagrama-de-classes.png) |
| [Command e Memento](command-memento.puml) | [PNG](command-memento.png) |
| [Validação e exceções](excecoes-validacao.puml) | [PNG](excecoes-validacao.png) |
| [Casos de uso](casos-de-uso-usuarios.puml) | [PNG](diagrama-casos-de-uso.png) |

O diagrama de classes final reúne os 11 padrões da entrega final, cada um com
uma cor indicada na legenda ([ADR 0012](../adr/0012-padroes-adicionais.md)).
Os diagramas C4 usam a biblioteca C4-PlantUML embutida no PlantUML e estão
descritos na [arquitetura](../07-arquitetura/README.md#modelo-c4).
O diagrama de classes da Sprint 5 e o de casos de uso descrevem a Sprint 5, com Command,
Memento e o desfazer da última atualização. O diagrama de exceções inclui
`WorkoutUndoUnavailableError` (409). As fontes usam PlantUML 1.2026.2, UTF-8 e
o motor Smetana embutido, sem exigir Graphviz. Os nomes históricos dos arquivos
foram mantidos. O mapa completo de camadas pode ficar largo; a vista
[Command e Memento](command-memento.png) mostra os participantes da Sprint 5.
Com Java instalado e `plantuml.jar` dessa versão disponível fora do
repositório, gere novamente:

```bash
for f in c4-contexto c4-containers c4-componentes; do java -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/$f.puml > docs/diagramas/$f.png; done
java -DPLANTUML_LIMIT_SIZE=16384 -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/diagrama-classes-final.puml > docs/diagramas/diagrama-classes-final.png
java -DPLANTUML_LIMIT_SIZE=16384 -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/classes-analise-usuarios.puml > docs/diagramas/diagrama-de-classes.png
java -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/command-memento.puml > docs/diagramas/command-memento.png
java -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/excecoes-validacao.puml > docs/diagramas/excecoes-validacao.png
java -jar /caminho/plantuml.jar -charset UTF-8 -tpng -pipe < docs/diagramas/casos-de-uso-usuarios.puml > docs/diagramas/diagrama-casos-de-uso.png
```

Execute na raiz do repositório e confira a imagem ao editar a fonte. A análise
conceitual em [docs/05-analise.md](../05-analise.md) é separada do diagrama das
classes reais, descrito em [docs/08-projeto.md](../08-projeto.md).
