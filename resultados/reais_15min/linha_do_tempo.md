# Linha do tempo dos testes nas instâncias reais (15 min)

Gerado por `graficos.py` a partir de `resultados/reais_15min/`.
Os tempos contam desde o início de cada execução. No híbrido, a fase 1 é o
F&O misto e a fase 2 é o SCIP. Os limitantes já estão arredondados para cima.
No set covering, o valor do mestre só vira limitante quando a geração termina.

## real_n050

**Set covering**
- 0.0 s: solução inicial com 19 contêineres (guloso)
- 0.1 s: rodada 1 da geração de colunas, mestre = 19.00, 136 colunas (o mestre ainda não é limitante)
- 0.1 s: rodada 4 da geração de colunas, mestre = 19.00, 158 colunas (o mestre ainda não é limitante)
- 0.1 s: rodada 8 da geração de colunas, mestre = 19.00, 172 colunas (o mestre ainda não é limitante)
- 0.2 s: rodada 12 da geração de colunas, mestre = 19.00, 184 colunas (o mestre ainda não é limitante)
- 0.2 s: rodada 15 da geração de colunas, mestre = 18.00, 206 colunas
- 0.2 s: geração terminou após 15 rodadas; limitante inferior = 18
- 0.2 s: nova solução com 18 contêineres
- 0.2 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 0.1 s: fim do pré-processamento, limitante = 3
- 0.1 s: nova solução com 20 contêineres (1 nó)
- 0.1 s: 1º LP da raiz resolvido, limitante = 13
- 1.3 s: limitante inferior sobe para 14 (1 nó)
- 1.6 s: limitante inferior sobe para 15 (1 nó)
- 1.6 s: limitante inferior sobe para 17 (1 nó)
- 1.8 s: nova solução com 19 contêineres (1 nó)
- 2.6 s: fim do nó raiz, começa a árvore de busca
- 2.8 s: nova solução com 18 contêineres (21 nós)
- 3.5 s: limitante inferior sobe para 18 (90 nós)
- 3.5 s: fim (ótimo provado): 18 contêineres, limitante 18, 90 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 19 (guloso)
- 0.7 s: [F&O] janela melhorou de 19 para 18
- 22 s: [F&O] fim da fase 1 com 18 contêineres
- 22 s: [SCIP] começa com a solução do F&O
- 23 s: fim do pré-processamento, limitante = 3
- 23 s: 1º LP da raiz resolvido, limitante = 13
- 24 s: limitante inferior sobe para 14 (1 nó)
- 24 s: limitante inferior sobe para 15 (1 nó)
- 24 s: limitante inferior sobe para 16 (1 nó)
- 24 s: limitante inferior sobe para 17 (1 nó)
- 25 s: limitante inferior sobe para 18 (1 nó)
- 25 s: fim (ótimo provado): 18 contêineres, limitante 18, 1 nó

**F&O misto**
- 0.0 s: solução inicial com 19 contêineres (guloso)
- 0.6 s: janela da passada 1 (25 químicos) melhorou de 19 para 18
- 9.2 s: reinício
- 13 s: reinício
- 16 s: reinício
- 19 s: fim (reinícios sem melhoria), 67 janelas resolvidas, 18 contêineres

**F&O original**
- 0.0 s: solução inicial com 19 contêineres (guloso)
- 0.8 s: janela da passada 2 (25 químicos) melhorou de 19 para 18
- 3.9 s: reinício
- 6.6 s: reinício
- 9.6 s: reinício
- 14 s: fim (reinícios sem melhoria), 30 janelas resolvidas, 18 contêineres

## real_n100

**Set covering**
- 0.0 s: solução inicial com 28 contêineres (guloso)
- 0.1 s: rodada 1 da geração de colunas, mestre = 28.00, 358 colunas (o mestre ainda não é limitante)
- 0.3 s: rodada 12 da geração de colunas, mestre = 28.00, 432 colunas (o mestre ainda não é limitante)
- 0.5 s: rodada 24 da geração de colunas, mestre = 28.00, 484 colunas (o mestre ainda não é limitante)
- 0.9 s: rodada 35 da geração de colunas, mestre = 27.74, 567 colunas (o mestre ainda não é limitante)
- 1.3 s: rodada 46 da geração de colunas, mestre = 27.62, 702 colunas
- 1.3 s: geração terminou após 46 rodadas; limitante inferior = 28
- modelo final não usado: a solução inicial já era igual ao limitante

