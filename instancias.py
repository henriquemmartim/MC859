import csv
import json
import math
import os
import random
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(BASE, "dados", "cameo")
PASTA_INST = os.path.join(BASE, "dados", "instancias")


# --- Modelagem do armazenamento ---

EXIGENCIA = {
    101: {"inflamavel"},              # Highly Flammable
    102: {"reforcado"},               # Explosive
    107: {"seco"},                    # Water-Reactive
    108: {"inerte"},                  # Air-Reactive
    109: {"inerte"},                  # Pyrophoric
    110: {"reforcado"},               # Decomposes at Elevated Temperatures
    400: {"blindado"},                # Radioactive Material
}

# ácidos fortes (1, 2) e bases fortes (10)
EXIGENCIA_GRUPO = {1: {"corrosivo"}, 2: {"corrosivo"}, 10: {"corrosivo"}}

TIPOS = {
    "geral": set(),
    "inflamavel": {"inflamavel"},
    "corrosivo": {"corrosivo"},
    "seco": {"seco"},
    "reforcado": {"reforcado", "inflamavel"},
    "inerte": {"inerte", "seco", "inflamavel"},
    "blindado": {"blindado", "seco"},
    "especial": {"inflamavel", "corrosivo", "seco", "inerte", "reforcado"},
}

MAX_SOBRA = 1
EMBALAGENS = [1, 2, 5, 10, 20]        # kg por químico
FOLGA_CONTEINERES = 0.2               # 20% de contêineres extras de cada tipo

INORGANICOS = {
    1, 2, 10, 11, 21, 22, 23, 33, 38, 39, 44, 45, 46, 48, 49, 50,
    51, 59, 61, 62, 69, 74
}
NEUTROS = {98, 99, 100}


# --- Leitura dos dados do CAMEO ---

