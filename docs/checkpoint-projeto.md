# Checkpoint do Projeto

**Autores:** Augusto Blois, Pedro Flavio

## Nome do projeto
Rotina Inteligente — Gerenciador de Atividades da Camila

## Problema resolvido
Camila, estudante de Psicologia, tem uma rotina caótica (estágio, aulas, grupo de pesquisa, academia, casa, família) e perde prazos e compromissos usando cadernos e apps genéricos. O projeto oferece uma ferramenta sob medida para visualizar, priorizar e gerenciar suas atividades diárias, considerando prioridade, prazos e dependências entre tarefas.

## Usuário/persona
**Camila Ferreira** — 20 anos, 3º período de Psicologia, estagiária em clínica, participa de grupo de pesquisa, faz academia 3x/semana. Habilidades técnicas básicas. Precisa de clareza visual e leveza no controle da rotina.

## Classes principais
- `Atividade` — classe abstrata base (implementa `IExibivel` e `IAvaliavel`)
- `Tarefa`, `Compromisso`, `HabitoSaude` — subclasses concretas de `Atividade`
- `IExibivel`, `IAvaliavel` — interfaces (ABC)
- `TabelaHash` — estrutura de dados própria (chaining)
- `GrafoDependencias` — grafo dirigido de dependências entre atividades
- `SistemaRotina` — orquestrador de topo, integra tabela hash + grafo
- (Etapas 1/2 também têm `DiaSemana`, `Rotina`, `Camila` como agrupadores)

## Atributos principais
- `Atividade`: `_nome`, `_duracao_horas`, `_prioridade`, `_concluida` (+ `_total` de classe)
- `Tarefa`: `_prazo` (date)
- `Compromisso`: `_horario`, `_local`
- `HabitoSaude`: `_frequencia`, `_realizacoes`
- `TabelaHash`: `_capacidade`, `_baldes` (lista de listas), `_tamanho`
- `GrafoDependencias`: `_adj` (dict nome → lista de dependentes)
- `SistemaRotina`: `_dono`, `_tabela`, `_grafo`

## Métodos principais
- `Atividade`: `concluir()`, `esta_urgente()`, `exibir()`, `_exibir_extras()` (polimórfico), `total()` (classmethod)
- `Tarefa.esta_atrasada()`, `Compromisso.esta_atrasada()`, `HabitoSaude.registrar()` / `meta_atingida()`
- `TabelaHash`: `inserir()`, `buscar()`, `remover()`, `todas()`, `_hash()`
- `GrafoDependencias`: `adicionar_dependencia()`, `bfs_bloqueadas()` (BFS), `tempo_total_recursivo()` (recursão), `caminho_critico()` (recursão)
- `SistemaRotina`: `adicionar()`, `definir_dependencia()`, `o_que_depende_de()`, `tempo_cadeia()`, `caminho_critico()`, `urgentes()`, `atrasadas()`, `estatisticas()`

## Estruturas de dados
- **Tabela Hash própria** (sem `dict` nativo para armazenamento) — chaining para colisões, busca O(1) amortizado, chave = nome da atividade
- **Grafo dirigido** de dependências (representado por `dict` de adjacência) — aresta A → B significa "A antes de B"
- **BFS** (`bfs_bloqueadas`) — descobre todas as atividades bloqueadas por uma atividade de origem
- **Recursão** — soma de horas em cadeia de dependências (`tempo_total_recursivo`) e cálculo do caminho crítico (`caminho_critico`)

## Funcionalidade demonstrável
- Cadastro de atividades (Tarefa/Compromisso/HabitoSaude) para Camila
- Definição de dependências entre atividades (ex.: "Estágio" antes de "Relatório de estágio")
- Listagem de todas as atividades com status visual (concluída/atrasada/pendente)
- Busca O(1) por nome na tabela hash
- BFS: quais atividades ficam bloqueadas se outra não for concluída
- Cálculo recursivo do tempo total de uma cadeia de dependências
- Cálculo recursivo do caminho crítico (maior sequência em horas)
- Estatísticas gerais (carga horária, urgentes, atrasadas)
- Interface visual em Streamlit (etapa 3) consumindo o mesmo domínio

## Maior risco técnico
Dependência circular no grafo de dependências (ex.: A → B → A): os métodos recursivos (`tempo_total_recursivo`, `caminho_critico`) usam um conjunto `visitados` para evitar loop infinito, mas isso é uma proteção manual — se removida ou malfeita, a recursão pode estourar a pilha (`RecursionError`). Além disso, a tabela hash tem capacidade fixa (13 baldes) sem redimensionamento dinâmico, então com muitas atividades as colisões aumentam e a busca deixa de ser O(1) na prática.