**Exato (SCIP)**
- 0.3 s: fim do pré-processamento, limitante = 4
- 0.3 s: nova solução com 33 contêineres (1 nó)
- 0.5 s: 1º LP da raiz resolvido, limitante = 16
- 8.8 s: nova solução com 32 contêineres (1 nó)
- 15 s: fim do nó raiz, começa a árvore de busca
- 25 s: nova solução com 31 contêineres (26 nós)
- 31 s: nova solução com 30 contêineres (45 nós)
- 49 s: nova solução com 29 contêineres (237 nós)
- 70 s: nova solução com 28 contêineres (437 nós)
- 146 s: limitante inferior sobe para 17 (1141 nós)
- 190 s: limitante inferior sobe para 18 (1911 nós)
- 284 s: limitante inferior sobe para 19 (4851 nós)
- 900 s: fim (limite de tempo): 28 contêineres, limitante 19, 29185 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 28 (guloso)
- 60 s: [F&O] fim da fase 1 com 28 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 61 s: fim do pré-processamento, limitante = 4
- 61 s: 1º LP da raiz resolvido, limitante = 16
- 70 s: limitante inferior sobe para 18 (1 nó)
- 70 s: limitante inferior sobe para 19 (1 nó)
- 73 s: limitante inferior sobe para 21 (1 nó)
- 73 s: limitante inferior sobe para 23 (1 nó)
- 79 s: limitante inferior sobe para 24 (1 nó)
- 79 s: fim do nó raiz, começa a árvore de busca
- 128 s: limitante inferior sobe para 25 (411 nós)
- 900 s: fim (limite de tempo): 28 contêineres, limitante 25, 29796 nós

**F&O misto**
- 0.0 s: solução inicial com 28 contêineres (guloso)
- 61 s: reinício
- 101 s: reinício
- 152 s: fim (reinícios sem melhoria), 91 janelas resolvidas, 28 contêineres

**F&O original**
- 0.0 s: solução inicial com 28 contêineres (guloso)
- 64 s: reinício
- 90 s: reinício
- 108 s: fim (reinícios sem melhoria), 23 janelas resolvidas, 28 contêineres

## real_n150

**Set covering**
- 0.0 s: solução inicial com 34 contêineres (guloso)
- 0.1 s: rodada 1 da geração de colunas, mestre = 34.00, 487 colunas (o mestre ainda não é limitante)
- 0.7 s: rodada 13 da geração de colunas, mestre = 33.50, 711 colunas (o mestre ainda não é limitante)
- 4.1 s: rodada 25 da geração de colunas, mestre = 31.76, 1488 colunas (o mestre ainda não é limitante)
- 14 s: rodada 37 da geração de colunas, mestre = 31.11, 2130 colunas (o mestre ainda não é limitante)
- 23 s: rodada 49 da geração de colunas, mestre = 31.02, 2323 colunas
- 23 s: geração terminou após 49 rodadas; limitante inferior = 32
- 23 s: nova solução com 33 contêineres
- 29 s: nova solução com 32 contêineres
- 29 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 0.7 s: fim do pré-processamento, limitante = 3
- 1.2 s: 1º LP da raiz resolvido, limitante = 24
- 58 s: fim do nó raiz, começa a árvore de busca
- 141 s: nova solução com 39 contêineres (113 nós)
- 153 s: nova solução com 38 contêineres (137 nós)
- 154 s: nova solução com 37 contêineres (139 nós)
- 155 s: nova solução com 36 contêineres (146 nós)
- 155 s: nova solução com 33 contêineres (154 nós)
- 190 s: nova solução com 32 contêineres (382 nós)
- 899 s: fim (limite de tempo): 32 contêineres, limitante 24, 846 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 34 (guloso)
- 44 s: [F&O] janela melhorou de 34 para 33
- 59 s: [F&O] janela melhorou de 33 para 32
- 60 s: [F&O] fim da fase 1 com 32 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 61 s: fim do pré-processamento, limitante = 3
- 62 s: 1º LP da raiz resolvido, limitante = 24
- 96 s: fim do nó raiz, começa a árvore de busca
- 900 s: fim (limite de tempo): 32 contêineres, limitante 24, 2384 nós

