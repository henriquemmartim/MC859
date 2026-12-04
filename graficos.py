"""
Figuras e tabelas das 10 instâncias reais (bateria de 15 min).

Uso:  python graficos.py
Lê:   resultados/reais_15min/*.json
Gera: relatorio/figuras/reais_*.pdf|png (e final_convergencia)
      relatorio/tabelas/reais_*.tex
      resultados/reais_15min/linha_do_tempo.md  (o que aconteceu em cada teste)

"""

import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import experimentos as ex

BASE = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(BASE, "resultados", "reais_15min")
FIG = os.path.join(BASE, "relatorio", "figuras")
TAB = os.path.join(BASE, "relatorio", "tabelas")
LIMITE = 900                                   # 15 min por execução
INSTANCIAS = ex.GRUPOS["reais"]
METODOS = ["set_covering", "exato", "hibrido", "fo_mista", "fo"]
COM_LIMITANTE = ["exato", "hibrido", "set_covering"]

# Identidade visual fixa: cada método tem SEMPRE a mesma cor, traço e marcador
# em todas as figuras (cor + traço + marcador => legível em impressão P&B e por
# daltônicos). As cores foram conferidas com um validador de paleta (daltonismo
# e visão normal).
TINTA, TINTA2, GRADE = "#0b0b0b", "#52514e", "#e4e3df"
METODO = {
    "exato":        dict(nome="Exato (SCIP)",         cor="#52514e", ls="-",  mk="s"),
    "fo":           dict(nome="F&O original",         cor="#eb6834", ls="--", mk="v"),
    "fo_mista":     dict(nome="F&O misto",            cor="#2a78d6", ls="-",  mk="o"),
    "hibrido":      dict(nome="Híbrido (F&O + SCIP)", cor="#4db6ac", ls="-.", mk="^"),
    "set_covering": dict(nome="Set covering",         cor="#7b1fa2", ls="-",  mk="P"),
}

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8.5,
    "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA, "text.color": TINTA,
    "xtick.color": TINTA2, "ytick.color": TINTA2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "legend.frameon": False,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.dpi": 200,
})


