"""
SET COVERING com geração de colunas para o armazenamento de químicos.

Ideia: em vez de perguntar "em qual contêiner vai cada químico?", o modelo
pergunta "quais GRUPOS de químicos vamos usar?". Cada grupo ocupa um contêiner.

Um grupo S só pode ir para um contêiner do tipo t se respeitar:
    - LISTAS:     todos os químicos de S aceitam o tipo t;
    - CONFLITOS:  nenhum par de químicos de S é incompatível;
    - CAPACIDADE: a soma dos pesos de S é no máximo C.
Contêineres do mesmo TIPO são os que aparecem exatamente nas mesmas listas L(i).

    min  soma x[S,t]                                (número de contêineres)
    s.a. soma dos x[S,t] com i em S  >= 1           (cada químico i é coberto)
         soma dos x[S,t] do tipo t   <= m[t]        (há m[t] contêineres do tipo t)
         x[S,t] em {0, 1}

Existem grupos demais para listar todos. Por isso, eles são criados aos poucos,
como no problema do corte de estoque (Gilmore-Gomory):
    1. MESTRE: resolve o modelo sem exigir valores inteiros, só com os grupos que
       já existem. Cada químico recebe um "prêmio" (o valor dual dele).
    2. SUBPROBLEMA: para cada tipo, procura o grupo com a maior soma de prêmios.
       Se ele for vantajoso, entra no mestre, e o processo volta ao passo 1.
    3. MODELO FINAL: quando nenhum grupo novo é vantajoso, escolhe os melhores
       entre os grupos criados, agora com x em {0, 1}.

O passo 2 só termina quando nenhum grupo, nem entre os que não foram criados,
melhora o mestre. Por isso, o valor do mestre, arredondado para cima, é um
LIMITANTE INFERIOR do problema. Se a solução final for igual a ele, ela é ótima.
Se for maior, não há prova: a solução ótima pode precisar de um grupo que não
foi criado.
"""

import math
import time

from pyscipopt import LP, Eventhdlr, Model, SCIP_EVENTTYPE, quicksum

import fix_and_optimize

EPS = 1e-6


# ======================================================
# 1. TIPOS DE CONTÊINER (é aqui que entram as listas)
# ======================================================
def agrupar_por_tipo(vertices, L):
    """Junta os contêineres que aceitam exatamente os mesmos químicos.
    Retorna uma lista de (químicos aceitos, contêineres desse tipo)."""
    aceitos = {}
    for v in vertices:
        for k in L[v]:
            aceitos.setdefault(k, set()).add(v)
    tipos = {}
    for k in sorted(aceitos):
        tipos.setdefault(frozenset(aceitos[k]), []).append(k)
    return list(tipos.items())


# ======================================================
# 2. PROBLEMA MESTRE (set covering sem exigir valores inteiros)
# ======================================================
def criar_mestre(vertices, tipos):
    """Cria as restrições. As variáveis (colunas) são adicionadas depois."""
    mestre = LP("mestre", "minimize")
    infinito = mestre.infinity()
    for _ in vertices:                              # cada químico coberto: >= 1
        mestre.addRow([], lhs=1, rhs=infinito)
    for _, conteineres in tipos:                    # no máximo m[t] do tipo t
        mestre.addRow([], lhs=-infinito, rhs=len(conteineres))
    return mestre


def adicionar_coluna(mestre, linha, grupo, t):
    """Nova variável x[S,t]: custa 1, aparece na linha de cada químico do grupo
    e na linha do tipo t."""
    entradas = [(linha[v], 1.0) for v in grupo] + [(len(linha) + t, 1.0)]
    mestre.addCol(entradas, obj=1.0, lb=0.0, ub=mestre.infinity())


# ======================================================
# 3. SUBPROBLEMA (procura o grupo mais vantajoso de um tipo)
# ======================================================
def criar_subproblema(quimicos, arestas, pesos, C):
    """z[i] = 1 se o químico i entra no grupo. Só há variáveis para os químicos
    que aceitam o tipo, então as listas são sempre respeitadas."""
    model = Model("Subproblema")
    model.hideOutput()
    z = {v: model.addVar(vtype="B", name=f"z_{v}") for v in quimicos}
    for u, v in arestas:
        if u in z and v in z:
            model.addCons(z[u] + z[v] <= 1)
    model.addCons(quicksum(pesos[v] * z[v] for v in z) <= C)
    return model, z


