"""
Roda os testes do relatório: 10 instâncias reais x 5 métodos, um de cada vez.

    python rodar_testes.py            # 15 minutos por execução
    python rodar_testes.py 1          # 1 minuto por execução (teste rápido)
    python rodar_testes.py --listar   # só mostra o que falta, sem rodar

Os resultados vão para resultados/reais_<minutos>min/. Execuções que já têm
resultado são puladas. Se algo interromper os testes, rode o mesmo comando de
novo: só a execução que estava em andamento recomeça do zero.
"""

import os
import subprocess
import sys
import time

INSTANCIAS = [
    "real_n050", "real_n100", "real_n150", "real_n300", "real_n400",
    "real_organico", "real_inorganico", "real_cautela",
    "real_cap_justa", "real_cap_folga",
]
METODOS = ["set_covering", "exato", "hibrido", "fo_mista"]
METODOS_NO_FIM = ["fo"]     # F&O original: roda depois de todos os outros


def main():
    projeto = os.path.dirname(os.path.abspath(__file__))
    numeros = [a for a in sys.argv[1:] if not a.startswith("--")]
    minutos = int(numeros[0]) if numeros else 15
    pasta = os.path.join(projeto, "resultados", f"reais_{minutos}min")

    tarefas = [(i, m) for i in INSTANCIAS for m in METODOS]
    tarefas += [(i, m) for i in INSTANCIAS for m in METODOS_NO_FIM]
    pendentes = [(i, m) for i, m in tarefas
                 if not os.path.exists(os.path.join(pasta, f"{i}__{m}.json"))]
    print(f"{len(tarefas) - len(pendentes)} de {len(tarefas)} execuções prontas, "
          f"{len(pendentes)} pendentes. Pasta: {pasta}")

    if "--listar" in sys.argv:
        for instancia, metodo in pendentes:
            print(" ", instancia, metodo)
        return

    # experimentos.py lê a pasta dos resultados desta variável de ambiente
    ambiente = {**os.environ, "EXP_PASTA": pasta, "PYTHONIOENCODING": "utf-8"}
    falhas = []
    for instancia, metodo in pendentes:
        print(f"[início] {instancia} {metodo} {time.strftime('%H:%M:%S')}", flush=True)
        r = subprocess.run([sys.executable, os.path.join(projeto, "experimentos.py"),
                            "rodar", instancia, metodo, str(minutos * 60)], env=ambiente)
        if r.returncode != 0:
            falhas.append((instancia, metodo))
            print(f"FALHOU: {instancia} {metodo}", flush=True)
    print("Fim.", f"Falhas: {falhas}" if falhas else "Nenhuma falha.")


if __name__ == "__main__":
    main()