def salvar(fig, nome):
    os.makedirs(FIG, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{nome}.{ext}"))
    plt.close(fig)
    print("figura:", nome)


def fmt(v):
    """Número para as tabelas LaTeX ("--" se não houver)."""
    if v is None:
        return "--"
    return f"{v:.1f}" if isinstance(v, float) else str(v)


def carregar(nome, metodo):
    with open(os.path.join(PASTA, f"{nome}__{metodo}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def curto(nome):
    return nome.replace("real_", "")


def tex(nome):
    return r"\texttt{" + curto(nome).replace("_", r"\_") + "}"


def lb_int(r):
    """Limitante inferior arredondado para cima (ou None)."""
    lb = r.get("dual_bound")
    return None if lb is None else math.ceil(lb - 1e-6)


def melhor_lb(nome):
    return max(v for m in COM_LIMITANTE if (v := lb_int(carregar(nome, m))) is not None)


def melhor_sol(nome):
    return min(r["objetivo"] for m in METODOS
               if (r := carregar(nome, m))["objetivo"] is not None and not r["erros"])


def pontos_lb(r, metodo):
    """(t, LB inteiro) a cada melhora do limitante inferior."""
    if metodo == "set_covering":
        return [(r["tempo_geracao"], lb_int(r))] if r["geracao_terminou"] else []
    out = []
    for e in r["eventos"]:
        if e.get("lb") is None:
            continue
        v = math.ceil(e["lb"] - 1e-6)
        if not out or v > out[-1][1]:
            out.append((e["t"], v))
    return out


def eventos(r, tipo):
    return [e for e in r.get("eventos") or [] if e["evento"] == tipo]


def t_evento(r, tipo):
    ev = eventos(r, tipo)
    return ev[0]["t"] if ev else None


# ------------------------------------------------------------------
# Figura 1 — melhor solução ao longo do tempo, nas 10 instâncias
# ------------------------------------------------------------------
def fig_convergencia(instancias=INSTANCIAS, arquivo="reais_convergencia",
                     forma=(5, 2), tamanho=(6.4, 8.6), topo_legenda=0.95,
                     escala_texto=1.0):
    """Por padrão, as 10 instâncias; com outros argumentos, só algumas (a
    versão curta do relatório final usa 3 numa linha)."""
    fig, axs = plt.subplots(*forma, figsize=tamanho, squeeze=False)
    for ax, nome in zip(axs.flat, instancias):
        lb, best = melhor_lb(nome), melhor_sol(nome)
        topo = best
        sem_solucao = []
        for m in reversed(METODOS):              # set covering desenhado por cima
            r = carregar(nome, m)
            if not r["trajetoria"]:
                sem_solucao.append(m)
                continue
            tr = [(max(t, 0.1), o) for t, o, *_ in r["trajetoria"]]
            fim = LIMITE if m in ("exato", "hibrido") else max(r["tempo_total"], 0.1)
            xs = [t for t, _ in tr] + [fim]
            ys = [o for _, o in tr] + [tr[-1][1]]
            topo = max(topo, min(max(ys), best + 10))
            s = METODO[m]
            ax.step(xs, ys, where="post", color=s["cor"], ls=s["ls"],
                    lw=2.2 if m == "set_covering" else 1.5,
                    zorder=4 if m == "set_covering" else 2)
            ax.plot(xs[-1], ys[-1], marker=s["mk"], color=s["cor"], ms=5.5,
                    mec="white", mew=0.9, zorder=5, clip_on=False)
        ax.axhline(lb, color=TINTA2, lw=0.8, ls=(0, (1, 2)))
        if sem_solucao:
            ax.text(0.03, 0.45, "exato: sem solução", transform=ax.transAxes,
                    ha="left", va="center", fontsize=6.5 * escala_texto, color=TINTA2)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 1200)
        ax.set_ylim(lb - 1, topo + 1)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, nbins=4))
        ax.set_title(f"{curto(nome)}  (n = {carregar(nome, 'exato')['info']['n']}, "
                     f"limitante {lb})", loc="left", fontsize=8.5 * escala_texto)
    for ax in axs[-1]:
        ax.set_xlabel("tempo (s, escala log)")
    for ax in axs[:, 0]:
        ax.set_ylabel("contêineres")
    fig.tight_layout(rect=(0, 0, 1, topo_legenda), h_pad=0.8)
    h = [Line2D([], [], color=METODO[m]["cor"], ls=METODO[m]["ls"], marker=METODO[m]["mk"],
                lw=1.8, ms=5) for m in METODOS]
    fig.legend(h, [METODO[m]["nome"] for m in METODOS], loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, 1.0))
    salvar(fig, arquivo)


# ------------------------------------------------------------------
# Figura 2 — solução (UB) e limitante (LB) ao longo do tempo
# ------------------------------------------------------------------
def fig_limitantes():
    nomes = ["real_n150", "real_n300", "real_cautela", "real_cap_justa"]
    fig, axs = plt.subplots(2, 2, figsize=(6.4, 5.0))
    for ax, nome in zip(axs.flat, nomes):
        ymin, ymax = math.inf, -math.inf
        for m in COM_LIMITANTE:
            r, s = carregar(nome, m), METODO[m]
            fim = LIMITE if m != "set_covering" else max(r["tempo_total"], 0.1)
            tr = [(max(t, 0.1), o) for t, o, *_ in r["trajetoria"]]
            if tr:
                xs, ys = [t for t, _ in tr] + [fim], [o for _, o in tr] + [tr[-1][1]]
                ax.step(xs, ys, where="post", color=s["cor"], lw=1.8, zorder=3)
                ax.plot(xs[-1], ys[-1], marker=s["mk"], color=s["cor"], ms=6,
                        mec="white", mew=0.9, zorder=5)
                ymax = max(ymax, min(max(ys), melhor_sol(nome) + 10))
                ymin = min(ymin, min(ys))
            lb = pontos_lb(r, m)
            if lb:
                xs, ys = [max(t, 0.1) for t, _ in lb] + [fim], [v for _, v in lb] + [lb[-1][1]]
                ax.step(xs, ys, where="post", color=s["cor"], lw=1.6, ls=(0, (1.5, 1.5)),
                        zorder=3)
                ax.plot(xs[-1], ys[-1], marker=s["mk"], color=s["cor"], ms=6,
                        mec="white", mew=0.9, zorder=5)
                # o eixo mostra a partir do limitante do 1º LP (o do pré-processamento é trivial)
                ymin = min(ymin, lb[1][1] if len(lb) > 1 else lb[0][1])
        ax.axvline(carregar(nome, "hibrido")["tempo_fase1"], color=TINTA2, lw=0.7,
                   ls=(0, (4, 2)), zorder=1)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 1200)
        ax.set_ylim(ymin - 1, ymax + 1)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, nbins=5))
        ax.set_title(curto(nome), loc="left", fontsize=8.5)
        if not carregar(nome, "exato")["trajetoria"]:
            ax.text(0.98, 0.5, "exato: sem solução", transform=ax.transAxes,
                    ha="right", va="center", fontsize=6.5, color=TINTA2)
    for ax in axs[-1]:
        ax.set_xlabel("tempo (s, escala log)")
    for ax in axs[:, 0]:
        ax.set_ylabel("contêineres")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    h = [Line2D([], [], color=METODO[m]["cor"], marker=METODO[m]["mk"], lw=1.8, ms=5)
         for m in COM_LIMITANTE]
    h += [Line2D([], [], color=TINTA, lw=1.2),
          Line2D([], [], color=TINTA, lw=1.2, ls=(0, (1.5, 1.5))),
          Line2D([], [], color=TINTA2, lw=0.7, ls=(0, (4, 2)))]
    rot = [METODO[m]["nome"] for m in COM_LIMITANTE] + [
        "contínua: melhor solução", "pontilhada: limitante inferior", "fim do F&O no híbrido"]
    fig.legend(h, rot, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0))
    salvar(fig, "reais_limitantes")