def _ler(nome):
    with open(os.path.join(DADOS, nome), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Cameo:
    def __init__(self):
        self.nome = {}
        for r in _ler("quimicos.csv"):
            self.nome[int(r["id"])] = r["nome"]

        self.grupo = {}
        for r in _ler("grupos.csv"):
            self.grupo[int(r["id"])] = r["nome"]

        self.tipo_perigo = {}
        for r in _ler("tipos_perigo.csv"):
            self.tipo_perigo[r["codigo"]] = r["descricao"]

        self.grupos_de = defaultdict(set)
        for r in _ler("quimico_grupo.csv"):
            self.grupos_de[int(r["quimico"])].add(int(r["grupo"]))

        self.especiais_de = defaultdict(set)
        for r in _ler("quimico_perigo_especial.csv"):
            self.especiais_de[int(r["quimico"])].add(int(r["perigo_especial"]))

        self.par = {}
        for r in _ler("reatividade_grupos.csv"):
            a = int(r["grupo1"])
            b = int(r["grupo2"])
            self.par[a, b] = r
            self.par[b, a] = r

    def conflita(self, i, j, nivel="incompativel"):
        if nivel == "incompativel":
            ruins = {"Incompatible"}
        else:
            ruins = {"Incompatible", "Caution"}

        for a in self.grupos_de[i]:
            for b in self.grupos_de[j]:
                if self.par[a, b]["compatibilidade"] in ruins:
                    return True
        return False

    def explicar(self, i, j):
        """Pares de grupos que tornam i e j não compatíveis, com perigos e gases."""
        out = []
        for a in sorted(self.grupos_de[i]):
            for b in sorted(self.grupos_de[j]):
                r = self.par[a, b]
                if r["compatibilidade"] != "Compatible":
                    perigos = []
                    for p in r["perigos"].split("|"):
                        if p:
                            perigos.append(self.tipo_perigo[p])

                    gases = []
                    for g in r["gases"].split("|"):
                        if g:
                            gases.append(g)

                    out.append({
                        "grupos": (self.grupo[a], self.grupo[b]),
                        "compatibilidade": r["compatibilidade"],
                        "perigos": perigos,
                        "gases": gases,
                    })
        return out

    def exigencias(self, i):
        e = set()
        for h in self.especiais_de[i]:
            e.update(EXIGENCIA.get(h, set()))
        for g in self.grupos_de[i]:
            e.update(EXIGENCIA_GRUPO.get(g, set()))
        return e

    def candidatos(self, cenario):
        """Químicos elegíveis: 'geral' (todos), 'organico' ou 'inorganico'
        (todos os grupos do químico, fora os neutros, são daquela família)."""
        ids = sorted(self.nome)
        if cenario == "geral":
            return ids

        sel = []
        for i in ids:
            g = self.grupos_de[i] - NEUTROS
            if not g:
                continue
            if cenario == "inorganico":
                if g <= INORGANICOS:
                    sel.append(i)
            else:
                if not (g & INORGANICOS):
                    sel.append(i)
        return sel


def tipos_permitidos(exig):
    """Tipos que cobrem todas as exigências, com no máximo MAX_SOBRA proteções
    sobrando (ou a menor sobra possível, se nenhum tipo respeitar o limite)."""
    sobra = {}
    for t, p in TIPOS.items():
        if exig <= p:
            sobra[t] = len(p - exig)

    if not sobra:
        raise ValueError(f"nenhum tipo de contêiner cobre {sorted(exig)}")

    limite = max(MAX_SOBRA, min(sobra.values()))
    resultado = {}
    for t, s in sobra.items():
        if s <= limite:
            resultado[t] = s
    return resultado


# --- Geração das instâncias ---

def dimensionar_conteineres(n, viz, pesos, permitidos, C):
    """
    Garante viabilidade SEM mexer nos conflitos: um guloso first-fit aloca os
    químicos (mais exigentes e com mais conflitos primeiro) e abre um contêiner
    do tipo mais simples quando nenhum aberto serve. O conjunto K são os
    contêineres que ele abriu + FOLGA_CONTEINERES de cada tipo usado.
    Retorna (lista de tipos, alocação usada como certificado de viabilidade).
    """
    ordem = sorted(range(n), key=lambda i: (len(permitidos[i]), -len(viz[i]), i))
    abertos = []  # cada item: [tipo, carga, ocupantes]

    for i in ordem:
        escolhido = None
        for c in abertos:
            if c[0] in permitidos[i] and c[1] + pesos[i] <= C and not (viz[i] & c[2]):
                escolhido = c
                break

        if escolhido is None:
            tipo = min(permitidos[i], key=lambda t: (permitidos[i][t], t))
            escolhido = [tipo, 0, set()]
            abertos.append(escolhido)

        escolhido[1] += pesos[i]
        escolhido[2].add(i)

    usados = Counter()
    for c in abertos:
        usados[c[0]] += 1

    tipos = []
    certificado = {}
    for t in TIPOS:
        for c in abertos:
            if c[0] == t:
                tipos.append(t)
                for i in c[2]:
                    certificado[i] = len(tipos)

        extras = math.ceil(FOLGA_CONTEINERES * usados[t])
        tipos += [t] * extras

    return tipos, certificado


def gerar(n, cenario="geral", nivel="incompativel", C=60, seed=1, cameo=None):
    if cameo is None:
        cameo = Cameo()

    rng = random.Random(seed)
    ids = sorted(rng.sample(cameo.candidatos(cenario), n))

    pesos = {}
    for v in range(n):
        pesos[v] = rng.choice(EMBALAGENS)

    arestas = []
    for u in range(n):
        for v in range(u + 1, n):
            if cameo.conflita(ids[u], ids[v], nivel):
                arestas.append((u, v))

    viz = defaultdict(set)
    for u, v in arestas:
        viz[u].add(v)
        viz[v].add(u)

    exig = []
    permitidos = []
    for i in ids:
        e = cameo.exigencias(i)
        exig.append(e)
        permitidos.append(tipos_permitidos(e))

    tipos, certificado = dimensionar_conteineres(n, viz, pesos, permitidos, C)

    L = {}
    for v in range(n):
        L[v] = []
        for k, t in enumerate(tipos, 1):
            if t in permitidos[v]:
                L[v].append(k)

    quimicos = []
    for v, i in enumerate(ids):
        quimicos.append({
            "vertice": v,
            "cameo_id": i,
            "nome": cameo.nome[i],
            "grupos": sorted(cameo.grupos_de[i]),
            "exigencias": sorted(exig[v]),
            "peso": pesos[v],
        })

    conteineres = []
    for k, t in enumerate(tipos, 1):
        conteineres.append({"id": k, "tipo": t})

    L_lista = []
    certificado_lista = []
    for v in range(n):
        L_lista.append(L[v])
        certificado_lista.append(certificado[v])

    return {
        "parametros": {
            "n": n,
            "cenario": cenario,
            "nivel": nivel,
            "C": C,
            "seed": seed,
            "max_sobra": MAX_SOBRA,
            "folga_conteineres": FOLGA_CONTEINERES,
        },
        "quimicos": quimicos,
        "conteineres": conteineres,
        "capacidade": C,
        "arestas": arestas,
        "L": L_lista,
        "certificado_viabilidade": certificado_lista,
    }


CATALOGO = {
    "real_n050": dict(n=50, seed=1),
    "real_n100": dict(n=100, seed=2),
    "real_n150": dict(n=150, seed=3),
    "real_n300": dict(n=300, seed=5),
    "real_n400": dict(n=400, seed=6),
    "real_organico": dict(n=150, cenario="organico", seed=3),
    "real_inorganico": dict(n=150, cenario="inorganico", seed=3),
    "real_cautela": dict(n=150, nivel="cautela", seed=3),
    "real_cap_justa": dict(n=150, C=30, seed=3),
    "real_cap_folga": dict(n=150, C=120, seed=3),
}


def carregar_completa(nome):
    with open(os.path.join(PASTA_INST, f"{nome}.json"), encoding="utf-8") as f:
        return json.load(f)


def carregar(nome):
    """Instância no mesmo formato dos outros geradores do projeto."""
    d = carregar_completa(nome)
    n = len(d["quimicos"])

    vertices = list(range(n))
    arestas = []
    for a in d["arestas"]:
        arestas.append(tuple(a))

    pesos = {}
    for q in d["quimicos"]:
        pesos[q["vertice"]] = q["peso"]

    L = {}
    for v in range(n):
        L[v] = d["L"][v]

    return vertices, arestas, pesos, L, d["capacidade"]


def main():
    import fix_and_optimize

    cameo = Cameo()
    os.makedirs(PASTA_INST, exist_ok=True)
    print(
        f"{'instância':16s} {'n':>4} {'|E|':>6} {'dens':>5} {'K':>3} {'|L| mín/méd/máx':>16} "
        f"{'C':>4} {'LB':>3} {'assinat.':>8} {'confl.x':>8}  tipos"
    )

    for nome, par in CATALOGO.items():
        d = gerar(cameo=cameo, **par)
        with open(os.path.join(PASTA_INST, f"{nome}.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

        V, E, W, L, C = carregar(nome)
        cert = dict(enumerate(d["certificado_viabilidade"]))
        erros = fix_and_optimize.validar(cert, V, E, W, L, C)
        assert not erros, (nome, erros[:3])

        tam = []
        S = {}
        for v in V:
            tam.append(len(L[v]))
            S[v] = set(L[v])

        restr = 0
        for u, v in E:
            restr += len(S[u] & S[v])

        grupos_unicos = set()
        for q in d["quimicos"]:
            grupos_unicos.add(tuple(q["grupos"]))
        assin = len(grupos_unicos)

        contagem_tipos = Counter()
        for c in d["conteineres"]:
            contagem_tipos[c["tipo"]] += 1
        tipos = dict(contagem_tipos)

        dens = 2 * len(E) / (len(V) * (len(V) - 1))
        lb = math.ceil(sum(W.values()) / C)
        print(
            f"{nome:16s} {len(V):4d} {len(E):6d} {dens:5.2f} "
            f"{len(d['conteineres']):3d} {min(tam):5d}/{sum(tam) / len(tam):4.1f}/{max(tam):3d}  "
            f"{C:4d} {lb:3d} {assin:8d} {restr:8d}  {tipos}"
        )


if __name__ == "__main__":
    main()