**F&O misto**
- 0.0 s: solução inicial com 34 contêineres (guloso)
- 41 s: janela da passada 1 (74 químicos) melhorou de 34 para 33
- 56 s: janela da passada 1 (75 químicos) melhorou de 33 para 32
- 812 s: reinício
- 900 s: fim (limite de tempo), 115 janelas resolvidas, 32 contêineres

**F&O original**
- 0.0 s: solução inicial com 34 contêineres (guloso)
- 19 s: janela da passada 1 (75 químicos) melhorou de 34 para 33
- 94 s: reinício
- 151 s: reinício
- 216 s: janela da passada 12 (113 químicos) melhorou de 33 para 32
- 276 s: reinício
- 383 s: reinício
- 449 s: reinício
- 545 s: fim (reinícios sem melhoria), 59 janelas resolvidas, 32 contêineres

## real_n300

**Set covering**
- 0.0 s: solução inicial com 63 contêineres (guloso)
- 0.6 s: rodada 1 da geração de colunas, mestre = 63.00, 1059 colunas (o mestre ainda não é limitante)
- 4.2 s: rodada 13 da geração de colunas, mestre = 62.00, 1570 colunas (o mestre ainda não é limitante)
- 8.2 s: rodada 25 da geração de colunas, mestre = 61.77, 1959 colunas (o mestre ainda não é limitante)
- 22 s: rodada 37 da geração de colunas, mestre = 60.16, 3196 colunas (o mestre ainda não é limitante)
- 49 s: rodada 48 da geração de colunas, mestre = 59.75, 3948 colunas
- 49 s: geração terminou após 48 rodadas; limitante inferior = 60
- 49 s: nova solução com 61 contêineres
- 56 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 10 s: fim do pré-processamento, limitante = 9
- 18 s: 1º LP da raiz resolvido, limitante = 44
- 900 s: fim (limite de tempo): sem solução, limitante 44, 1 nó, ainda no nó raiz

**Híbrido**
- 0.0 s: [F&O] solução inicial com 63 (guloso)
- 60 s: [F&O] fim da fase 1 com 63 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 69 s: fim do pré-processamento, limitante = 9
- 77 s: 1º LP da raiz resolvido, limitante = 44
- 900 s: fim (limite de tempo): 63 contêineres, limitante 44, 1 nó, ainda no nó raiz

**F&O misto**
- 0.0 s: solução inicial com 63 contêineres (guloso)
- 335 s: janela da passada 2 (120 químicos) melhorou de 63 para 62
- 901 s: fim (limite de tempo), 72 janelas resolvidas, 62 contêineres

**F&O original**
- 0.0 s: solução inicial com 63 contêineres (guloso)
- 67 s: janela da passada 2 (120 químicos) melhorou de 63 para 62
- 357 s: reinício
- 567 s: reinício
- 677 s: reinício
- 833 s: fim (reinícios sem melhoria), 68 janelas resolvidas, 62 contêineres

## real_n400

**Set covering**
- 0.0 s: solução inicial com 70 contêineres (guloso)
- 0.6 s: rodada 1 da geração de colunas, mestre = 70.00, 1377 colunas (o mestre ainda não é limitante)
- 16 s: rodada 17 da geração de colunas, mestre = 69.08, 3051 colunas (o mestre ainda não é limitante)
- 90 s: rodada 34 da geração de colunas, mestre = 68.09, 6755 colunas (o mestre ainda não é limitante)
- 317 s: rodada 50 da geração de colunas, mestre = 66.29, 11125 colunas (o mestre ainda não é limitante)
- 631 s: rodada 66 da geração de colunas, mestre = 64.82, 14835 colunas (o mestre ainda não é limitante)
- 631 s: geração interrompida pelo tempo após 66 rodadas; sem limitante
- 731 s: nova solução com 69 contêineres
- 731 s: nova solução com 68 contêineres
- 901 s: fim do modelo final (limite de tempo)

