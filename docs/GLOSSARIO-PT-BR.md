# Glossário PT-BR

Termos canônicos para a tradução das quests do GregTech Leisure em português
brasileiro. A ideia é simples: o mesmo conceito sempre com o mesmo nome, em
todas as versões. Quando um texto novo trouxer um termo que não está aqui,
traduza, adicione a linha neste arquivo no mesmo pull request e use a forma
registrada dali em diante.

Os termos abaixo foram levantados do uso atual nas versões recentes
(Enhanced 4.0, Enhanced 3.9.5 e GTL 11th). Onde o uso atual está dividido
entre duas formas, a coluna "Evitar" mostra a variante que deve sumir aos
poucos, em correções oportunistas, sem PR gigante só de renomeação.

## Princípios

- Traduza o sentido, não palavra por palavra. Frase que soa como tradução
  automática deve ser reescrita.
- Nome de item, bloco e máquina segue o nome que o jogador vê no jogo. Se o
  mod não tem tradução PT-BR, mantenha o nome em inglês em vez de inventar
  um nome que não existe na interface.
- Preserve códigos de formatação (`&a`, `§6`, `&l`), placeholders, números
  e unidades exatamente como estão.
- Não traduza IDs (`gtceu:machine`), comandos, chaves de idioma
  (`quest.gtlcore...`) nem valores numéricos.

## Não traduzir

| Termo | Observação |
|---|---|
| ULV, LV, MV, HV, EV, IV, LuV, ZPM, UV, UHV, UEV, UIV, UXV, OpV, MAX | Tiers de tensão do GregTech |
| EU/t, FE/t, EU, FE | Unidades de energia |
| GregTech, GregTech Leisure, GTL, AE2, ME, KubeJS | Nomes de mods e sistemas |
| Nick de contribuidor e patrocinador | Capítulo de créditos mantém os nomes originais, inclusive em chinês |
| Glifos de materiais (鿫, 鿏, 鿭, 鿔, 锘, 铹) | Símbolos intencionais de materiais e elementos |
| Nomes de mapeamento (聚爆, 电路装配, 超时空, 电路组装) | Precisam ser digitados exatamente assim no fornecedor de padrões; mantenha o termo em chinês com a tradução ao lado |

## Termos canônicos

| Chinês / inglês | PT-BR | Evitar |
|---|---|---|
| 样板供应器 / pattern provider | fornecedor de padrões | provedor de padrões, conjunto de padrões |
| 样板 / pattern | padrão | molde, template |
| 仓室 / hatch | compartimento | escotilha, hatch |
| 多方块 / multiblock | multibloco | multi-bloco, estrutura múltipla |
| 超频 / overclock | overclock | sobreclock |
| 无损超频 / lossless overclock | overclock sem perdas | overclock perfeito |
| 装配线 / assembly line | linha de montagem | linha de assemblagem |
| 组装机 / assembler | montador | assembler (exceto nome do bloco no jogo) |
| 电路 / circuit | circuito | placa de circuito (quando é o item circuito) |
| 锭 / ingot | lingote | ingote |
| 板 / plate | placa | chapa |
| 线 / wire | fio | arame |
| 线缆 / cable | cabo | cabeamento |
| 管道 / pipe | tubo | cano |
| 储罐 / tank | tanque | reservatório (exceto nome do bloco) |
| 流体 / fluid | fluido | líquido (quando inclui gases) |
| 矿石 / ore | minério | minério bruto (só para raw ore) |
| 粉 / dust | pó | poeira |
| 抽奖 / raffle | sorteio | rifa, loteria |
| 奖励 / reward | recompensa | prêmio |
| 任务 / quest | quest | missão (quest é o termo do FTB Quests) |
| 章节 / chapter | capítulo | aba |
| 数据库 / database | banco de dados | base de dados |
| 配方 / recipe | receita | fórmula |
| 熔炉 / furnace | fornalha | forno (exceto nome do bloco) |
| 高炉 / blast furnace | alto-forno | fornalha de explosão |
| 反应釜 / reactor | reator | caldeira de reação |
| 离心机 / centrifuge | centrífuga | — |
| 电解 / electrolysis | eletrólise | — |
| 蒸馏 / distillation | destilação | — |
| 蒸汽 / steam | vapor | steam |
| 电压 / voltage | tensão | voltagem |
| 机器 / machine | máquina | maquinário |
| 原初模块 / primordial module | módulo primordial | módulo primitivo |
| 世线 / worldline | linha mundial | linha do mundo |
| 货币 / currency | moeda | dinheiro |
| 线程 / thread | fio | thread (exceto contexto de programação) |
| 终局 / endgame | endgame | jogo final |
| 覆盖板 / cover | placa de cobertura | capa |
| 代理 / proxy | proxy | procurador |
| 共鸣核心 / resonance core | núcleo de ressonância | — |
| 可编程 / programmable | programável | — |
| 随机 / random | aleatório | randômico |

## Estilo

- Frases curtas e diretas, no imperativo quando é instrução:
  "Coloque um cristal do End na máquina", não "Você deve colocar...".
- Números com vírgula decimal em texto corrido (`0,4`), mantendo o ponto
  quando faz parte de valor de configuração ou ID.
- "Você" implícito; evite "o jogador deve" fora de texto de lore.
- Título de quest sem ponto final. Descrição com pontuação normal.
- Ao citar um nome de mapeamento, escreva o termo em chinês e a tradução
  entre parênteses na primeira ocorrência: 聚爆 (implosão).
