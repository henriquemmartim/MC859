import math
import random
import time
from pyscipopt import Model, quicksum


# --- Geradores de instância ---

def gerar_instancia_desafio(num_vertices=220, num_containers=30, seed=123):
    random.seed(seed)
    vertices = list(range(num_vertices))

    alocacao_inicial = {}
    for i in vertices:
        alocacao_inicial[i] = random.randint(1, num_containers)

    containers_possiveis = list(range(1, num_containers + 1))

    L = {}
    for i in vertices:
        c_valido = alocacao_inicial[i]
        outros = []
        for c in containers_possiveis:
            if c != c_valido:
                outros.append(c)
        extras = random.sample(outros, random.randint(2, 5))
        L[i] = sorted([c_valido] + extras)

    pesos = {}
    for i in vertices:
        pesos[i] = random.randint(4, 10)

    arestas = []
    densidade = 0.15
    for i in range(num_vertices):
        for j in range(i + 1, num_vertices):
            if alocacao_inicial[i] != alocacao_inicial[j]:
                if random.random() < densidade:
                    arestas.append((i, j))

    peso_por_container = {}
    for c in containers_possiveis:
        peso_por_container[c] = 0
    for i in vertices:
        peso_por_container[alocacao_inicial[i]] += pesos[i]

    capacidade_containers = max(peso_por_container.values()) + 1

    return vertices, arestas, pesos, L, capacidade_containers


def gerar_instancias():
    random.seed(510)

    num_vertices = 150
    vertices = list(range(num_vertices))
    pesos = {}
    for i in vertices:
        pesos[i] = random.randint(4, 9)
    containers = list(range(1, 21))

    L = {}
    for i in vertices:
        tamanho = random.randint(2, 4)
        L[i] = sorted(random.sample(containers, tamanho))

    arestas = []
    densidade = 0.15
    for i in range(num_vertices):
        for j in range(i + 1, num_vertices):
            if random.random() < densidade:
                arestas.append((i, j))

    capacidade_containers = 55

    return vertices, arestas, pesos, L, capacidade_containers


# --- Funções auxiliares ---

def montar_vizinhos(vertices, arestas):
    viz = {}
    for v in vertices:
        viz[v] = set()
    for u, v in arestas:
        viz[u].add(v)
        viz[v].add(u)
    return viz


def ordenar_por_restricao(vertices, L, viz):
    """Mais restritos primeiro: menor |L(i)|; empate -> maior grau; depois índice."""
    return sorted(vertices, key=lambda v: (len(L[v]), -len(viz[v]), v))


def cargas(alocacao, pesos):
    carga = {}
    for v, k in alocacao.items():
        if k not in carga:
            carga[k] = 0
        carga[k] += pesos[v]
    return carga


def num_containers(alocacao):
    return len(set(alocacao.values()))


def concentracao(alocacao, pesos):
    """Soma dos quadrados das cargas: cresce quando a carga se concentra em
    poucos contêineres (critério secundário para sair de platôs)."""
    total = 0
    for c in cargas(alocacao, pesos).values():
        total += c * c
    return total


def validar(alocacao, vertices, arestas, pesos, L, C):
    erros = []
    for v in vertices:
        if v not in alocacao:
            erros.append(f"químico {v} não alocado")
        elif alocacao[v] not in L[v]:
            erros.append(f"químico {v} em contêiner fora de L({v})")

    for u, v in arestas:
        if u in alocacao and v in alocacao and alocacao[u] == alocacao[v]:
            erros.append(f"conflito {u}-{v} no contêiner {alocacao[u]}")

    for k, c in cargas(alocacao, pesos).items():
        if c > C:
            erros.append(f"contêiner {k} com carga {c} > {C}")

    return erros


# --- Solução inicial ---

