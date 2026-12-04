"""
Converte o banco do CAMEO Chemicals (cameo.sqlite) nos CSVs usados no projeto.

Uso:  python dados/construir_dataset.py <caminho/do/cameo.sqlite>

Onde fica o cameo.sqlite: na pasta do programa desktop CAMEO Chemicals, em
resources/server/CAMEOChemicalsServer/_internal/cameo.sqlite

IMPORTANTE (termos de uso): números, sinônimos e fórmulas do CAS, índices NFPA,
AEGLs, ERPGs e dados da DuPont não podem ser duplicados. Por isso este script
só lê as colunas listadas em CONSULTAS, e o cameo.sqlite NÃO deve ser copiado
para o projeto. Veja dados/README.md.
"""

import csv
import os
import sqlite3
import sys

SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cameo")

# arquivo -> (cabeçalho, consulta). Nenhuma consulta usa "select *".
CONSULTAS = {
    "quimicos.csv": (
        ["id", "nome"],
        "select id, name from chemicals order by id"),
    "grupos.csv": (
        ["id", "nome"],
        "select id, name from reacts where special = 0 order by id"),
    "perigos_especiais.csv": (
        ["id", "nome"],
        "select id, name from reacts where special = 1 order by id"),
    "quimico_grupo.csv": (
        ["quimico", "grupo"],
        "select chem_id, react_id from mm_chemical_react order by 1, 2"),
    "quimico_perigo_especial.csv": (
        ["quimico", "perigo_especial"],
        "select chem_id, react_id from mm_chemical_hc order by 1, 2"),
    "tipos_perigo.csv": (
        ["codigo", "descricao"],
        "select id, name from hazards order by id"),
    "reatividade_grupos.csv": (
        ["grupo1", "grupo2", "compatibilidade", "perigos", "gases"],
        """select r.react1, r.react2, r.pair_compatibility,
                  (select group_concat(hazard_id, '|') from
                     (select hazard_id from mm_reactivity_hazard h
                      where h.react1 = r.react1 and h.react2 = r.react2 order by hazard_id)),
                  r.gas_products
           from reactivity r order by r.react1, r.react2"""),
}


def conferir(con):
    """Interrompe se o banco não tiver a estrutura esperada."""
    n_grupos = con.execute("select count(*) from reacts where special = 0").fetchone()[0]
    n_pares = con.execute("select count(*) from reactivity").fetchone()[0]
    assert n_pares == n_grupos * (n_grupos + 1) // 2, "faltam pares de grupos"
    sem_grupo = con.execute("select count(*) from chemicals where id not in "
                            "(select chem_id from mm_chemical_react)").fetchone()[0]
    assert sem_grupo == 0, "há químicos sem grupo reativo"
    classes = {r[0] for r in con.execute("select distinct pair_compatibility from reactivity")}
    assert classes == {"Compatible", "Caution", "Incompatible"}, classes


def main(caminho):
    uri = "file:" + os.path.abspath(caminho).replace("\\", "/") + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    conferir(con)
    os.makedirs(SAIDA, exist_ok=True)
    print("versão do CAMEO Chemicals:", con.execute("select version from info").fetchone()[0])
    for nome, (cabecalho, sql) in CONSULTAS.items():
        linhas = con.execute(sql).fetchall()
        with open(os.path.join(SAIDA, nome), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(cabecalho)
            w.writerows(linhas)
        print(f"{nome}: {len(linhas)} linhas")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
