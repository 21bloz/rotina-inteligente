"""
Rotina Inteligente — Interface Streamlit
Etapa 3: Visualização da Rotina da Camila
"""

import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import textwrap
from datetime import date
from rotina_etapa3 import (
    SistemaRotina, Compromisso, Tarefa, HabitoSaude, Atividade
)


# ── Dados iniciais ─────────────────────────────────────────────────────────────

@st.cache_resource
def criar_sistema():
    s = SistemaRotina("Camila Ferreira")

    estagio = Compromisso("Estágio na clínica",      4,
                          5, "08h–12h", "Clínica Norte")
    aulas = Compromisso("Aulas de Psicologia",     3,
                        4, "14h–17h", "Faculdade")
    pesquisa = Compromisso("Reunião de pesquisa",
                           2, 4, "18h–20h", "Online")
    academia = HabitoSaude("Academia",                1, 3, 3)
    relatorio = Tarefa("Relatório de estágio",         2, 4, date(2026, 7, 20))
    trabalho = Tarefa("Trabalho Psicologia Social",   3, 5, date(2026, 8, 3))
    revisao = Tarefa("Revisão para prova",           3, 4, date(2026, 8, 10))
    prova = Tarefa("Prova de Psicologia Social",   2, 5, date(2026, 8, 17))

    for a in [estagio, aulas, pesquisa, academia, relatorio, trabalho, revisao, prova]:
        s.adicionar(a)

    s.definir_dependencia("Estágio na clínica",         "Relatório de estágio")
    s.definir_dependencia("Aulas de Psicologia",        "Revisão para prova")
    s.definir_dependencia("Revisão para prova",
                          "Prova de Psicologia Social")
    s.definir_dependencia("Trabalho Psicologia Social",
                          "Prova de Psicologia Social")

    return s


# ── Cores e helpers visuais ─────────────────────────────────────────────────────

CORES_TIPO = {
    "COMPROMISSO": "#3B82F6",
    "TAREFA":      "#F59E0B",
    "HÁBITO":      "#10B981",
}

CORES_STATUS = {
    "Concluída": "#22C55E",
    "Atrasada":  "#EF4444",
    "Pendente":  "#EAB308",
}