def solucao_inicial_gulosa(ordem, viz, pesos, L, C):
    """Best-fit seguindo a mesma ordem de restrição: tenta o contêiner já aberto
    mais carregado que caiba e não tenha conflito; senão abre um novo."""
    alocacao = {}
    carga = {}
    ocupantes = {}

    for v in ordem:
        candidatos = []
        for k in L[v]:
            carga_k = carga.get(k, 0)
            ocup_k = ocupantes.get(k, set())
            if carga_k + pesos[v] <= C and not (viz[v] & ocup_k):
                candidatos.append(k)

        if not candidatos:
            return None

        abertos = []
        for k in candidatos:
            if carga.get(k, 0) > 0:
                abertos.append(k)

        if abertos:
            k = max(abertos, key=lambda c: carga[c])
        else:
            k = candidatos[0]

        alocacao[v] = k
        carga[k] = carga.get(k, 0) + pesos[v]
        if k not in ocupantes:
            ocupantes[k] = set()
        ocupantes[k].add(v)

    return alocacao


def solucao_inicial_scip(vertices, arestas, pesos, L, C, tempo_limite=60):
    """Fallback: pede ao SCIP apenas a primeira solução viável do modelo completo."""
    model = Model("Inicial")
    model.hideOutput()

    conts = set()
    for v in vertices:
        for k in L[v]:
            conts.add(k)
    conts = sorted(conts)

    y = {}
    for k in conts:
        y[k] = model.addVar(vtype="B", name=f"y_{k}")

    x = {}
    for v in vertices:
        for k in L[v]:
            x[v, k] = model.addVar(vtype="B", name=f"x_{v}_{k}")

    for v in vertices:
        model.addCons(quicksum(x[v, k] for k in L[v]) == 1)

    for u, v in arestas:
        for k in set(L[u]) & set(L[v]):
            model.addCons(x[u, k] + x[v, k] <= 1)

    for k in conts:
        model.addCons(quicksum(pesos[v] * x[v, k] for v in vertices if k in L[v]) <= C * y[k])

    model.setObjective(quicksum(y.values()), "minimize")
    model.setParam("limits/time", tempo_limite)
    model.setParam("limits/solutions", 1)
    model.optimize()

    if model.getNSols() == 0:
        return None

    alocacao = {}
    for v in vertices:
        for k in L[v]:
            if model.getVal(x[v, k]) > 0.5:
                alocacao[v] = k
    return alocacao


# --- Subproblema do Fix-and-Optimize ---

