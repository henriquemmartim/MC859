import json
import math
import os
import sys
import time

from pyscipopt import Eventhdlr, Model, SCIP_EVENTTYPE, quicksum

import fix_and_optimize
import instancias
import set_covering


PASTA = os.environ.get("EXP_PASTA")
if not PASTA:
    PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")

TEMPO_PADRAO = 900       # 15 minutos
TEMPO_FO_HIBRIDO = 60    # tempo da fase de F&O no híbrido


# --- Instâncias ---

GRUPOS = {"reais": list(instancias.CATALOGO)}


def gerar_por_nome(nome):
    if nome not in instancias.CATALOGO:
        opcoes = ", ".join(instancias.CATALOGO)
        raise SystemExit(f"Instância desconhecida: {nome}. Use uma destas: {opcoes}")
    return instancias.carregar(nome)


def descrever(inst):
    vertices, arestas, pesos, L, C = inst
    n = len(vertices)

    conts = set()
    soma_L = 0
    for v in vertices:
        soma_L += len(L[v])
        for k in L[v]:
            conts.add(k)
    conts = sorted(conts)

    nvars = soma_L + len(conts)

    ncons_conf = 0
    for u, v in arestas:
        ncons_conf += len(set(L[u]) & set(L[v]))

    peso_total = sum(pesos.values())

    return {
        "n": n,
        "K": len(conts),
        "arestas": len(arestas),
        "densidade_real": round(2 * len(arestas) / (n * (n - 1)), 3),
        "L_medio": round(soma_L / n, 2),
        "C": C,
        "peso_total": peso_total,
        "lb_trivial": math.ceil(peso_total / C),
        "variaveis": nvars,
        "restr_conflito": ncons_conf,
    }


# --- Exato com registro de trajetória ---

class Trajetoria(Eventhdlr):
    """
    Registra o que acontece ao longo da resolução do SCIP:
      pontos  : (tempo, objetivo, dual bound) a cada nova melhor solução;
      eventos : novas soluções, melhorias do limitante inferior, 1ª relaxação
                linear, fim do nó raiz e uma amostra do estado a cada
                INTERVALO s (feita quando o SCIP resolve um LP ou termina um nó).
    """
    INTERVALO = 10
    TIPOS = {
        SCIP_EVENTTYPE.BESTSOLFOUND: "solucao",
        SCIP_EVENTTYPE.DUALBOUNDIMPROVED: "limitante",
        SCIP_EVENTTYPE.PRESOLVEROUND: "presolve",
        SCIP_EVENTTYPE.FIRSTLPSOLVED: "primeiro_lp",
        SCIP_EVENTTYPE.LPSOLVED: "lp",
        SCIP_EVENTTYPE.NODEBRANCHED: "no",
        SCIP_EVENTTYPE.NODEFEASIBLE: "no",
        SCIP_EVENTTYPE.NODEINFEASIBLE: "no",
    }

    def __init__(self):
        self.pontos = []
        self.eventos = []
        self.t0 = None
        self.t_presolve = None
        self.viu_lp = False
        self.viu_raiz = False
        self.ultimo = 0.0
        self.lb = None

    def eventinit(self):
        for tipo in self.TIPOS:
            self.model.catchEvent(tipo, self)

    def eventexit(self):
        for tipo in self.TIPOS:
            self.model.dropEvent(tipo, self)

    def anotar(self, t, evento, ub=None):
        # em BESTSOLFOUND, getPrimalbound() ainda dá o valor antigo,
        # por isso o valor da nova solução é passado em ub
        m = self.model
        lb = m.getDualbound()
        if ub is None:
            ub = m.getPrimalbound()

        if abs(lb) < 1e19:
            lb_val = lb
        else:
            lb_val = None

        if abs(ub) < 1e19:
            ub_val = round(ub)
        else:
            ub_val = None

        self.eventos.append({
            "t": round(t, 3),
            "evento": evento,
            "lb": lb_val,
            "ub": ub_val,
            "nos": m.getNNodes(),
            "abertos": m.getNNodesLeft(),
            "lps": m.getNLPs(),
        })
        self.ultimo = t

    def eventexec(self, event):
        t = time.perf_counter() - self.t0
        nome = self.TIPOS.get(event.getType())
        m = self.model

        if nome == "presolve":
            if not self.viu_lp:
                self.t_presolve = t
            return

        if nome == "solucao":
            obj = round(m.getSolObjVal(m.getBestSol()))
            self.pontos.append((round(t, 3), obj, m.getDualbound()))
            self.anotar(t, "solucao", obj)
            return

        if nome == "primeiro_lp" and not self.viu_lp:
            self.viu_lp = True
            self.anotar(t, "primeiro_lp")
        elif nome == "no" and not self.viu_raiz:
            self.viu_raiz = True
            self.anotar(t, "fim_raiz")

        lb = m.getDualbound()
        if abs(lb) < 1e19 and (self.lb is None or lb > self.lb + 1e-6):
            self.lb = lb
            self.anotar(t, "limitante")
        elif t - self.ultimo >= self.INTERVALO:
            self.anotar(t, "amostra")