def hex_para_rgba(cor_hex: str, alpha: float) -> str:
    cor_hex = cor_hex.lstrip("#")
    r, g, b = (int(cor_hex[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def pill(texto: str, cor: str) -> str:
    bg = hex_para_rgba(cor, 0.16)
    return (f'<span class="pill" style="background:{bg};color:{cor};">'
            f'<span class="dot" style="background:{cor};"></span>{texto}</span>')


def status_da_atividade(a: Atividade):
    if a.concluida:
        return "Concluída"
    if a.esta_atrasada():
        return "Atrasada"
    return "Pendente"


def tabela_html(headers: list[str], linhas: list[list[str]]) -> str:
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in linha) + "</tr>"
        for linha in linhas
    )
    return f'<table class="tabela-custom"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


# ── Visualização do grafo ──────────────────────────────────────────────────────

def _niveis_por_dependencia(G):
    """Nível 0 = sem pré-requisitos. Nível de N = 1 + maior nível dos seus predecessores."""
    niveis = {}
    for n in nx.topological_sort(G):
        preds = list(G.predecessors(n))
        niveis[n] = 0 if not preds else max(niveis[p] for p in preds) + 1
    return niveis


def _layout_hierarquico(G, dx=3.6, dy=2.1):
    """Camadas da esquerda pra direita por nível de dependência — como um fluxograma."""
    try:
        niveis = _niveis_por_dependencia(G)
    except nx.NetworkXUnfeasible:
        return nx.spring_layout(G, seed=7, k=3.0, iterations=200)

    por_nivel: dict[int, list] = {}
    for n, lvl in niveis.items():
        por_nivel.setdefault(lvl, []).append(n)

    pos = {}
    for lvl, nos in por_nivel.items():
        nos = sorted(nos)
        altura_total = (len(nos) - 1) * dy
        for i, n in enumerate(nos):
            pos[n] = (lvl * dx, altura_total / 2 - i * dy)

    return pos


def _caixa(texto, largura_max=16):
    linhas = textwrap.wrap(texto, largura_max) or [texto]
    largura = max(len(l) for l in linhas) * 0.145 + 0.55
    altura = 0.42 + 0.34 * len(linhas)
    return "\n".join(linhas), largura, altura


def desenhar_grafo(sistema, destaque=None):
    G = nx.DiGraph()
    atividades = sistema._tabela.todas()
    for a in atividades:
        G.add_node(a.nome)
    for nome, deps in sistema._grafo._adj.items():
        for dep in deps:
            G.add_edge(nome, dep)

    pos = _layout_hierarquico(G)

    caixas = {}  # nome -> (texto, largura, altura)
    for n in G.nodes():
        caixas[n] = _caixa(n)

    # Tamanho da figura calculado a partir da caixa delimitadora real do
    # desenho, com uma única escala uniforme — evita sobra de espaço em
    # branco que o aspect="equal" causaria se a proporção não batesse.
    margem = 0.9
    x_min = min(pos[n][0] - caixas[n][1] / 2 for n in G.nodes()) - margem
    x_max = max(pos[n][0] + caixas[n][1] / 2 for n in G.nodes()) + margem
    y_min = min(pos[n][1] - caixas[n][2] / 2 for n in G.nodes()) - margem - 0.7
    y_max = max(pos[n][1] + caixas[n][2] / 2 for n in G.nodes()) + margem
    largura_dados, altura_dados = x_max - x_min, y_max - y_min

    escala = min(1.05, 15 / largura_dados, 8.5 / altura_dados)
    fig, ax = plt.subplots(
        figsize=(largura_dados * escala, altura_dados * escala))

    for n in G.nodes():
        texto, largura, altura = caixas[n]

        a = sistema.buscar(n)
        cor = CORES_TIPO.get(a.tipo if a else "", "#9CA3AF")
        x, y = pos[n]
        em_destaque = n == destaque

        # sombra suave (em vez de borda dura) — dá profundidade sem poluir
        ax.add_patch(mpatches.FancyBboxPatch(
            (x - largura / 2 + 0.05, y - altura / 2 - 0.05), largura, altura,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor="black", edgecolor="none", alpha=0.12, zorder=1))

        ax.add_patch(mpatches.FancyBboxPatch(
            (x - largura / 2, y - altura / 2), largura, altura,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor=cor, edgecolor="#1a1a1a" if em_destaque else "none",
            linewidth=2.4 if em_destaque else 0, zorder=2))

        ax.text(x, y, texto, ha="center", va="center", fontsize=9.5,
               fontweight="bold", color="white", zorder=3)

    for u, v in G.edges():
        (x1, y1), (x2, y2) = pos[u], pos[v]
        _, l1, _ = caixas[u]
        _, l2, _ = caixas[v]
        em_destaque = destaque and (u == destaque or v == destaque)
        cor_seta = "#EF4444" if em_destaque else "#9CA3AF"
        ax.add_patch(mpatches.FancyArrowPatch(
            (x1 + l1 / 2, y1), (x2 - l2 / 2, y2),
            connectionstyle="arc3,rad=0.15",
            arrowstyle="-|>", mutation_scale=16,
            color=cor_seta, linewidth=2 if em_destaque else 1.4,
            zorder=1.5))

    legend = [mpatches.Patch(color=c, label=t.capitalize())
             for t, c in CORES_TIPO.items()]
    ax.legend(handles=legend, loc="lower center",
             bbox_to_anchor=(0.5, -0.05), ncol=3, frameon=False, fontsize=10)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig


# ── CSS global ──────────────────────────────────────────────────────────────────

def injetar_css():
    st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] { -webkit-font-smoothing: antialiased; }
h1 { text-align: center; text-wrap: balance; font-size: 2.5rem !important; }