def resolver_subproblema(model, z, premio, tempo):
    """Maximiza a soma dos prêmios. Retorna (maior soma, grupos encontrados),
    ou None se o tempo acabar antes de o SCIP terminar."""
    model.freeTransform()                           # permite mudar o objetivo
    model.setObjective(quicksum(premio[v] * z[v] for v in z), "maximize")
    model.setParam("limits/time", max(0.1, tempo))
    model.optimize()
    if model.getStatus() != "optimal":
        return None
    grupos = [frozenset(v for v in z if model.getSolVal(s, z[v]) > 0.5)
              for s in model.getSols()]
    return model.getObjVal(), grupos


# ======================================================
# 4. MODELO FINAL (set covering com x em {0, 1})
# ======================================================
class AnotaSolucoes(Eventhdlr):
    """Chama avisar(número de contêineres) quando o SCIP acha uma solução melhor."""

    def __init__(self, avisar):
        self.avisar = avisar

    def eventinit(self):
        self.model.catchEvent(SCIP_EVENTTYPE.BESTSOLFOUND, self)

    def eventexit(self):
        self.model.dropEvent(SCIP_EVENTTYPE.BESTSOLFOUND, self)

    def eventexec(self, event):
        self.avisar(round(self.model.getSolObjVal(self.model.getBestSol())))


def resolver_modelo_final(vertices, tipos, colunas, tempo, avisar):
    """Escolhe os melhores grupos entre os já criados. Retorna o status do SCIP
    e a lista de (grupo, tipo) escolhidos, ou None se não achar solução."""
    model = Model("Set_Covering")
    model.hideOutput()
    x = [model.addVar(vtype="B", name=f"x_{j}") for j in range(len(colunas))]
    cobre = {v: [] for v in vertices}
    do_tipo = {t: [] for t in range(len(tipos))}
    for j, (grupo, t) in enumerate(colunas):
        do_tipo[t].append(x[j])
        for v in grupo:
            cobre[v].append(x[j])
    for v in vertices:
        model.addCons(quicksum(cobre[v]) >= 1)
    for t, (_, conteineres) in enumerate(tipos):
        if do_tipo[t]:
            model.addCons(quicksum(do_tipo[t]) <= len(conteineres))
    model.setObjective(quicksum(x), "minimize")
    model.setParam("limits/time", max(1, tempo))
    model.includeEventhdlr(AnotaSolucoes(avisar), "anota", "anota as soluções")
    model.optimize()
    if model.getNSols() == 0:
        return model.getStatus(), None
    return model.getStatus(), [colunas[j] for j in range(len(colunas)) if model.getVal(x[j]) > 0.5]


def montar_alocacao(escolhidos, tipos):
    """Dá um contêiner de verdade a cada grupo. Se um químico estiver em mais de
    um grupo, fica só no primeiro: tirar um químico nunca torna um grupo inviável."""
    livres = [list(conteineres) for _, conteineres in tipos]
    alocacao = {}
    for grupo, t in escolhidos:
        novos = [v for v in grupo if v not in alocacao]
        if novos:
            k = livres[t].pop(0)
            for v in novos:
                alocacao[v] = k
    return alocacao