def rodar_exato(inst, tempo_limite, inicio=None, log=None):
    """inicio: alocação {químico: contêiner} opcional, dada ao SCIP como
    solução inicial (warm start).
    log: arquivo opcional para o log do SCIP. As estatísticas (tempo por
    componente) vão para o arquivo de mesmo nome terminado em .stats."""
    vertices, arestas, pesos, L, C = inst
    t0 = time.time()

    model = Model("Armazenamento_Quimicos")
    model.hideOutput()

    conts = set()
    for v in vertices:
        for k in L[v]:
            conts.add(k)
    conts = sorted(conts)

    y = {}
    for k in conts:
        y[k] = model.addVar(name=f"y_{k}", vtype="B")

    x = {}
    for v in vertices:
        for k in L[v]:
            x[v, k] = model.addVar(name=f"x_{v}_{k}", vtype="B")

    for v in vertices:
        model.addCons(quicksum(x[v, k] for k in L[v]) == 1)

    for u, v in arestas:
        for k in L[u]:
            if k in L[v]:
                model.addCons(x[u, k] + x[v, k] <= 1)

    for k in conts:
        model.addCons(quicksum(pesos[v] * x[v, k] for v in vertices if k in L[v]) <= C * y[k])

    model.setObjective(quicksum(y.values()), "minimize")
    model.setParam("limits/time", tempo_limite)

    traj = Trajetoria()
    model.includeEventhdlr(traj, "trajetoria", "registra melhores solucoes")

    if inicio is not None:
        sol = model.createSol()
        for v, k in inicio.items():
            model.setSolVal(sol, x[v, k], 1.0)
        for k in set(inicio.values()):
            model.setSolVal(sol, y[k], 1.0)
        model.addSol(sol, free=True)

    if log:
        model.setLogfile(log)

    t_montagem = time.time() - t0

    # o relógio do SCIP nesta versão tem resolução de 1 s, então os tempos
    # são medidos com perf_counter a partir do início do optimize()
    traj.t0 = time.perf_counter()
    model.optimize()
    t_resolucao = time.perf_counter() - traj.t0

    status = model.getStatus()
    nsols = model.getNSols()

    trajetoria_lista = []
    for t, o, _ in traj.pontos:
        trajetoria_lista.append((t, o))

    if traj.t_presolve:
        t_presolve = round(traj.t_presolve, 3)
    else:
        t_presolve = None

    if abs(model.getDualbound()) < 1e19:
        lb_fim = model.getDualbound()
    else:
        lb_fim = None

    if nsols > 0:
        ub_fim = round(model.getPrimalbound())
    else:
        ub_fim = None

    eventos = list(traj.eventos)
    eventos.append({
        "t": round(t_resolucao, 3),
        "evento": "fim",
        "status": status,
        "lb": lb_fim,
        "ub": ub_fim,
        "nos": model.getNNodes(),
        "abertos": model.getNNodesLeft(),
        "lps": model.getNLPs(),
    })

    res = {
        "metodo": "exato",
        "status": status,
        "tempo_montagem": round(t_montagem, 2),
        "tempo_total": round(t_resolucao, 2),
        "nos": model.getNNodes(),
        "dual_bound": model.getDualbound(),
        "dual_bound_raiz": model.getDualboundRoot(),
        "trajetoria": trajetoria_lista,
        "t_presolve": t_presolve,
        "eventos": eventos,
    }

    if log:
        model.writeStatistics(os.path.splitext(log)[0] + ".stats")

    if nsols > 0:
        aloc = {}
        for v in vertices:
            for k in L[v]:
                if model.getVal(x[v, k]) > 0.5:
                    aloc[v] = k
        res["objetivo"] = round(model.getObjVal())
        res["erros"] = fix_and_optimize.validar(aloc, vertices, arestas, pesos, L, C)
        if traj.pontos:
            res["t_primeira"] = traj.pontos[0][0]
            res["t_melhor"] = traj.pontos[-1][0]
        else:
            res["t_primeira"] = None
            res["t_melhor"] = None
    else:
        res["objetivo"] = None

    res["otimo_provado"] = (status == "optimal")
    if status == "optimal":
        res["t_prova"] = res["tempo_total"]
    else:
        res["t_prova"] = None

    if inicio is not None:
        res["inicio_aceito"] = (
            res["objetivo"] is not None
            and res["objetivo"] <= fix_and_optimize.num_containers(inicio)
        )

    return res