.pill {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 3px 11px; border-radius: 999px;
  font-size: 0.76rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.3px; white-space: nowrap;
}
.pill .dot { width: 6px; height: 6px; border-radius: 50%; display: inline-block; }
.num { font-variant-numeric: tabular-nums; }

.activity-card {
  background: rgba(127,127,127,0.06);
  border: 1px solid rgba(127,127,127,0.16);
  border-left: 4px solid #999;
  border-radius: 12px;
  padding: 14px 18px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.15);
}
.activity-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
.activity-name { font-size: 1.05rem; font-weight: 700; }
.activity-meta { display: flex; align-items: center; gap: 16px; margin-top: 10px; flex-wrap: wrap; }
.stars { font-size: 1.2rem; letter-spacing: 1px; color: #FBBF24; }
.duration { font-size: 1rem; font-weight: 700; opacity: 0.85; }
.activity-detail { margin-top: 6px; font-size: 0.85rem; opacity: 0.65; }

.tipo-card-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 4px; }
.tipo-card {
  flex: 1; min-width: 150px;
  background: rgba(127,127,127,0.06);
  border: 1px solid rgba(127,127,127,0.16);
  border-left: 4px solid #999;
  border-radius: 12px; padding: 14px 18px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.15);
}
.tipo-card-count { font-size: 1.9rem; font-weight: 800; line-height: 1; }
.tipo-card-label { margin-top: 4px; font-size: 0.78rem; opacity: 0.65; text-transform: uppercase; letter-spacing: 0.4px; font-weight: 600; }