# ------------------------------------------------------------------
# Figura 3 — em que cada método gastou o tempo (fases), com as soluções
# ------------------------------------------------------------------
FASES = {   # nome: (cor, rótulo)
    "fo": (METODO["fo_mista"]["cor"], "F&O misto (fase 1 do híbrido)"),
    "fo_o": (METODO["fo"]["cor"], "F&O original: janelas resolvidas pelo SCIP"),
    "pre": ("#d9d8d4", "SCIP: montagem, pré-processamento e 1º LP"),
    "raiz": ("#9d9c97", "SCIP: nó raiz (cortes e heurísticas)"),
    "arvore": ("#52514e", "SCIP: árvore de busca (branch-and-bound)"),
    "geracao": ("#c39bd3", "Set covering: geração de colunas"),
    "final": ("#7b1fa2", "Set covering: modelo final com as colunas"),
}


def fases(r, m):
    """Lista de (fase, início, fim) no relógio da execução."""
    if m in ("fo", "fo_mista"):   # F&O sozinho: só janelas, até parar
        return [("fo_o" if m == "fo" else "fo", 0, r["tempo_total"])]
    if m == "set_covering":
        out = [("geracao", 0, r["tempo_geracao"])]
        if r["tempo_total"] - r["tempo_geracao"] > 0.05:
            out.append(("final", r["tempo_geracao"], r["tempo_total"]))
        return out
    fim = eventos(r, "fim")[-1]["t"]
    t0 = t_evento(r, "inicio_scip") or 0.0
    out = [("fo", 0, t0)] if m == "hibrido" else []
    t_lp, t_raiz = t_evento(r, "primeiro_lp"), t_evento(r, "fim_raiz")
    t_lp = fim if t_lp is None else t_lp
    out.append(("pre", t0, t_lp))
    if t_lp < fim:
        out.append(("raiz", t_lp, fim if t_raiz is None else t_raiz))
    if t_raiz is not None and t_raiz < fim:
        out.append(("arvore", t_raiz, fim))
    return out