**Exato (SCIP)**
- 16 s: fim do pré-processamento, limitante = 5
- 43 s: 1º LP da raiz resolvido, limitante = 58
- 900 s: fim (limite de tempo): sem solução, limitante 58, 1 nó, ainda no nó raiz

**Híbrido**
- 0.0 s: [F&O] solução inicial com 70 (guloso)
- 30 s: [F&O] janela melhorou de 70 para 69
- 61 s: [F&O] fim da fase 1 com 69 contêineres
- 61 s: [SCIP] começa com a solução do F&O
- 78 s: fim do pré-processamento, limitante = 5
- 104 s: 1º LP da raiz resolvido, limitante = 58
- 901 s: fim (limite de tempo): 69 contêineres, limitante 58, 1 nó, ainda no nó raiz

**F&O misto**
- 0.0 s: solução inicial com 70 contêineres (guloso)
- 30 s: janela da passada 1 (120 químicos) melhorou de 70 para 69
- 901 s: fim (limite de tempo), 85 janelas resolvidas, 69 contêineres

**F&O original**
- 0.0 s: solução inicial com 70 contêineres (guloso)
- 103 s: janela da passada 2 (120 químicos) melhorou de 70 para 69
- 149 s: janela da passada 2 (120 químicos) melhorou de 69 para 68
- 294 s: reinício
- 440 s: reinício
- 675 s: reinício
- 803 s: fim (reinícios sem melhoria), 72 janelas resolvidas, 68 contêineres

## real_organico

**Set covering**
- 0.0 s: solução inicial com 23 contêineres (guloso)
- 0.1 s: rodada 1 da geração de colunas, mestre = 23.00, 414 colunas (o mestre ainda não é limitante)
- 1.5 s: rodada 14 da geração de colunas, mestre = 23.00, 946 colunas (o mestre ainda não é limitante)
- 8.3 s: rodada 27 da geração de colunas, mestre = 23.00, 2002 colunas (o mestre ainda não é limitante)
- 26 s: rodada 40 da geração de colunas, mestre = 22.67, 3047 colunas (o mestre ainda não é limitante)
- 36 s: rodada 52 da geração de colunas, mestre = 22.60, 3473 colunas
- 36 s: geração terminou após 52 rodadas; limitante inferior = 23
- modelo final não usado: a solução inicial já era igual ao limitante

**Exato (SCIP)**
- 0.4 s: fim do pré-processamento, limitante = 3
- 0.5 s: nova solução com 29 contêineres (1 nó)
- 0.9 s: 1º LP da raiz resolvido, limitante = 23
- 20 s: fim do nó raiz, começa a árvore de busca
- 24 s: nova solução com 27 contêineres (15 nós)
- 24 s: nova solução com 26 contêineres (15 nós)
- 28 s: nova solução com 25 contêineres (21 nós)
- 34 s: nova solução com 23 contêineres (90 nós)
- 34 s: fim (ótimo provado): 23 contêineres, limitante 23, 90 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 23 (guloso)
- 60 s: [F&O] fim da fase 1 com 23 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 61 s: fim do pré-processamento, limitante = 3
- 61 s: 1º LP da raiz resolvido, limitante = 23
- 61 s: fim do nó raiz, começa a árvore de busca
- 61 s: fim (ótimo provado): 23 contêineres, limitante 23, 1 nó

**F&O misto**
- 0.0 s: solução inicial com 23 contêineres (guloso)
- 237 s: reinício
- 493 s: reinício
- 649 s: fim (reinícios sem melhoria), 113 janelas resolvidas, 23 contêineres

**F&O original**
- 0.0 s: solução inicial com 23 contêineres (guloso)
- 88 s: reinício
- 135 s: reinício
- 169 s: fim (reinícios sem melhoria), 23 janelas resolvidas, 23 contêineres

## real_inorganico