def resolver_subproblema(janela, alocacao, viz, pesos, L, C, tempo_limite):
    """
    Libera os químicos de `janela` e fixa todos os demais na `alocacao` atual.

    Em vez de criar todas as variáveis e fixá-las (lb = ub), o modelo é montado
    já reduzido, o que é equivalente e mais leve:
      - carga dos fixos vira capacidade residual de cada contêiner;
      - x_ik é removida se i conflita com um químico fixo em k;
      - contêineres com algum químico fixo já estão abertos (y_k = 1 constante).

    Objetivo: min (nº de contêineres novos abertos)
              + eps * sum pen_k * w_i * x_ik
    onde pen_k é maior para contêineres pouco carregados, empurrando os
    químicos para contêineres cheios e esvaziando os leves ao longo das
    janelas. eps é pequeno o bastante para nunca trocar um contêiner a menos
    por esse termo.
    """
    livres = set(janela)
    carga_fixa = {}
    ocupantes_fixos = {}

    for v, k in alocacao.items():
        if v not in livres:
            carga_fixa[k] = carga_fixa.get(k, 0) + pesos[v]
            if k not in ocupantes_fixos:
                ocupantes_fixos[k] = set()
            ocupantes_fixos[k].add(v)

    carga_atual = cargas(alocacao, pesos)

    model = Model("Subproblema_FO")
    model.hideOutput()

    # cria x só para (v, k) que não conflitam com fixos e cabem na capacidade restante
    x = {}
    for v in janela:
        for k in L[v]:
            if viz[v] & ocupantes_fixos.get(k, set()):
                continue
            if carga_fixa.get(k, 0) + pesos[v] > C:
                continue
            x[v, k] = model.addVar(vtype="B", name=f"x_{v}_{k}")

    conts = set()
    for (_, k) in x:
        conts.add(k)
    conts = sorted(conts)

    y = {}
    for k in conts:
        if carga_fixa.get(k, 0) == 0:
            y[k] = model.addVar(vtype="B", name=f"y_{k}")

    # cada químico livre vai em exatamente um contêiner
    for v in janela:
        model.addCons(quicksum(x[v, k] for k in L[v] if (v, k) in x) == 1)

    # conflitos entre os químicos livres
    for v in janela:
        for u in viz[v] & livres:
            if u < v:
                continue
            for k in L[v]:
                if (v, k) in x and (u, k) in x:
                    model.addCons(x[v, k] + x[u, k] <= 1)

    # capacidade residual
    for k in conts:
        termos = quicksum(pesos[v] * x[v, k] for v in janela if (v, k) in x)
        if k in y:
            model.addCons(termos <= C * y[k])
            for v in janela:
                if (v, k) in x:
                    model.addCons(x[v, k] <= y[k])
        else:
            model.addCons(termos <= C - carga_fixa[k])

    # objetivo: minimizar novos contêineres + termo pequeno para concentrar carga
    peso_janela = 0
    for v in janela:
        peso_janela += pesos[v]
    eps = 1.0 / (peso_janela + 1)

    pen = {}
    for k in conts:
        pen[k] = 1.0 - carga_atual.get(k, 0) / C

    model.setObjective(
        quicksum(y.values())
        + eps * quicksum(pen[k] * pesos[v] * var for (v, k), var in x.items()),
        "minimize",
    )

    # warm start com a solução atual
    sol = model.createSol()
    for (v, k), var in x.items():
        if alocacao[v] == k:
            model.setSolVal(sol, var, 1.0)
        else:
            model.setSolVal(sol, var, 0.0)

    for k, var in y.items():
        usado = False
        for v in janela:
            if alocacao[v] == k:
                usado = True
                break
        if usado:
            model.setSolVal(sol, var, 1.0)
        else:
            model.setSolVal(sol, var, 0.0)

    model.addSol(sol, free=True)

    model.setParam("limits/time", tempo_limite)
    model.optimize()

    if model.getNSols() == 0:
        return None

    nova = dict(alocacao)
    for (v, k), var in x.items():
        if model.getVal(var) > 0.5:
            nova[v] = k
    return nova


# --- Fix-and-Optimize ---