def fig_fases(instancias=INSTANCIAS, metodos=COM_LIMITANTE, arquivo="reais_fases",
              tamanho=(6.4, 8.2), escala_texto=1.0, pos_nome=-0.215,
              pos_legenda=(0.42, 1.115), ms_sol=3.4):
    """Por padrão, as 10 instâncias com exato, híbrido e set covering (figura do
    relatório); com outros argumentos, só algumas instâncias e métodos (slides)."""
    q = len(metodos)
    linhas = [(nome, m) for nome in instancias for m in metodos]
    fig, ax = plt.subplots(figsize=tamanho)
    rot = {"exato": "exato", "hibrido": "híbrido", "set_covering": "set cov.",
           "fo_mista": "F&O misto", "fo": "F&O orig."}
    usadas = set()
    for i, (nome, m) in enumerate(linhas):
        r = carregar(nome, m)
        for f, a, b in fases(r, m):
            usadas.add(f)
            ax.barh(i, max(b - a, 1.5), left=a, height=0.72, color=FASES[f][0],
                    edgecolor="white", linewidth=0.8, zorder=2)
        for t, o, *_ in r["trajetoria"]:
            ax.plot(t, i, marker="o", ms=ms_sol, color=TINTA, mec="white", mew=0.6, zorder=4)
        lb = lb_int(r)
        txt = "sem solução" if r["objetivo"] is None else str(r["objetivo"])
        if m in ("fo", "fo_mista"):
            txt += "  parou" if r["tempo_total"] < LIMITE - 5 else ""
        else:
            txt += "  ótimo" if r["otimo_provado"] else (f"  LB {lb}" if lb is not None else "  sem LB")
        ax.text(LIMITE + 15, i, txt, va="center", fontsize=6.5 * escala_texto, color=TINTA)
    yt = [q * k + (q - 1) / 2 for k in range(len(instancias))]
    ax.set_yticks(range(len(linhas)), [rot[m] for _, m in linhas], fontsize=6.5 * escala_texto)
    for k, nome in enumerate(instancias):
        ax.text(pos_nome, yt[k], curto(nome), transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=7.5 * escala_texto, color=TINTA)
        if k:
            ax.axhline(q * k - 0.5, color=GRADE, lw=0.8, zorder=1)
    ax.set_ylim(len(linhas) - 0.4, -0.6)
    ax.set_xlim(0, LIMITE)
    ax.set_xticks(range(0, LIMITE + 1, 150))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("tempo (s)")
    rotulos = {f: FASES[f][1] for f in FASES}
    if "fo_mista" in metodos:
        rotulos["fo"] = "F&O misto: janelas resolvidas pelo SCIP"
    h = [Patch(color=FASES[f][0], label=rotulos[f]) for f in FASES if f in usadas]
    h.append(Line2D([], [], marker="o", ls="none", color=TINTA, mec="white", ms=5 * escala_texto,
                    label="nova melhor solução"))
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=pos_legenda, ncol=2,
              fontsize=7 * escala_texto)
    ax.text(LIMITE + 15, -1.0, "resultado", fontsize=6.5 * escala_texto, color=TINTA2, va="center")
    fig.tight_layout()
    salvar(fig, arquivo)


# ------------------------------------------------------------------
# Tabelas LaTeX
# ------------------------------------------------------------------
# O exato ao longo do tempo em duas instâncias: n300 (nenhuma solução em 900 s)
# e n150 (solução só aos 140 s). Os textos são específicos dessas duas
# instâncias; os 744 s em cortes de Gomory vêm das estatísticas do SCIP.
NOTAS_EXATO = {
    "real_n300": (70, [
        ("18 s: 1º LP, LB = 44", (18.5, 44), (60, 53)),
        ("depois, não sai mais do nó raiz:\n744 s só em cortes de Gomory", None, (300, 30)),
        ("900 s sem nenhuma solução", None, (300, 10)),
    ]),
    "real_n150": (45, [
        ("140 s: 1ª solução (39)", (140.5, 39), (250, 41.5)),
        ("190 s: 32, já o ótimo", (190.4, 32), (330, 35.5)),
        ("LB fica em 24 até o fim:\nachou o ótimo, mas não prova", (600, 24), (430, 13)),
    ]),
}


