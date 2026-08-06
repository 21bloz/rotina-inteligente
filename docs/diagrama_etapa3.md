# Diagrama de Classes — Etapa 3
**Rotina Inteligente (atualizado)**

## Diagrama de Classes (Mermaid)

```mermaid
classDiagram
    class IExibivel {
        <<interface>>
        +exibir()*
    }

    class IAvaliavel {
        <<interface>>
        +esta_urgente() bool*
        +esta_atrasada() bool*
    }

    class Atividade {
        <<abstract>>
        #_nome: str
        #_duracao_horas: float
        #_prioridade: int
        #_concluida: bool
        +nome: str
        +duracao_horas: float
        +prioridade: int
        +concluida: bool
        +tipo: str*
        +concluir()
        +esta_urgente() bool
        +exibir()
        #_exibir_extras()*
        +total() int$
    }

    class Tarefa {
        #_prazo: date
        +prazo: date
        +tipo: str
        +esta_atrasada() bool
    }

    class Compromisso {
        #_horario: str
        #_local: str
        +tipo: str
        +esta_atrasada() bool
    }

    class HabitoSaude {
        #_frequencia: int
        #_realizacoes: int
        +tipo: str
        +registrar()
        +meta_atingida() bool
        +esta_atrasada() bool
    }

    class TabelaHash {
        #_capacidade: int
        #_baldes: list~list~
        #_tamanho: int
        #_hash(chave: str) int
        +inserir(chave, valor)
        +buscar(chave) valor
        +remover(chave) bool
        +todas() list
        +tamanho: int
        +exibir_estrutura()
    }

    class GrafoDependencias {
        #_adj: dict~str, list~
        +adicionar_atividade(nome)
        +adicionar_dependencia(antes, depois)
        +dependencias_de(nome) list
        +bfs_bloqueadas(origem) list
        +tempo_total_recursivo(nome, tabela) float
        +caminho_critico(nome, tabela) list
        +exibir()
    }

    class SistemaRotina {
        #_dono: str
        #_tabela: TabelaHash
        #_grafo: GrafoDependencias
        +adicionar(atividade)
        +definir_dependencia(antes, depois)
        +buscar(nome) Atividade
        +o_que_depende_de(nome)
        +tempo_cadeia(nome)
        +caminho_critico(nome)
        +urgentes() list
        +atrasadas() list
        +listar_todas()
        +exibir_grafo()
        +exibir_tabela_hash()
        +estatisticas()
    }

    IExibivel <|.. Atividade
    IAvaliavel <|.. Atividade
    Atividade <|-- Tarefa
    Atividade <|-- Compromisso
    Atividade <|-- HabitoSaude

    SistemaRotina "1" o-- "1" TabelaHash : usa
    SistemaRotina "1" o-- "1" GrafoDependencias : usa
    SistemaRotina ..> Atividade : depende de (abstrata)
    TabelaHash ..> Atividade : armazena
    GrafoDependencias ..> Atividade : referencia por nome
```

## Grafo de Dependências (exemplo da demonstração)

Aresta `A → B` significa "A deve ser feita antes de B". Percorrido com **BFS** (`bfs_bloqueadas`) e **recursão** (`tempo_total_recursivo`, `caminho_critico`).

```mermaid
flowchart LR
    Estagio["Estágio na clínica"] --> Relatorio["Relatório de estágio"]
    Aulas["Aulas de Psicologia"] --> Revisao["Revisão para prova"]
    Revisao --> Prova["Prova de Psicologia Social"]
    Trabalho["Trabalho Psicologia Social"] --> Prova
    Pesquisa["Reunião de pesquisa"]
    Academia["Academia"]
```

## Algoritmos implementados

| Algoritmo | Classe | Onde |
|---|---|---|
| **BFS** (pesquisa em largura) | `GrafoDependencias.bfs_bloqueadas()` | Encontra todas atividades que dependem de uma dada |
| **Recursão** (tempo de cadeia) | `GrafoDependencias.tempo_total_recursivo()` | Soma horas de atividade + dependentes recursivamente |
| **Recursão** (caminho crítico) | `GrafoDependencias.caminho_critico()` | Encontra sequência mais longa de dependências |
| **Tabela Hash** | `TabelaHash` | Busca O(1) por nome; chaining p/ colisões |
| **Grafo dirigido** | `GrafoDependencias` | Lista de adjacência; aresta A→B = A antes de B |

## Revisão SOLID (Etapa 3)

| Princípio | Aplicação |
|---|---|
| **S** | `TabelaHash` só faz hash; `GrafoDependencias` só faz grafo; `SistemaRotina` orquestra |
| **O** | Novos algoritmos de grafo estendem `GrafoDependencias` sem alterar `SistemaRotina` |
| **L** | `Tarefa`, `Compromisso`, `HabitoSaude` passam em qualquer ponto que aceite `Atividade` |
| **I** | `IExibivel` e `IAvaliavel` continuam segregadas e usadas apenas onde necessário |
| **D** | `SistemaRotina` depende de `Atividade` abstrata, não de tipos concretos |