def fix_and_optimize(vertices, arestas, pesos, L, C,
                     tamanho_janela=120, sobreposicao=60,
                     fator_crescimento=1.5, tempo_sub=15,
                     tempo_total=600, incluir_alvo=False,
                     criterio_ordem="restricao", max_reinicios=3,
                     seed=0, verbose=True, registro=None):
    """
    criterio_ordem: 'restricao' (menor |L| primeiro, padrão do método),
    'restricao_mista' (mesma ordem, mas cada químico restrito puxa o
    contêiner inteiro em que está — ver janelas_da_passada),
    'inversa' (maior |L| primeiro) ou 'aleatoria'.

    max_reinicios: quando a janela já cobre o problema inteiro e não há
    melhoria, o algoritmo recomeça com a janela inicial e um novo desempate
    aleatório DENTRO de cada classe de |L| (a ordem por restrição continua
    valendo). Para após `max_reinicios` reinícios seguidos sem melhoria, ou ao
    esgotar `tempo_total`.

    registro: lista opcional que recebe o que acontece ao longo do tempo
    (solução inicial, janelas, ampliações, reinícios e fim). Só anota, não
    interfere no método.
    """
    t0 = time.time()
    t0_registro = time.perf_counter()

    def anotar(evento, **dados):
        if registro is not None:
            item = {"t": round(time.perf_counter() - t0_registro, 3), "evento": evento}
            item.update(dados)
            registro.append(item)

    rng = random.Random(seed)
    viz = montar_vizinhos(vertices, arestas)
    n = len(vertices)

    def gerar_ordem(reinicio):
        if criterio_ordem == "aleatoria":
            o = list(vertices)
            rng.shuffle(o)
            return o

        if criterio_ordem == "inversa":
            sinal = -1
        else:
            sinal = 1

        if reinicio == 0:
            o = ordenar_por_restricao(vertices, L, viz)
            if sinal < 0:
                return o[::-1]
            else:
                return o

        return sorted(vertices, key=lambda v: (sinal * len(L[v]), rng.random()))

    ordem = gerar_ordem(0)
    lb = math.ceil(sum(pesos.values()) / C)

    if verbose:
        print("=== FIX-AND-OPTIMIZE ===")
        print(f"Químicos: {n} | Arestas: {len(arestas)} | Capacidade: {C}")
        print(f"Limitante inferior trivial: {lb}")
        dist = {}
        for v in vertices:
            tam_l = len(L[v])
            dist[tam_l] = dist.get(tam_l, 0) + 1
        print(f"Distribuição de |L(i)|: {dict(sorted(dist.items()))}\n")

    # solução inicial
    alocacao = solucao_inicial_gulosa(ordem, viz, pesos, L, C)
    origem = "guloso"
    if alocacao is None:
        alocacao = solucao_inicial_scip(
            vertices, arestas, pesos, L, C,
            tempo_limite=max(1, tempo_total - (time.time() - t0))
        )
        origem = "SCIP"
    if alocacao is None:
        print("Não foi possível obter solução inicial viável.")
        return None

    historico = [(time.time() - t0, num_containers(alocacao))]
    anotar("solucao_inicial", origem=origem, ub=num_containers(alocacao))

    if verbose:
        print(f"Solução inicial ({origem}): {num_containers(alocacao)} contêineres ({time.time() - t0:.2f}s)\n")

    def janelas_da_passada(tam, passo):
        """Gera (rótulo, janela) de uma passada.

        Padrão: fatias consecutivas de `ordem` (janela deslizante).

        'restricao_mista': o químico mais restrito ainda não visitado puxa para
        a janela o contêiner INTEIRO em que está (com os químicos flexíveis que
        o dividem com ele); repete com o próximo restrito até encher a janela.
        Assim cada janela contém contêineres completos (que podem ser fechados)
        e mistura químicos restritos e flexíveis. A janela é montada a partir da
        alocação atual, que muda entre uma janela e outra."""
        if criterio_ordem != "restricao_mista":
            for inicio in range(0, n, passo):
                yield inicio, ordem[inicio:inicio + tam]
                if inicio + tam >= n:
                    return
            return

        # modo restricao_mista: puxa o contêiner inteiro do químico mais restrito
        visitados = set()
        idx = 0
        while len(visitados) < n:
            membros = {}
            for v, k in alocacao.items():
                if k not in membros:
                    membros[k] = []
                membros[k].append(v)

            janela = []
            na_janela = set()
            for v in ordem:
                if len(janela) >= tam:
                    break
                if v in visitados or v in na_janela:
                    continue

                cont = []
                for u in membros[alocacao[v]]:
                    if u not in na_janela:
                        cont.append(u)

                if len(janela) + len(cont) > tam:
                    if janela:
                        continue
                    cont = cont[:tam]

                janela += cont
                na_janela.update(cont)
                visitados.add(v)

            if tam > tamanho_janela:
                visitados.update(janela)
            yield idx, janela
            idx += 1

    janela_atual = tamanho_janela
    passada = 0
    reinicios_sem_melhoria = 0
    melhor_no_ciclo = num_containers(alocacao)
    motivo_fim = "tempo"

    while time.time() - t0 < tempo_total:
        passada += 1
        passo = max(1, janela_atual - sobreposicao)
        obj_antes = num_containers(alocacao)
        conc_antes = concentracao(alocacao, pesos)

        if verbose:
            print(f"--- Passada {passada} | janela = {janela_atual} | passo = {passo} ---")

        alvos_usados = set()
        for inicio, janela in janelas_da_passada(janela_atual, passo):
            restante = tempo_total - (time.time() - t0)
            if restante <= 0:
                break

            if incluir_alvo:
                carga = cargas(alocacao, pesos)
                candidatos = []
                for k in carga:
                    if k not in alvos_usados:
                        candidatos.append(k)
                if not candidatos:
                    candidatos = list(carga)
                alvo = min(candidatos, key=lambda k: carga[k])
                alvos_usados.add(alvo)

                na_janela = set(janela)
                extras = []
                for v in ordem:
                    if alocacao[v] == alvo and v not in na_janela:
                        extras.append(v)
                janela = janela + extras

            t_janela = time.time()
            ub_antes = num_containers(alocacao)
            nova = resolver_subproblema(janela, alocacao, viz, pesos, L, C, min(tempo_sub, restante))

            if nova is not None:
                ub_depois = num_containers(nova)
            else:
                ub_depois = ub_antes

            anotar(
                "janela",
                passada=passada,
                tamanho=len(janela),
                duracao=round(time.time() - t_janela, 3),
                antes=ub_antes,
                ub=ub_depois
            )

            if nova is not None:
                antes = num_containers(alocacao)
                alocacao = nova
                depois = num_containers(alocacao)
                if depois < antes:
                    historico.append((time.time() - t0, depois))
                    if verbose:
                        ls = set()
                        for v in janela:
                            ls.add(len(L[v]))
                        print(f"  janela {inicio} ({len(janela)} químicos, |L| em {sorted(ls)}): {antes} -> {depois} ({time.time() - t0:.1f}s)")

        obj_depois = num_containers(alocacao)
        conc_depois = concentracao(alocacao, pesos)
        if verbose:
            print(f"  Fim da passada: {obj_depois} contêineres ({time.time() - t0:.1f}s)\n")

        if obj_depois <= lb:
            if verbose:
                print("Limitante inferior atingido (solução ótima).\n")
            motivo_fim = "limitante_trivial"
            break

        if obj_depois < obj_antes or conc_depois > conc_antes:
            continue

        if janela_atual >= n:
            if obj_depois < melhor_no_ciclo:
                reinicios_sem_melhoria = 0
            else:
                reinicios_sem_melhoria += 1
            melhor_no_ciclo = obj_depois

            if reinicios_sem_melhoria >= max_reinicios:
                motivo_fim = "reinicios_sem_melhoria"
                break

            anotar("reinicio", ub=obj_depois, sem_melhoria=reinicios_sem_melhoria)
            ordem = gerar_ordem(passada)
            janela_atual = tamanho_janela
            if verbose:
                print(f"  >> Reinício {reinicios_sem_melhoria}/{max_reinicios} sem melhoria\n")
            continue

        janela_atual = min(n, int(math.ceil(janela_atual * fator_crescimento)))
        anotar("janela_ampliada", tamanho=janela_atual, ub=obj_depois)

    anotar("fim", motivo=motivo_fim, ub=num_containers(alocacao))
    return alocacao, historico, lb, time.time() - t0