.tabela-custom { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
.tabela-custom th {
  text-align: left; padding: 10px 12px; opacity: 0.65; font-weight: 700;
  font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.4px;
  border-bottom: 1px solid rgba(127,127,127,0.25);
}
.tabela-custom td { padding: 10px 12px; border-bottom: 1px solid rgba(127,127,127,0.12); }
.tabela-custom tbody tr:hover { background: rgba(127,127,127,0.06); }
</style>
""", unsafe_allow_html=True)


# ── Layout Streamlit ───────────────────────────────────────────────────────────

st.set_page_config(page_title="Rotina da Camila",
                   page_icon=":material/calendar_month:", layout="wide")
injetar_css()

sistema = criar_sistema()
nomes = [a.nome for a in sorted(
    sistema._tabela.todas(), key=lambda x: -x.prioridade)]

st.title(":material/calendar_month: Rotina Inteligente — Camila Ferreira")
st.markdown(
    '<p style="text-align:center;opacity:0.6;font-size:0.85rem;margin-top:-10px;">'
    'Etapa 3 · Tabela Hash · Grafos · BFS · Recursão · Streamlit</p>',
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    ":material/checklist: Atividades",
    ":material/account_tree: Dependências",
    ":material/database: Busca Rápida",
    ":material/monitoring: Estatísticas",
])


# ════════════════════════════════════════════════════════════
# TAB 1 — Atividades
# ════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Todas as atividades da Camila")

    tipo_filtro = st.selectbox(
        "Filtrar por tipo", ["Todos", "COMPROMISSO", "TAREFA", "HÁBITO"])
    atividades = sistema._tabela.todas()
    if tipo_filtro != "Todos":
        atividades = [a for a in atividades if a.tipo == tipo_filtro]
    atividades = sorted(atividades, key=lambda a: -a.prioridade)

    for a in atividades:
        cor_tipo = CORES_TIPO.get(a.tipo, "#9CA3AF")
        status = status_da_atividade(a)
        cor_status = CORES_STATUS[status]

        if isinstance(a, Tarefa):
            dias = (a.prazo - date.today()).days
            detalhe = f"Prazo {a.prazo.strftime('%d/%m')} — " + (
                "hoje" if dias == 0 else (
                    f"{abs(dias)}d atrasada" if dias < 0 else f"{dias}d restantes"))
        elif isinstance(a, Compromisso):
            detalhe = f"{a._horario} · {a._local}"
        else:
            meta = "atingida" if a.meta_atingida() else f"{a._realizacoes}/{a._frequencia}x"
            detalhe = f"Meta {a._frequencia}x/semana — {meta}"

        estrelas = "★" * a.prioridade + "☆" * (5 - a.prioridade)

        st.markdown(f"""
<div class="activity-card" style="border-left-color:{cor_tipo};">
  <div class="activity-top">
    <div class="activity-name">{a.nome}</div>
    {pill(a.tipo.capitalize(), cor_tipo)}
  </div>
  <div class="activity-meta">
    <span class="stars">{estrelas}</span>
    <span class="num duration">{a.duracao_horas}h</span>
    {pill(status, cor_status)}
  </div>
  <div class="activity-detail">{detalhe}</div>
</div>
""", unsafe_allow_html=True)

    urgentes = sistema.urgentes()
    if urgentes:
        st.warning(f"{len(urgentes)} atividade(s) urgente(s): " +
                  ", ".join(a.nome for a in urgentes),
                  icon=":material/priority_high:")

    atrasadas = sistema.atrasadas()
    if atrasadas:
        st.error(f"{len(atrasadas)} atividade(s) atrasada(s): " +
                ", ".join(a.nome for a in atrasadas),
                icon=":material/warning:")


# ════════════════════════════════════════════════════════════
# TAB 2 — Dependências & Algoritmos
# ════════════════════════════════════════════════════════════
with tab2:
    col_g, col_alg = st.columns([3, 2])

    with col_g:
        st.subheader(":material/hub: Como as atividades se conectam")
        st.caption(
            "Cada seta indica uma atividade que precisa ser concluída antes da outra (grafo de dependências).")
        destaque = st.selectbox("Destacar atividade", [
                                "(nenhuma)"] + nomes, key="dest_graf")
        dest = destaque if destaque != "(nenhuma)" else None
        st.pyplot(desenhar_grafo(sistema, destaque=dest))

    with col_alg:
        st.subheader(":material/insights: O que posso descobrir?")

        with st.container(border=True):
            st.markdown("**:material/lock: O que trava se eu atrasar isso?**")
            st.caption(
                "Encontra tudo que depende, direta ou indiretamente, da atividade escolhida. Técnica: busca em largura (BFS).")
            origem_bfs = st.selectbox("Atividade:", nomes, key="bfs_orig")
            if st.button("Ver o que trava", icon=":material/search:"):
                bloqueadas = sistema._grafo.bfs_bloqueadas(origem_bfs)
                if bloqueadas:
                    st.success("Dependem de **" + origem_bfs + "**: " +
                              ", ".join(bloqueadas), icon=":material/link:")
                else:
                    st.info("Nenhuma atividade depende desta.",
                           icon=":material/check_circle:")

        with st.container(border=True):
            st.markdown("**:material/schedule: Quanto tempo essa cadeia toda toma?**")
            st.caption(
                "Soma as horas da atividade com as de tudo que depende dela. Técnica: recursão.")
            origem_rec = st.selectbox("Atividade:", nomes, key="rec_orig")
            if st.button("Calcular duração total", icon=":material/schedule:"):
                total = sistema._grafo.tempo_total_recursivo(
                    origem_rec, sistema._tabela)
                st.success(f"Duração total da cadeia: **{total:.1f}h**",
                          icon=":material/schedule:")

        with st.container(border=True):
            st.markdown("**:material/route: Qual é a sequência mais demorada?**")
            st.caption(
                "Percorre todos os ramos de dependência e escolhe o mais longo em horas — o caminho crítico. Técnica: recursão.")
            origem_cc = st.selectbox("A partir de:", nomes, key="cc_orig")
            if st.button("Ver sequência mais longa", icon=":material/route:"):
                caminho = sistema._grafo.caminho_critico(
                    origem_cc, sistema._tabela)
                horas = sum(
                    (sistema.buscar(n).duracao_horas if sistema.buscar(n) else 0)
                    for n in caminho
                )
                st.success(" → ".join(caminho), icon=":material/route:")
                st.info(f"Total: **{horas:.1f}h**", icon=":material/schedule:")


# ════════════════════════════════════════════════════════════
# TAB 3 — Tabela Hash
# ════════════════════════════════════════════════════════════
with tab3:
    st.subheader(":material/database: Busca rápida por nome (Tabela Hash)")
    tabela = sistema._tabela

    with st.expander(":material/help: Como funciona essa busca?"):
        st.markdown(
            "Cada atividade cai num **slot** (uma gaveta) calculado a partir do nome dela — "
            "por isso a busca é quase instantânea, mesmo com muitas atividades. "
            "Quando dois nomes caem no mesmo slot, isso é uma **colisão**, resolvida guardando "
            "os dois juntos naquele slot (técnica chamada *encadeamento*)."
        )

    c1, c2 = st.columns(2)
    c1.metric("Capacidade", f"{tabela._capacidade} slots")
    c2.metric("Entradas", tabela.tamanho)

    linhas = []
    for i, balde in enumerate(tabela._baldes):
        if balde:
            tem_colisao = len(balde) > 1
            colisao_html = pill("Colisão", "#EF4444") if tem_colisao else (
                '<span style="opacity:0.5;">—</span>')
            linhas.append([
                f'<span class="num">{i:02d}</span>',
                ", ".join(f"<strong>{p[0]}</strong>" for p in balde),
                colisao_html,
            ])
    if linhas:
        st.markdown(tabela_html(
            ["Slot", "Atividades no slot", "Colisão?"], linhas),
            unsafe_allow_html=True)

    st.divider()
    st.markdown("**:material/search: Busca direta**")
    busca = st.text_input("Nome da atividade:", placeholder="ex: Academia")
    if st.button("Buscar", icon=":material/search:"):
        resultado = tabela.buscar(busca)
        if resultado:
            slot = tabela._hash(busca)
            st.success(
                f"Encontrada no slot **{slot}** · {resultado.tipo.capitalize()} · "
                f"{resultado.duracao_horas}h · Prioridade {resultado.prioridade}/5",
                icon=":material/check_circle:")
        else:
            st.error("Atividade não encontrada.", icon=":material/warning:")


# ════════════════════════════════════════════════════════════
# TAB 4 — Estatísticas
# ════════════════════════════════════════════════════════════
with tab4:
    st.subheader(":material/monitoring: Estatísticas da Rotina")

    todas = sistema._tabela.todas()
    total = len(todas)
    concluidas = sum(1 for a in todas if a.concluida)
    carga = sum(a.duracao_horas for a in todas if not a.concluida)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total de atividades", total)
    c2.metric("Concluídas", concluidas)
    c3.metric("Horas restantes", f"{carga:.0f}h")

    st.divider()
    st.markdown("**Por tipo**")
    tipos: dict[str, int] = {}
    for a in todas:
        tipos[a.tipo] = tipos.get(a.tipo, 0) + 1

    cards = "".join(f"""
    <div class="tipo-card" style="border-left-color:{CORES_TIPO.get(t, '#9CA3AF')};">
      <div class="tipo-card-count num">{n}</div>
      <div class="tipo-card-label">{t.capitalize()}</div>
    </div>""" for t, n in tipos.items())
    st.markdown(f'<div class="tipo-card-row">{cards}</div>',
               unsafe_allow_html=True)

    st.divider()
    st.markdown("**Ranking por prioridade**")
    ranking = sorted(todas, key=lambda a: -a.prioridade)
    linhas_rank = [
        [
            f"<strong>{a.nome}</strong>",
            pill(a.tipo.capitalize(), CORES_TIPO.get(a.tipo, "#9CA3AF")),
            f'<span class="num">{a.prioridade}/5</span>',
            f'<span class="num">{a.duracao_horas}h</span>',
            pill(status_da_atividade(a),
                CORES_STATUS[status_da_atividade(a)]),
        ]
        for a in ranking
    ]
    st.markdown(tabela_html(
        ["Atividade", "Tipo", "Prioridade", "Duração", "Status"], linhas_rank),
        unsafe_allow_html=True)
