# Armazenamento de químicos

Projeto da disciplina de Teoria da Computação. O objetivo é guardar todos os
químicos no **menor número de contêineres**, respeitando:

- **Listas:** cada químico `i` só pode ir para os contêineres da sua lista `L(i)`.
- **Conflitos:** químicos incompatíveis não podem ficar no mesmo contêiner.
- **Capacidade:** o peso total em cada contêiner é limitado a `C`.

É um problema de coloração em lista com capacidade: os químicos são os vértices,
os conflitos são as arestas e os contêineres são as cores.

## Instalação

Todo o código é em Python. Os testes foram feitos no Windows 11, com Python
3.12.3, PySCIPOpt 6.3.0 e SCIP 10.0.2.

```
pip install pyscipopt==6.3.0
```

O PySCIPOpt instalado pelo `pip` já traz o SCIP. Para gerar as tabelas e os
gráficos do relatório, instale também:

```
pip install numpy==2.2.4 matplotlib==3.11.2
```

Rode todos os comandos abaixo na pasta do projeto.

## Como rodar os testes do relatório

São 10 instâncias reais e 5 métodos, ou seja, 50 execuções. Cada uma tem limite
de 15 minutos, e roda uma de cada vez:

```
python rodar_testes.py
```
Os resultados vão para `resultados/reais_15min/`. Se algo interromper os testes,
**rode o mesmo comando de novo**. As execuções com resultado salvo são puladas, e
só a que estava em andamento recomeça do zero.

| Comando | O que faz |
|---|---|
| `python rodar_testes.py --listar` | Mostra o que falta, sem rodar nada |
| `python rodar_testes.py 1` | Usa 1 minuto por execução (teste rápido) |

Cada limite de tempo tem sua própria pasta. Com 1 minuto, por exemplo, os
resultados vão para `resultados/reais_1min/`. Para refazer uma execução, apague
o arquivo `.json` dela e rode o comando de novo.

Com a bateria de 15 minutos completa, gere as figuras e as tabelas do relatório:

```
python graficos.py
```

Esse script lê só `resultados/reais_15min/`. As figuras vão para
`relatorio/figuras/reais_*` e para
`relatorio/figuras/final_convergencia.*`), as tabelas para `relatorio/tabelas/reais_*` e a
linha do tempo de cada teste, em texto, para
`resultados/reais_15min/linha_do_tempo.md`.

Para compilar o relatório (`relatorio/ra248333-relatorio.tex`, com as
referências em `relatorio/referencias.bib`; precisa de um LaTeX instalado, como
o MiKTeX):

```
cd relatorio
pdflatex ra248333-relatorio.tex
bibtex ra248333-relatorio
pdflatex ra248333-relatorio.tex
pdflatex ra248333-relatorio.tex
```

O PDF sai como `relatorio/ra248333-relatorio.pdf`.

## Como rodar um teste só

```
python experimentos.py rodar <instância> <método> <segundos>
```

Por exemplo, para rodar o set covering em `real_n050` por até 60 segundos:

```
python experimentos.py rodar real_n050 set_covering 60
```

O resultado vai para `resultados/<instância>__<método>.json` e **substitui** o
arquivo que já existir com esse nome. Para salvar em outra pasta, defina
`EXP_PASTA` antes. No PowerShell:

```
$env:EXP_PASTA = "resultados/meu_teste"
python experimentos.py rodar real_n050 set_covering 60
Remove-Item Env:EXP_PASTA
```

Para ver o set covering rodada por rodada no terminal, sem salvar o resultado:

```
python set_covering.py real_n100 60
```

## Métodos

| Nome no comando | Método |
|---|---|
| `exato` | Formulação original (atribuição) resolvida pelo SCIP, sem solução inicial |
| `fo` | F&O original: janelas na ordem dos químicos mais restritos (menor `\|L(i)\|`) |
| `fo_mista` | F&O misto: cada químico restrito leva para a janela o contêiner inteiro em que está |
| `hibrido` | F&O misto por até 60 s. O SCIP começa da solução dele e usa o tempo restante |
| `set_covering` | Nova formulação, com geração de colunas |

- O `fo` e o `fo_mista` não provam que a solução é ótima, a não ser que a solução atinja o
  limitante simples `ceil(peso total / C)`.

O F&O e o `set_covering` começam de uma solução gulosa. Se o guloso falhar,
usam a primeira solução encontrada pelo SCIP.

## Instâncias

As **10 instâncias reais** usam químicos e conflitos do CAMEO Chemicals. As
listas, os pesos e as capacidades foram definidos no projeto, como explicado em
[dados/README.md](dados/README.md).

| Instância | Descrição |
|---|---|
| `real_n050`, `real_n100`, `real_n150`, `real_n300`, `real_n400` | De 50 a 400 químicos |
| `real_organico`, `real_inorganico` | Químicos de uma só família (150 químicos) |
| `real_cautela` | Pares marcados como `Caution` também são conflitos (150 químicos) |
| `real_cap_justa`, `real_cap_folga` | Capacidade de 30 kg e de 120 kg (150 químicos) |

Para ver as instâncias e as características de cada uma, use
`python experimentos.py listar`.

## O que fica salvo

Cada execução gera um `.json`. O `exato` e o `hibrido` também geram, na pasta
`logs/`, o log (`.log`) e as estatísticas (`.stats`) do SCIP. Os campos mais
importantes do `.json` são:

| Campo | Significado |
|---|---|
| `objetivo` | Número de contêineres da melhor solução |
| `dual_bound` | Limitante inferior, que deve ser arredondado para cima; nulo no `set_covering` se a geração de colunas não terminar (não existe no F&O) |
| `otimo_provado` | Se o método provou que a solução é ótima (não existe no F&O) |
| `erros` | Regras violadas pela solução; uma lista vazia (`[]`) indica que ela é válida. Pode não existir se não houver solução |
| `trajetoria` | Tempo e valor de cada solução melhor encontrada |
| `eventos` | O que aconteceu ao longo do tempo (no `exato`, no `hibrido` e no F&O) |
| `rodadas_log` | Tempo, valor do mestre e número de colunas de cada rodada (no `set_covering`) |

Nas `rodadas_log`, o valor do mestre **não é um limitante inferior** enquanto a
geração de colunas não terminar.

Os resultados podem variar entre computadores e entre execuções. Os métodos têm
limites de tempo, então um computador mais rápido pode encontrar outra solução
ou provar o ótimo mais cedo.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `fix_and_optimize.py` | Fix-and-Optimize (F&O) |
| `set_covering.py` | Nova formulação (set covering) |
| `instancias.py` | Cria as instâncias reais a partir dos dados do CAMEO |
| `experimentos.py` | Roda cada método e salva os resultados |
| `rodar_testes.py` | Roda todos os testes do relatório |
| `graficos.py` | Gera os gráficos, as tabelas e a linha do tempo (`resultados/reais_15min/linha_do_tempo.md`) das instâncias reais |
| `dados/` | Dados do CAMEO, instâncias reais e explicação das regras usadas |
| `resultados/` | Resultados dos testes |
| `relatorio/` | Relatório em LaTeX, figuras e tabelas |

As instâncias reais já estão em `dados/instancias/`, então
não é preciso gerá-las para rodar os testes.

## Repositório

Em razão do projeto ter sido feito individualmente, sempre na mesma máquina e eu não ter familiaridade com git, 
achei mais fácil realizar o projeto localmente e agora no final, como é pedido um repositório do projeto, mandar tudo de uma vez.
Portanto, não há um histórico de commits.