def painel_exato(ax, fx, nome, fonte, fonte_titulo, esc):
    """Limitante inferior e melhor solução do exato (ax) e fases do SCIP (fx)."""
    ymax, notas = NOTAS_EXATO[nome]
    r = carregar(nome, "exato")
    fim = r["tempo_total"]
    # limitante inferior (arredondado para cima) em degraus
    lb = [(e["t"], math.ceil(e["lb"] - 1e-6)) for e in r["eventos"] if e.get("lb") is not None]
    lt, lv = [t for t, _ in lb], [v for _, v in lb]
    ax.step(lt + [fim], lv + [lv[-1]], where="post", color=METODO["exato"]["cor"],
            lw=2.4 * esc, ls=(0, (4, 2)), label="limitante inferior (LB)")
    # melhor solução do exato em degraus
    if r["trajetoria"]:
        st = [t for t, o, *_ in r["trajetoria"]]
        sv = [o for t, o, *_ in r["trajetoria"]]
        ax.step(st + [fim], sv + [sv[-1]], where="post", color=METODO["fo_mista"]["cor"],
                lw=2.6 * esc, label="melhor solução do exato")
        ax.plot(st, sv, "o", color=METODO["fo_mista"]["cor"], ms=8 * esc, mec="white",
                mew=1.2 * esc, zorder=4)
    ax.axhline(melhor_sol(nome), color=METODO["set_covering"]["cor"], lw=1.6 * esc,
               ls=(0, (1, 2)), label="melhor solução conhecida")
    for txt, xy, xytext in notas:
        if xy is None:
            ax.text(*xytext, txt, fontsize=fonte, color=TINTA, va="center")
        else:
            ax.annotate(txt, xy=xy, xytext=xytext, fontsize=fonte, color=TINTA, va="center",
                        arrowprops=dict(arrowstyle="-|>", color=TINTA2, lw=1.1 * esc,
                                        shrinkA=3, shrinkB=4))
    ax.set_xlim(0, LIMITE)
    ax.set_ylim(0, ymax)
    ax.set_ylabel("contêineres")
    ax.set_xticks(range(0, LIMITE + 1, 150))
    ax.tick_params(labelbottom=False)
    ax.set_title(curto(nome), fontsize=fonte_titulo, loc="left", fontweight="bold")
    # faixa com a fase do SCIP em cada momento
    rot = {"pre": "pré", "raiz": "nó raiz", "arvore": "árvore de busca (branch-and-bound)"}
    for f, a, b in fases(r, "exato"):
        fx.barh(0, b - a, left=a, height=1, color=FASES[f][0], edgecolor="white", lw=1 * esc)
        if b - a > 40:
            fx.text((a + b) / 2, 0, rot[f] if b - a > 80 else "raiz", ha="center",
                    va="center", fontsize=fonte, color="white" if f == "arvore" else TINTA)
    fx.set_xlim(0, LIMITE)
    fx.set_ylim(-0.5, 0.5)
    fx.set_yticks([])
    fx.set_xticks(range(0, LIMITE + 1, 150))
    fx.set_xlabel("tempo (s)")
    fx.grid(False)
    fx.spines["left"].set_visible(False)


def fig_exato_tempo(arquivo="reais_exato_tempo", tamanho=(6.6, 2.9), fonte=7,
                    fonte_titulo=9.5):
    """n300 e n150 lado a lado; nos slides: tamanho=(12.3, 5.4), fonte=13, fonte_titulo=16."""
    esc = fonte / 13
    fig, eixos = plt.subplots(2, 2, figsize=tamanho, sharex="col",
                              gridspec_kw=dict(height_ratios=[6, 0.75], hspace=0.08,
                                               wspace=0.16))
    for k, nome in enumerate(["real_n300", "real_n150"]):
        painel_exato(eixos[0, k], eixos[1, k], nome, fonte, fonte_titulo, esc)
    h, l = eixos[0, 1].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
    fig.subplots_adjust(top=0.84, bottom=0.12, left=0.06, right=0.99)
    salvar(fig, arquivo)