# --- Fix-and-Optimize ---

def parametros_fo(n):
    """Janela de 120 (como no fix_and_optimize.py) para instâncias grandes; nas menores,
    metade dos químicos, para que o F&O não vire o problema inteiro já na
    primeira janela."""
    janela = min(120, max(10, n // 2))
    return janela, janela // 2


def rodar_fo(inst, tempo_limite, criterio="restricao", seed=0):
    vertices, arestas, pesos, L, C = inst
    registro = []
    janela, sob = parametros_fo(len(vertices))

    t0 = time.time()
    r = fix_and_optimize.fix_and_optimize(
        vertices, arestas, pesos, L, C,
        tamanho_janela=janela,
        sobreposicao=sob,
        tempo_sub=15,
        tempo_total=tempo_limite,
        criterio_ordem=criterio,
        seed=seed,
        verbose=False,
        registro=registro,
    )
    tt = time.time() - t0

    if r is None:
        return {
            "metodo": "fo_" + criterio,
            "objetivo": None,
            "tempo_total": round(tt, 2),
        }

    aloc, hist, lb, _ = r
    trajetoria = []
    for t, o in hist:
        trajetoria.append((round(t, 3), o))

    return {
        "metodo": "fo_" + criterio,
        "seed": seed,
        "eventos": registro,
        "janela": janela,
        "sobreposicao": sob,
        "objetivo": fix_and_optimize.num_containers(aloc),
        "erros": fix_and_optimize.validar(aloc, vertices, arestas, pesos, L, C),
        "tempo_total": round(tt, 2),
        "t_primeira": round(hist[0][0], 3),
        "t_melhor": round(hist[-1][0], 3),
        "trajetoria": trajetoria,
        "otimo_provado": fix_and_optimize.num_containers(aloc) <= lb, # só via limitante trivial
    }


# --- Híbrido e exato com guloso ---

def rodar_com_inicio(inst, tempo_limite, origem, log=None):
    """
    Fase 1: gera a solução inicial com o F&O misto (origem="fo", até
    TEMPO_FO_HIBRIDO s) ou só com o guloso (origem="guloso").
    Fase 2: SCIP a partir dela, com o tempo que sobrou de tempo_limite.
    A trajetória junta as duas fases num único relógio. Como em rodar_exato, a
    montagem do modelo do SCIP fica fora do relógio.
    """
    vertices, arestas, pesos, L, C = inst
    t0 = time.perf_counter()

    inicio = None
    hist = []
    registro = []

    if origem == "fo":
        janela, sob = parametros_fo(len(vertices))
        r = fix_and_optimize.fix_and_optimize(
            vertices, arestas, pesos, L, C,
            tamanho_janela=janela,
            sobreposicao=sob,
            tempo_sub=15,
            tempo_total=min(TEMPO_FO_HIBRIDO, tempo_limite),
            criterio_ordem="restricao_mista",
            verbose=False,
            registro=registro,
        )
        if r is not None:
            inicio = r[0]
            hist = r[1]
    else:
        viz = fix_and_optimize.montar_vizinhos(vertices, arestas)
        ordem = fix_and_optimize.ordenar_por_restricao(vertices, L, viz)
        inicio = fix_and_optimize.solucao_inicial_gulosa(ordem, viz, pesos, L, C)
        if inicio is not None:
            hist = [(time.perf_counter() - t0, fix_and_optimize.num_containers(inicio))]

    t_fase1 = time.perf_counter() - t0

    if inicio is not None:
        erros = fix_and_optimize.validar(inicio, vertices, arestas, pesos, L, C)
        assert not erros, erros[:3]

    res = rodar_exato(inst, max(1, tempo_limite - t_fase1), inicio, log)

    traj = []
    for t, o in hist:
        traj.append((round(t, 3), o))

    for t, o in res["trajetoria"]:
        if not traj or o < traj[-1][1]:
            traj.append((round(t + t_fase1, 3), o))

    if res["t_presolve"] is not None:
        res["t_presolve"] = round(res["t_presolve"] + t_fase1, 3)

    # junta os eventos da fase 1 e da fase 2 na mesma linha do tempo
    eventos_juntos = []
    for e in registro:
        item = {"fase": 1}
        item.update(e)
        eventos_juntos.append(item)

    eventos_juntos.append({
        "fase": 2,
        "t": round(t_fase1, 3),
        "evento": "inicio_scip",
    })

    for e in res["eventos"]:
        item = {"fase": 2}
        item.update(e)
        item["t"] = round(e["t"] + t_fase1, 3)
        eventos_juntos.append(item)

    res["eventos"] = eventos_juntos

    if origem == "fo":
        res["metodo"] = "hibrido"
    else:
        res["metodo"] = "exato_guloso"

    res["tempo_fase1"] = round(t_fase1, 2)
    res["tempo_scip"] = res["tempo_total"]
    res["tempo_total"] = round(t_fase1 + res["tempo_total"], 2)

    if inicio is not None:
        res["objetivo_inicio"] = fix_and_optimize.num_containers(inicio)
    else:
        res["objetivo_inicio"] = None

    res["trajetoria"] = traj
    if traj:
        res["t_primeira"] = traj[0][0]
        res["t_melhor"] = traj[-1][0]
    else:
        res["t_primeira"] = None
        res["t_melhor"] = None

    if res["otimo_provado"]:
        res["t_prova"] = res["tempo_total"]
    else:
        res["t_prova"] = None

    return res


# ======================================================
# SET COVERING COM GERAÇÃO DE COLUNAS
# ======================================================
def rodar_set_covering(inst, tempo_limite):
    vertices, arestas, pesos, L, C = inst
    t0 = time.perf_counter()
    r = set_covering.set_covering(vertices, arestas, pesos, L, C,
                                  tempo_total=tempo_limite, verbose=False)
    if r is None:
        return {"metodo": "set_covering", "objetivo": None, "otimo_provado": False,
                "tempo_total": round(time.perf_counter() - t0, 2)}
    hist = [(round(t, 3), o) for t, o in r["historico"]]
    return {
        "metodo": "set_covering",
        # "heuristico": terminou sem prova (a solução pode não ser ótima)
        "status": "optimal" if r["otimo_provado"] else "heuristico",
        "objetivo": r["objetivo"],
        "objetivo_inicio": hist[0][1],
        "erros": fix_and_optimize.validar(r["alocacao"], vertices, arestas, pesos, L, C),
        "dual_bound": r["lb"],
        "otimo_provado": r["otimo_provado"],
        "t_prova": round(r["tempo_total"], 2) if r["otimo_provado"] else None,
        "trajetoria": hist,
        "t_primeira": hist[0][0],
        "t_melhor": hist[-1][0],
        **{k: r[k] for k in ("valor_mestre", "geracao_terminou", "rodadas", "colunas", "tipos",
                             "status_final")},
        **{k: round(r[k], 2) for k in ("tempo_geracao", "tempo_mestre", "tempo_subproblemas",
                                       "tempo_final", "tempo_total")},
        "rodadas_log": [(round(t, 3), round(v, 6), c) for t, v, c in r["rodadas_log"]],
    }


# --- Execução ---

def arquivo(nome, metodo):
    return os.path.join(PASTA, f"{nome}__{metodo}.json")


def rodar(nome, metodo, tempo=None):
    os.makedirs(PASTA, exist_ok=True)
    inst = gerar_por_nome(nome)
    log = os.path.join(PASTA, "logs", f"{nome}__{metodo}.log")

    if metodo in ("exato", "hibrido", "exato_guloso"):
        os.makedirs(os.path.dirname(log), exist_ok=True)
        if os.path.exists(log):
            os.remove(log)  # o SCIP acrescenta ao fim do arquivo em vez de sobrescrever

    if tempo is None:
        tempo = TEMPO_PADRAO

    if metodo == "exato":
        res = rodar_exato(inst, tempo, log=log)
    elif metodo in ("hibrido", "exato_guloso"):
        if metodo == "hibrido":
            origem = "fo"
        else:
            origem = "guloso"
        res = rodar_com_inicio(inst, tempo, origem, log)
    elif metodo == "set_covering":
        res = rodar_set_covering(inst, tempo)
    elif metodo in ("fo", "fo_mista"):
        if metodo == "fo":
            criterio = "restricao"
        else:
            criterio = "restricao_mista"
        res = rodar_fo(inst, tempo, criterio)
    else:
        raise SystemExit(
            f"Método desconhecido: {metodo}. Use exato, fo, fo_mista, "
            "hibrido, exato_guloso ou set_covering."
        )

    res["instancia"] = nome
    res["info"] = descrever(inst)

    with open(arquivo(nome, metodo), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)

    print(
        f"[ok] {nome} {metodo}: obj={res.get('objetivo')} "
        f"status={res.get('status', '-')} t={res['tempo_total']}s",
        flush=True,
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
    else:
        cmd = "listar"

    if cmd == "rodar":
        if len(sys.argv) > 4:
            tempo_arg = float(sys.argv[4])
        else:
            tempo_arg = None
        rodar(sys.argv[2], sys.argv[3], tempo_arg)
    else:
        for nome in GRUPOS["reais"]:
            print(nome, descrever(gerar_por_nome(nome)))