# ======================================================
# 5. ALGORITMO COMPLETO
# ======================================================
def set_covering(vertices, arestas, pesos, L, C, tempo_total=1800, inicio=None, verbose=True):
    """
    inicio: alocação {químico: contêiner} opcional (por exemplo, a do F&O). Sem
    ela, usa a mesma solução inicial do F&O: gulosa ou, se ela falhar, a 1ª do SCIP.

    Até 70% do tempo vai para a geração de colunas. O resto fica para o modelo
    final. Retorna um dicionário, ou None se não houver solução inicial.
    """
    t0 = time.perf_counter()
    agora = lambda: time.perf_counter() - t0
    tempo_geracao = 0.7 * tempo_total

    # --- Solução inicial: cada contêiner usado vira uma coluna ---
    if inicio is None:
        viz = fix_and_optimize.montar_vizinhos(vertices, arestas)
        ordem = fix_and_optimize.ordenar_por_restricao(vertices, L, viz)
        inicio = fix_and_optimize.solucao_inicial_gulosa(ordem, viz, pesos, L, C)
    if inicio is None:
        inicio = fix_and_optimize.solucao_inicial_scip(vertices, arestas, pesos, L, C, tempo_geracao)
    if inicio is None:
        return None
    melhor = inicio
    historico = [(agora(), fix_and_optimize.num_containers(melhor))]

    tipos = agrupar_por_tipo(vertices, L)
    tipo_de = {k: t for t, (_, conteineres) in enumerate(tipos) for k in conteineres}
    linha = {v: i for i, v in enumerate(vertices)}
    mestre = criar_mestre(vertices, tipos)
    colunas, existentes = [], set()

    def nova_coluna(grupo, t):
        if (grupo, t) not in existentes:
            existentes.add((grupo, t))
            colunas.append((grupo, t))
            adicionar_coluna(mestre, linha, grupo, t)

    for k in set(inicio.values()):
        nova_coluna(frozenset(v for v in vertices if inicio[v] == k), tipo_de[k])
    for t, (quimicos, _) in enumerate(tipos):       # grupos de um químico só
        for v in quimicos:
            nova_coluna(frozenset([v]), t)

    # --- Geração de colunas: mestre -> prêmios -> subproblemas -> mestre ... ---
    subproblemas = [criar_subproblema(quimicos, arestas, pesos, C) for quimicos, _ in tipos]
    rodadas, terminou, valor_mestre = 0, False, None
    tempo_mestre = tempo_sub = 0.0
    rodadas_log = []
    while agora() < tempo_geracao:
        t1 = agora()
        mestre.solve(False)
        if not mestre.isOptimal():
            raise RuntimeError("o mestre não foi resolvido")
        valor_mestre = mestre.getObjVal()
        duais = mestre.getDual()
        premio = {v: max(0.0, duais[linha[v]]) for v in vertices}
        taxa = [max(0.0, -duais[len(vertices) + t]) for t in range(len(tipos))]
        t2 = agora()
        tempo_mestre += t2 - t1
        rodadas += 1
        antes = len(colunas)
        completa = True
        for t, (model, z) in enumerate(subproblemas):
            r = resolver_subproblema(model, z, premio, tempo_geracao - agora())
            if r is None:                           # o tempo acabou
                completa = False
                break
            # Um grupo custa 1 contêiner, mais a "taxa" do tipo se ele estiver
            # no limite. Ele é vantajoso se os prêmios somarem mais que isso.
            for grupo in r[1]:
                if sum(premio[v] for v in grupo) > 1 + taxa[t] + EPS:
                    nova_coluna(grupo, t)
        tempo_sub += agora() - t2
        rodadas_log.append((agora(), valor_mestre, len(colunas)))
        if verbose and rodadas % 10 == 0:
            print(f"  {agora():7.1f}s rodada {rodadas}: mestre = {valor_mestre:.3f}, "
                  f"{len(colunas)} colunas", flush=True)
        if completa and len(colunas) == antes:      # nenhum grupo vantajoso
            terminou = True
            break

    # O limitante só vale se a geração de colunas terminou
    t_geracao = agora()
    lb = math.ceil(valor_mestre - EPS) if terminou else None

    # --- Modelo final, só com as colunas criadas ---
    status_final = None
    if lb is None or fix_and_optimize.num_containers(melhor) > lb:
        def avisar(n_conteineres):
            if n_conteineres < historico[-1][1]:
                historico.append((agora(), n_conteineres))

        status_final, escolhidos = resolver_modelo_final(
            vertices, tipos, colunas, tempo_total - agora(), avisar)
        if escolhidos:
            aloc = montar_alocacao(escolhidos, tipos)
            if fix_and_optimize.num_containers(aloc) < fix_and_optimize.num_containers(melhor):
                melhor = aloc
            avisar(fix_and_optimize.num_containers(aloc))

    return {
        "alocacao": melhor,
        "objetivo": fix_and_optimize.num_containers(melhor),
        "lb": lb,
        "valor_mestre": valor_mestre,
        "geracao_terminou": terminou,
        "otimo_provado": lb is not None and fix_and_optimize.num_containers(melhor) <= lb,
        "historico": historico,
        "rodadas": rodadas,
        "rodadas_log": rodadas_log,
        "colunas": len(colunas),
        "tipos": len(tipos),
        "status_final": status_final,
        "tempo_geracao": t_geracao,
        "tempo_mestre": tempo_mestre,
        "tempo_subproblemas": tempo_sub,
        "tempo_final": agora() - t_geracao,
        "tempo_total": agora(),
    }


if __name__ == "__main__":
    import sys
    import experimentos

    nome = sys.argv[1] if len(sys.argv) > 1 else "real_n050"
    tempo = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    inst = experimentos.gerar_por_nome(nome)
    r = set_covering(*inst, tempo_total=tempo)
    if r is None:
        print("Nenhuma solução inicial encontrada.")
    else:
        print(f"{nome}: {r['objetivo']} contêineres, limitante inferior {r['lb']}, "
              f"ótimo provado: {r['otimo_provado']}, {r['tempo_total']:.1f}s, "
              f"{r['colunas']} colunas, {r['rodadas']} rodadas")
        print("Erros:", fix_and_optimize.validar(r["alocacao"], *inst) or "nenhum")