**Set covering**
- 0.0 s: solução inicial com 46 contêineres (guloso)
- 0.3 s: rodada 1 da geração de colunas, mestre = 46.00, 446 colunas (o mestre ainda não é limitante)
- 0.8 s: rodada 10 da geração de colunas, mestre = 46.00, 541 colunas (o mestre ainda não é limitante)
- 2.1 s: rodada 20 da geração de colunas, mestre = 43.79, 818 colunas (o mestre ainda não é limitante)
- 10 s: rodada 30 da geração de colunas, mestre = 42.65, 1496 colunas (o mestre ainda não é limitante)
- 13 s: rodada 39 da geração de colunas, mestre = 42.36, 1565 colunas
- 13 s: geração terminou após 39 rodadas; limitante inferior = 43
- 13 s: nova solução com 45 contêineres
- 13 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 7.4 s: fim do pré-processamento, limitante = 11
- 7.5 s: nova solução com 52 contêineres (1 nó)
- 8.0 s: 1º LP da raiz resolvido, limitante = 31
- 74 s: fim do nó raiz, começa a árvore de busca
- 114 s: nova solução com 51 contêineres (36 nós)
- 128 s: nova solução com 50 contêineres (48 nós)
- 146 s: nova solução com 46 contêineres (75 nós)
- 175 s: nova solução com 45 contêineres (261 nós)
- 900 s: fim (limite de tempo): 45 contêineres, limitante 31, 3529 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 46 (guloso)
- 49 s: [F&O] janela melhorou de 46 para 45
- 60 s: [F&O] fim da fase 1 com 45 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 69 s: fim do pré-processamento, limitante = 11
- 69 s: 1º LP da raiz resolvido, limitante = 31
- 153 s: fim do nó raiz, começa a árvore de busca
- 701 s: limitante inferior sobe para 32 (1 nó)
- 899 s: fim (limite de tempo): 45 contêineres, limitante 32, 947 nós

**F&O misto**
- 0.0 s: solução inicial com 46 contêineres (guloso)
- 48 s: janela da passada 1 (75 químicos) melhorou de 46 para 45
- 491 s: reinício
- 693 s: reinício
- 900 s: fim (limite de tempo), 87 janelas resolvidas, 45 contêineres

**F&O original**
- 0.0 s: solução inicial com 46 contêineres (guloso)
- 36 s: janela da passada 1 (74 químicos) melhorou de 46 para 45
- 141 s: reinício
- 213 s: reinício
- 285 s: reinício
- 352 s: fim (reinícios sem melhoria), 30 janelas resolvidas, 45 contêineres

## real_cautela

**Set covering**
- 0.0 s: solução inicial com 64 contêineres (guloso)
- 0.4 s: rodada 1 da geração de colunas, mestre = 64.00, 494 colunas (o mestre ainda não é limitante)
- 2.1 s: rodada 9 da geração de colunas, mestre = 63.00, 628 colunas (o mestre ainda não é limitante)
- 3.7 s: rodada 17 da geração de colunas, mestre = 62.80, 709 colunas (o mestre ainda não é limitante)
- 8.1 s: rodada 25 da geração de colunas, mestre = 61.56, 938 colunas (o mestre ainda não é limitante)
- 10 s: rodada 33 da geração de colunas, mestre = 61.33, 1014 colunas
- 10 s: geração terminou após 33 rodadas; limitante inferior = 62
- 10 s: nova solução com 62 contêineres
- 10 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 3.0 s: fim do pré-processamento, limitante = 6
- 3.4 s: nova solução com 72 contêineres (1 nó)
- 5.5 s: 1º LP da raiz resolvido, limitante = 26
- 183 s: fim do nó raiz, começa a árvore de busca
- 195 s: limitante inferior sobe para 27 (15 nós)
- 738 s: limitante inferior sobe para 28 (136 nós)
- 900 s: fim (limite de tempo): 72 contêineres, limitante 28, 181 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 64 (guloso)
- 61 s: [F&O] fim da fase 1 com 64 contêineres
- 61 s: [SCIP] começa com a solução do F&O
- 64 s: fim do pré-processamento, limitante = 6
- 68 s: 1º LP da raiz resolvido, limitante = 26
- 240 s: fim do nó raiz, começa a árvore de busca
- 244 s: limitante inferior sobe para 27 (9 nós)
- 661 s: limitante inferior sobe para 28 (401 nós)
- 901 s: fim (limite de tempo): 64 contêineres, limitante 28, 792 nós