def tab_instancias():
    L = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
         r"Instância & $n$ & $|E|$ & dens. & $\overline{|L|}$ & $C$ & $K$ & tipos & LB trivial \\",
         r"\midrule"]
    for nome in INSTANCIAS:
        i = carregar(nome, "exato")["info"]
        tipos = carregar(nome, "set_covering")["tipos"]
        L.append(rf"{tex(nome)} & {i['n']} & {i['arestas']} & {i['densidade_real']:.2f} & "
                 rf"{i['L_medio']:.1f} & {i['C']} & {i['K']} & {tipos} & {i['lb_trivial']} \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def tab_principal():
    """Solução de cada método; negrito = melhor da linha; * = ótimo provado."""
    cab = ["Set cov.", "Exato", "Híbrido", "F\\&O misto", "F\\&O orig."]
    L = [r"\begin{tabular}{l" + "r" * len(METODOS) + "rr}", r"\toprule",
         "Instância & " + " & ".join(cab) + r" & LB & gap \\", r"\midrule"]
    venceu = {m: 0 for m in METODOS}
    provou = {m: 0 for m in METODOS}
    for nome in INSTANCIAS:
        best, lb = melhor_sol(nome), melhor_lb(nome)
        cel = []
        for m in METODOS:
            r = carregar(nome, m)
            o = r["objetivo"]
            if o is None:
                cel.append("--")
                continue
            c = rf"\textbf{{{o}}}" if o == best else str(o)
            if r.get("otimo_provado") and m in COM_LIMITANTE:
                c += "$^*$"
                provou[m] += 1
            venceu[m] += o == best
            cel.append(c)
        gap = 100 * (best - lb) / best
        L.append(rf"{tex(nome)} & " + " & ".join(cel) + rf" & {lb} & {gap:.0f}\% \\")
    L += [r"\midrule",
          r"melhor solução & " + " & ".join(str(venceu[m]) for m in METODOS) + r" & & \\",
          r"ótimo provado & " + " & ".join(str(provou[m]) if m in COM_LIMITANTE else "--"
                                           for m in METODOS) + r" & & \\",
          r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def f_t(t):
    if t is None:
        return "--"
    return f"{t:.1f}" if t < 10 else f"{t:.0f}"


def tab_marcos():
    """Quando cada coisa aconteceu, nos métodos que dão limitante."""
    L = [r"\begin{tabular}{llrrrrrrl}", r"\toprule",
         r" & & \multicolumn{2}{c}{1ª solução} & \multicolumn{2}{c}{melhor solução} & "
         r"\multicolumn{2}{c}{1º limitante útil} & \\",
         r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}",
         r"Instância & Método & valor & $t$ (s) & valor & $t$ (s) & LB & $t$ (s) & resultado \\",
         r"\midrule"]
    nomes = {"exato": "exato", "hibrido": "híbrido", "set_covering": "set cov."}
    for k, nome in enumerate(INSTANCIAS):
        if k:
            L.append(r"\addlinespace")
        for j, m in enumerate(COM_LIMITANTE):
            r = carregar(nome, m)
            tr = r["trajetoria"]
            p1 = (tr[0][1], tr[0][0]) if tr else (None, None)
            pm = (tr[-1][1], tr[-1][0]) if tr else (None, None)
            # 1º limitante útil: o do 1º LP no SCIP; o do fim da geração no set covering
            if m == "set_covering":
                l1 = pontos_lb(r, m)[0] if r["geracao_terminou"] else (None, None)
            else:
                # o evento do 1º LP é anotado antes de o SCIP atualizar o limitante:
                # o valor novo vem no evento "limitante" do mesmo instante
                t_lp = t_evento(r, "primeiro_lp")
                vals = [e["lb"] for e in r["eventos"] if e["t"] == t_lp and e.get("lb") is not None]
                l1 = (t_lp, math.ceil(max(vals) - 1e-6)) if vals else (None, None)
            if r["otimo_provado"]:
                fim = rf"ótimo em {f_t(r['t_prova'])} s"
            elif r["objetivo"] is None:
                fim = f"sem solução, LB {lb_int(r)}"
            elif lb_int(r) is None:
                fim = "sem LB (geração interrompida)"
            else:
                fim = f"LB {lb_int(r)}, gap {100 * (r['objetivo'] - lb_int(r)) / r['objetivo']:.0f}\\%"
            ini = tex(nome) if j == 0 else ""
            L.append(rf"{ini} & {nomes[m]} & {fmt(p1[0])} & {f_t(p1[1])} & {fmt(pm[0])} & "
                     rf"{f_t(pm[1])} & {fmt(l1[1])} & {f_t(l1[0])} & {fim} \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def tab_set_covering():
    L = [r"\begin{tabular}{lrrrrrrl}", r"\toprule",
         r"Instância & tipos & rodadas & colunas & geração (s) & mestre & modelo final (s) & resultado \\",
         r"\midrule"]
    for nome in INSTANCIAS:
        r = carregar(nome, "set_covering")
        mestre = f"{r['valor_mestre']:.2f}" if r["geracao_terminou"] else "--"
        ger = f_t(r["tempo_geracao"]) + ("" if r["geracao_terminou"] else " (interrompida)")
        # status_final é None quando a melhor solução já era igual ao limitante
        final = "não usado" if r["status_final"] is None else f_t(r["tempo_final"])
        res = (f"{r['objetivo']} ótimo" if r["otimo_provado"] else
               f"{r['objetivo']}, LB {lb_int(r)}" if lb_int(r) is not None else f"{r['objetivo']}, sem LB")
        L.append(rf"{tex(nome)} & {r['tipos']} & {r['rodadas']} & {r['colunas']} & {ger} & "
                 rf"{mestre} & {final} & {res} \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def tab_fo():
    L = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
         r" & \multicolumn{4}{c}{F\&O misto} & \multicolumn{4}{c}{F\&O original} \\",
         r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
         r"Instância & início & final & $t_\text{melhor}$ & parou em & "
         r"início & final & $t_\text{melhor}$ & parou em \\", r"\midrule"]
    motivo = {"tempo": "limite", "reinicios_sem_melhoria": "{s} s (sem melhoria)",
              "limitante_trivial": "{s} s (atingiu LB)"}
    for nome in INSTANCIAS:
        cel = []
        for m in ("fo_mista", "fo"):
            r = carregar(nome, m)
            ini = eventos(r, "solucao_inicial")[0]["ub"]
            mot = eventos(r, "fim")[-1]["motivo"]
            cel.append(rf"{ini} & {r['objetivo']} & {f_t(r['t_melhor'])} & "
                       + motivo[mot].format(s=f_t(r["tempo_total"])))
        L.append(rf"{tex(nome)} & " + " & ".join(cel) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def tabelas():
    os.makedirs(TAB, exist_ok=True)
    for nome, fn in [("reais_instancias", tab_instancias), ("reais_principal", tab_principal),
                     ("reais_marcos", tab_marcos), ("reais_set_covering", tab_set_covering),
                     ("reais_fo", tab_fo)]:
        with open(os.path.join(TAB, f"{nome}.tex"), "w", encoding="utf-8") as fh:
            fh.write(fn() + "\n")
        print("tabela:", nome)


# ------------------------------------------------------------------
# Linha do tempo de cada teste, em texto (para escrever o relatório)
# ------------------------------------------------------------------
def s(t):
    return f"{t:.1f} s" if t < 10 else f"{t:.0f} s"


def linha_do_tempo(nome, m):
    r = carregar(nome, m)
    out = []
    if m == "set_covering":
        tr = r["trajetoria"]
        rl = r["rodadas_log"]
        out.append(f"{s(tr[0][0])}: solução inicial com {tr[0][1]} contêineres (guloso)")
        marcos = sorted({0, len(rl) // 4, len(rl) // 2, 3 * len(rl) // 4, len(rl) - 1})
        for k in marcos:
            t, v, c = rl[k]
            aviso = "" if k == len(rl) - 1 and r["geracao_terminou"] else \
                " (o mestre ainda não é limitante)"
            out.append(f"{s(t)}: rodada {k + 1} da geração de colunas, mestre = {v:.2f}, "
                       f"{c} colunas{aviso}")
        if r["geracao_terminou"]:
            out.append(f"{s(r['tempo_geracao'])}: geração terminou após {r['rodadas']} rodadas; "
                       f"limitante inferior = {lb_int(r)}")
        else:
            out.append(f"{s(r['tempo_geracao'])}: geração interrompida pelo tempo após "
                       f"{r['rodadas']} rodadas; sem limitante")
        for t, o in tr[1:]:
            out.append(f"{s(t)}: nova solução com {o} contêineres")
        if r["status_final"] is None:
            out.append("modelo final não usado: a solução inicial já era igual ao limitante")
        else:
            st = {"optimal": "resolvido até o fim", "timelimit": "limite de tempo"}.get(
                r["status_final"], r["status_final"])
            out.append(f"{s(r['tempo_total'])}: fim do modelo final ({st})")
    elif m in ("fo", "fo_mista"):
        for e in r["eventos"]:
            if e["evento"] == "solucao_inicial":
                origem = "guloso" if e["origem"].startswith("guloso") else e["origem"]
                out.append(f"{s(e['t'])}: solução inicial com {e['ub']} contêineres ({origem})")
            elif e["evento"] == "janela" and e["ub"] < e["antes"]:
                out.append(f"{s(e['t'])}: janela da passada {e['passada']} ({e['tamanho']} químicos) "
                           f"melhorou de {e['antes']} para {e['ub']}")
            elif e["evento"] == "reinicio":
                out.append(f"{s(e['t'])}: reinício")
            elif e["evento"] == "fim":
                mot = {"tempo": "limite de tempo", "reinicios_sem_melhoria": "reinícios sem melhoria",
                       "limitante_trivial": "atingiu o limitante simples"}[e["motivo"]]
                n_jan = len(eventos(r, "janela"))
                out.append(f"{s(e['t'])}: fim ({mot}), {n_jan} janelas resolvidas, "
                           f"{e['ub']} contêineres")
    else:
        t_lp = t_evento(r, "primeiro_lp")
        viu_lp = False
        lb_ant = -math.inf
        nos = lambda k: "1 nó" if k == 1 else f"{k} nós"
        for e in r["eventos"]:
            ev = e["evento"]
            if ev == "amostra":
                continue
            lb = None if e.get("lb") is None else math.ceil(e["lb"] - 1e-6)
            if ev == "primeiro_lp":
                # o evento é anotado antes de o SCIP atualizar o limitante: o valor
                # novo vem no evento "limitante" do mesmo instante
                lb = math.ceil(max(x["lb"] for x in r["eventos"] if x["t"] == t_lp
                                   and x.get("lb") is not None) - 1e-6)
            if e.get("fase") == 1:
                if ev == "solucao_inicial":
                    out.append(f"{s(e['t'])}: [F&O] solução inicial com {e['ub']} (guloso)")
                elif ev == "janela" and e["ub"] < e["antes"]:
                    out.append(f"{s(e['t'])}: [F&O] janela melhorou de {e['antes']} para {e['ub']}")
                elif ev == "fim":
                    out.append(f"{s(e['t'])}: [F&O] fim da fase 1 com {e['ub']} contêineres")
                continue
            if ev == "inicio_scip":
                out.append(f"{s(e['t'])}: [SCIP] começa com a solução do F&O")
            elif ev == "limitante" and e["t"] == t_lp:
                continue     # mesmo limitante do 1º LP, já anotado
            elif ev == "limitante" and not viu_lp:
                out.append(f"{s(e['t'])}: fim do pré-processamento, limitante = {lb}")
            elif ev == "limitante":
                if lb > lb_ant:      # só quando o limitante arredondado sobe
                    out.append(f"{s(e['t'])}: limitante inferior sobe para {lb} ({nos(e['nos'])})")
            elif ev == "primeiro_lp":
                out.append(f"{s(e['t'])}: 1º LP da raiz resolvido, limitante = {lb}")
                viu_lp = True
            if ev in ("limitante", "primeiro_lp") and lb is not None:
                lb_ant = max(lb_ant, lb)
            elif ev == "solucao":
                out.append(f"{s(e['t'])}: nova solução com {e['ub']} contêineres ({nos(e['nos'])})")
            elif ev == "fim_raiz":
                out.append(f"{s(e['t'])}: fim do nó raiz, começa a árvore de busca")
            elif ev == "fim":
                st = {"optimal": "ótimo provado", "timelimit": "limite de tempo"}.get(e["status"], e["status"])
                ub = "sem solução" if e["ub"] is None else f"{e['ub']} contêineres"
                raiz = ", ainda no nó raiz" if not eventos(r, "fim_raiz") and e["status"] != "optimal" else ""
                out.append(f"{s(e['t'])}: fim ({st}): {ub}, limitante {lb}, {nos(e['nos'])}{raiz}")
    return out


def md_linha_do_tempo():
    L = ["# Linha do tempo dos testes nas instâncias reais (15 min)", "",
         "Gerado por `graficos.py` a partir de `resultados/reais_15min/`.",
         "Os tempos contam desde o início de cada execução. No híbrido, a fase 1 é o",
         "F&O misto e a fase 2 é o SCIP. Os limitantes já estão arredondados para cima.",
         "No set covering, o valor do mestre só vira limitante quando a geração termina.", ""]
    nomes = {"set_covering": "Set covering", "exato": "Exato (SCIP)", "hibrido": "Híbrido",
             "fo_mista": "F&O misto", "fo": "F&O original"}
    for nome in INSTANCIAS:
        L += [f"## {nome}", ""]
        for m in METODOS:
            L.append(f"**{nomes[m]}**")
            L += [f"- {x}" for x in linha_do_tempo(nome, m)]
            L.append("")
    caminho = os.path.join(PASTA, "linha_do_tempo.md")
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("texto:", caminho)


if __name__ == "__main__":
    fig_convergencia()
    # versão curta para o relatório final (limite de 4 páginas)
    fig_convergencia(["real_n300", "real_cautela", "real_cap_justa"], "final_convergencia",
                     forma=(1, 3), tamanho=(6.6, 2.55), topo_legenda=0.80)
    fig_limitantes()
    fig_fases()
    fig_exato_tempo()
    tabelas()
    md_linha_do_tempo()
