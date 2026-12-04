# Dados reais: CAMEO Chemicals

Dataset de químicos, grupos reativos e reações entre grupos, e as instâncias do
problema de armazenamento construídas com ele.

> **Uso somente acadêmico.** As regras de armazenamento usadas nas instâncias
> são simplificações e não servem para decidir como guardar produtos químicos
> de verdade.

## Origem

| | |
|---|---|
| Fonte | [CAMEO Chemicals](https://cameochemicals.noaa.gov/), da NOAA em parceria com a EPA (EUA) |
| Versão | 3.1.0 (banco de 16/05/2024) |
| Obtenção | Instalador oficial para Windows, na [página de download da NOAA](https://response.restoration.noaa.gov/cameochemicals)
| Autenticidade | Assinatura digital válida em nome de "NOAA's Office of Response and Restoration" |
| SHA-256 do instalador | `86cc651c4ddbfdc155b1f0a79c68295e71efa558db4ffaeb882aeb87cda0c919` |

## Arquivos em `cameo/`

| Arquivo | Linhas | Conteúdo |
|---|---:|---|
| `quimicos.csv` | 5.094 | ID no CAMEO e nome principal |
| `grupos.csv` | 68 | Grupos reativos |
| `quimico_grupo.csv` | 9.231 | Grupos de cada químico (de 1 a 8) |
| `reatividade_grupos.csv` | 2.346 | Todos os pares de grupos (68·69/2): compatibilidade, perigos e gases (separados por `\|`) |
| `tipos_perigo.csv` | 12 | Significado dos códigos de perigo (E = explosivo, T = tóxico etc.) |
| `perigos_especiais.csv` | 12 | Perigos especiais (inflamável, reativo com água etc.) |
| `quimico_perigo_especial.csv` | 3.193 | Perigos especiais de cada químico |

Para recriar os CSVs a partir do programa instalado:

```
python dados/construir_dataset.py <caminho>/cameo.sqlite
```

## Instâncias em `instancias/`

Geradas por `python instancias.py`, com seeds fixas.

### O que vem dos dados

- **Químicos, grupos e perigos especiais.** Cada instância usa uma amostra
  aleatória de químicos, com seed fixa.
- **Conflitos.** Dois químicos conflitam se algum par de seus grupos for
  `Incompatible`. Em `real_cautela`, `Caution` também conta. Nenhum conflito é
  criado nem removido.

### Hipóteses de modelagem

- **Proteções exigidas** (definidas a partir de dados do CAMEO):

  | Característica | Proteção |
  |---|---|
  | Altamente inflamável | `inflamavel` |
  | Explosivo ou se decompõe com calor | `reforcado` |
  | Reativo com água | `seco` |
  | Reativo com ar ou pirofórico | `inerte` |
  | Radioativo | `blindado` |
  | Ácido forte ou base forte | `corrosivo` |

- **Listas L(i).** Existem 8 tipos de contêiner, cada um com suas proteções. O
  contêiner k entra em L(i) se oferecer todas as proteções que o químico exige e
  no máximo uma a mais. Se nenhum tipo atender a esse limite, valem os tipos com
  a menor sobra possível.
- **Pesos e capacidade.** O CAMEO não traz quantidades. Cada químico recebe uma
  embalagem sorteada de 1, 2, 5, 10 ou 20 kg. A capacidade padrão é de 60 kg.
- **Número de contêineres.** Um algoritmo guloso aloca todos os químicos e
  define quantos contêineres de cada tipo são necessários. Depois, são somados
  20% de cada tipo, com arredondamento para cima. A alocação do guloso fica
  salva em `certificado_viabilidade` só para provar que a instância é viável,
  os métodos comparados não a recebem.

### Catálogo

| Instância | Variação |
|---|---|
| `real_n050` a `real_n400` | Tamanho: 50, 100, 150, 300 e 400 químicos |
| `real_organico`, `real_inorganico` | Químicos de uma só família (n = 150) |
| `real_cautela` | `Caution` também conta como conflito (n = 150) |
| `real_cap_justa`, `real_cap_folga` | Capacidade de 30 kg e 120 kg (n = 150) |

`real_cautela`, `real_cap_justa` e `real_cap_folga` usam os mesmos químicos e
pesos de `real_n150`. O conjunto de contêineres é recalculado em cada uma,
porque depende dos conflitos e da capacidade.