**F&O misto**
- 0.0 s: solução inicial com 64 contêineres (guloso)
- 20 s: janela da passada 1 (75 químicos) melhorou de 64 para 63
- 667 s: reinício
- 835 s: reinício
- 871 s: janela da passada 11 (75 químicos) melhorou de 63 para 62
- 900 s: fim (limite de tempo), 90 janelas resolvidas, 62 contêineres

**F&O original**
- 0.0 s: solução inicial com 64 contêineres (guloso)
- 21 s: janela da passada 1 (75 químicos) melhorou de 64 para 63
- 143 s: reinício
- 295 s: reinício
- 409 s: reinício
- 490 s: fim (reinícios sem melhoria), 39 janelas resolvidas, 63 contêineres

## real_cap_justa

**Set covering**
- 0.0 s: solução inicial com 47 contêineres (guloso)
- 0.1 s: rodada 1 da geração de colunas, mestre = 47.00, 508 colunas (o mestre ainda não é limitante)
- 1.5 s: rodada 11 da geração de colunas, mestre = 46.50, 986 colunas (o mestre ainda não é limitante)
- 11 s: rodada 21 da geração de colunas, mestre = 43.51, 2018 colunas (o mestre ainda não é limitante)
- 41 s: rodada 31 da geração de colunas, mestre = 42.51, 2620 colunas (o mestre ainda não é limitante)
- 71 s: rodada 41 da geração de colunas, mestre = 42.43, 2729 colunas
- 71 s: geração terminou após 41 rodadas; limitante inferior = 43
- 72 s: nova solução com 44 contêineres
- 82 s: nova solução com 43 contêineres
- 82 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 1.0 s: fim do pré-processamento, limitante = 4
- 1.1 s: nova solução com 54 contêineres (1 nó)
- 2.3 s: 1º LP da raiz resolvido, limitante = 41
- 43 s: nova solução com 53 contêineres (1 nó)
- 50 s: fim do nó raiz, começa a árvore de busca
- 139 s: nova solução com 49 contêineres (75 nós)
- 226 s: nova solução com 47 contêineres (167 nós)
- 292 s: nova solução com 46 contêineres (211 nós)
- 900 s: fim (limite de tempo): 46 contêineres, limitante 41, 980 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 47 (guloso)
- 14 s: [F&O] janela melhorou de 47 para 46
- 60 s: [F&O] fim da fase 1 com 46 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 61 s: fim do pré-processamento, limitante = 4
- 63 s: 1º LP da raiz resolvido, limitante = 41
- 128 s: fim do nó raiz, começa a árvore de busca
- 321 s: nova solução com 45 contêineres (421 nós)
- 336 s: nova solução com 44 contêineres (502 nós)
- 899 s: fim (limite de tempo): 44 contêineres, limitante 41, 1485 nós

**F&O misto**
- 0.0 s: solução inicial com 47 contêineres (guloso)
- 14 s: janela da passada 1 (75 químicos) melhorou de 47 para 46
- 119 s: janela da passada 1 (62 químicos) melhorou de 46 para 45
- 195 s: janela da passada 2 (75 químicos) melhorou de 45 para 44
- 411 s: reinício
- 573 s: reinício
- 884 s: reinício
- 900 s: fim (limite de tempo), 78 janelas resolvidas, 44 contêineres

**F&O original**
- 0.0 s: solução inicial com 47 contêineres (guloso)
- 14 s: janela da passada 1 (75 químicos) melhorou de 47 para 46
- 44 s: janela da passada 1 (74 químicos) melhorou de 46 para 44
- 134 s: reinício
- 149 s: janela da passada 5 (75 químicos) melhorou de 44 para 43
- 274 s: reinício
- 364 s: reinício
- 444 s: reinício
- 524 s: fim (reinícios sem melhoria), 39 janelas resolvidas, 43 contêineres

## real_cap_folga