def imprimir_solucao(alocacao, vertices, arestas, pesos, L, C, lb, tempo):
    erros = validar(alocacao, vertices, arestas, pesos, L, C)
    print("=== RESULTADO FINAL ===")
    if not erros:
        print("Solução VIÁVEL")
    else:
        print("Solução INVIÁVEL")
        for e in erros[:10]:
            print(f"  ! {e}")

    obj = num_containers(alocacao)
    print(f"Total de contêineres: {obj} (limitante inferior: {lb})")
    print(f"Tempo total: {tempo:.2f}s\n")

    carga = cargas(alocacao, pesos)
    for k in sorted(carga):
        quimicos = []
        for v in vertices:
            if alocacao[v] == k:
                quimicos.append(v)
        quimicos.sort()
        print(f"  Contêiner {k}: Químicos {quimicos} | Carga: {carga[k]}/{C}")


if __name__ == "__main__":
    # vertices, arestas, pesos, L, C = gerar_instancias()
    vertices, arestas, pesos, L, C = gerar_instancia_desafio()

    resultado = fix_and_optimize(
        vertices, arestas, pesos, L, C,
        tamanho_janela=120,
        sobreposicao=60,
        fator_crescimento=1.5,
        tempo_sub=15,
        incluir_alvo=False,
        tempo_total=600,
    )

    if resultado is not None:
        alocacao, historico, lb, tempo = resultado
        imprimir_solucao(alocacao, vertices, arestas, pesos, L, C, lb, tempo)
        evolucao = []
        for t, o in historico:
            evolucao.append((round(t, 1), o))
        print("\nEvolução (tempo s, contêineres):", evolucao)