**Set covering**
- 0.0 s: solução inicial com 33 contêineres (guloso)
- 0.2 s: rodada 1 da geração de colunas, mestre = 33.00, 479 colunas (o mestre ainda não é limitante)
- 0.8 s: rodada 17 da geração de colunas, mestre = 33.00, 581 colunas (o mestre ainda não é limitante)
- 1.5 s: rodada 34 da geração de colunas, mestre = 32.00, 707 colunas (o mestre ainda não é limitante)
- 2.7 s: rodada 51 da geração de colunas, mestre = 31.00, 1004 colunas (o mestre ainda não é limitante)
- 3.4 s: rodada 67 da geração de colunas, mestre = 31.00, 1131 colunas
- 3.4 s: geração terminou após 67 rodadas; limitante inferior = 31
- 3.5 s: nova solução com 31 contêineres
- 3.5 s: fim do modelo final (resolvido até o fim)

**Exato (SCIP)**
- 0.6 s: fim do pré-processamento, limitante = 3
- 0.8 s: nova solução com 41 contêineres (1 nó)
- 0.8 s: nova solução com 40 contêineres (1 nó)
- 0.9 s: 1º LP da raiz resolvido, limitante = 16
- 24 s: nova solução com 39 contêineres (1 nó)
- 32 s: fim do nó raiz, começa a árvore de busca
- 81 s: nova solução com 32 contêineres (32 nós)
- 167 s: limitante inferior sobe para 17 (181 nós)
- 458 s: limitante inferior sobe para 18 (1751 nós)
- 755 s: limitante inferior sobe para 19 (1 nó)
- 758 s: limitante inferior sobe para 20 (1 nó)
- 760 s: limitante inferior sobe para 21 (1 nó)
- 763 s: limitante inferior sobe para 25 (1 nó)
- 779 s: limitante inferior sobe para 26 (1 nó)
- 794 s: limitante inferior sobe para 27 (1 nó)
- 804 s: limitante inferior sobe para 28 (1 nó)
- 899 s: fim (limite de tempo): 32 contêineres, limitante 28, 6 nós

**Híbrido**
- 0.0 s: [F&O] solução inicial com 33 (guloso)
- 4.2 s: [F&O] janela melhorou de 33 para 32
- 48 s: [F&O] janela melhorou de 32 para 31
- 60 s: [F&O] fim da fase 1 com 31 contêineres
- 60 s: [SCIP] começa com a solução do F&O
- 61 s: fim do pré-processamento, limitante = 3
- 62 s: 1º LP da raiz resolvido, limitante = 16
- 91 s: fim do nó raiz, começa a árvore de busca
- 104 s: limitante inferior sobe para 17 (10 nós)
- 203 s: limitante inferior sobe para 18 (651 nós)
- 281 s: limitante inferior sobe para 19 (1181 nós)
- 703 s: limitante inferior sobe para 20 (1 nó)
- 731 s: limitante inferior sobe para 21 (1 nó)
- 735 s: limitante inferior sobe para 22 (1 nó)
- 736 s: limitante inferior sobe para 25 (1 nó)
- 742 s: limitante inferior sobe para 26 (1 nó)
- 756 s: limitante inferior sobe para 27 (1 nó)
- 782 s: limitante inferior sobe para 28 (1 nó)
- 844 s: limitante inferior sobe para 29 (1 nó)
- 900 s: fim (limite de tempo): 31 contêineres, limitante 29, 1 nó

**F&O misto**
- 0.0 s: solução inicial com 33 contêineres (guloso)
- 4.1 s: janela da passada 1 (75 químicos) melhorou de 33 para 32
- 48 s: janela da passada 2 (75 químicos) melhorou de 32 para 31
- 160 s: reinício
- 298 s: reinício
- 359 s: reinício
- 420 s: fim (reinícios sem melhoria), 278 janelas resolvidas, 31 contêineres

**F&O original**
- 0.0 s: solução inicial com 33 contêineres (guloso)
- 0.9 s: janela da passada 1 (75 químicos) melhorou de 33 para 32
- 51 s: reinício
- 78 s: reinício
- 108 s: reinício
- 137 s: fim (reinícios sem melhoria), 27 janelas resolvidas, 32 contêineres
