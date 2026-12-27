# Pesquisa: cabos, slots, grupos e ativadores (27/12/2026)

`lido` = abri a página e a frase está lá. `resumo` = só li o resumo do artigo. `busca` = só vi no resultado da busca. **Conclusão** é sempre minha.
Não repete o que já está em [PESQUISA_VJ_TMUX.md](../prototipos-painel/PESQUISA_VJ_TMUX.md).

## Regras que saíram daqui

| # | Regra | De onde | Força |
|---|---|---|---|
| 1 | Vizinho com vizinho: cabo reto | continuidade, reto × curvo (1) | boa |
| 2 | Cruzou, que seja perto de 90° e sem emenda à vista | ângulo (1), esquema elétrico (6) | boa |
| 3 | Clicar numa caixa acende os cabos dela; passar o mouse no cabo acende as duas pontas | cables.gl, Unreal (2) | prática comum |
| 4 | Cabo longo pode apagar no meio, desde que volte inteiro no foco | cables.gl (2), cabos parciais (1) | média |
| 5 | Todo arrasto tem um jeito só de clique | dragging (5), WCAG 2.5.7 | boa |
| 6 | Alvo de 24 px, mesmo com símbolo menor | WCAG 2.5.8 (5) | norma |
| 7 | Enquanto puxa, o que aceita acende e o que recusa apaga | ComfyUI, Bitwig (4, 5) | prática comum |
| 8 | Grupo: criar em volta da seleção, arrastar leva tudo, apagar a moldura não apaga as caixas | Blender, Unreal (3) | prática comum |

## 1. Por cima ou contornando

- Depois do comprimento do caminho, o que mais pesa para seguir um caminho é a **continuidade** (caminho o mais reto possível) e os **cruzamentos**; o número de ramos que saem dos nós também conta. `resumo` [Ware e outros, 2002](https://doi.org/10.1057/palgrave.ivs.9500013)
- O que importa são os cruzamentos **em cima do caminho que se segue**, não o total do desenho. `lido`, citado em [Huang, 2008](https://arxiv.org/abs/0810.4431)
- Perto de 90°, o olho só desacelera um pouco. Em ângulo pequeno, o cruzamento confunde e gera movimento extra. Num grafo maior, com caminho de seis passos, o cruzamento pesou mesmo perto de 90°. `lido` [Huang, 2008](https://arxiv.org/abs/0810.4431)
- Curva e reta dão desempenho diferente. `resumo` [Xu e outros, 2012](https://doi.org/10.1109/tvcg.2012.189). Que a reta ganha em tempo e erro eu só vi citado por outro artigo. `busca` [Flow map](https://web.engr.oregonstate.edu/~zhange/images/FlowMapPaper.pdf)
- Cabo desenhado só em parte: menos erro, mas leitura mais demorada. `lido`, citado em [Misue e Akasaka, 2019](https://arxiv.org/abs/1908.01441)

**Conclusão:** nenhum estudo compara os nossos três jeitos. Contornar troca cruzamento por quina, e quina quebra a continuidade. Passar por cima mantém o caminho, mas a pesquisa usa nós pequenos: não mede cabo tapando prévia ou controle. Esse custo só o desenho mostra.

## 2. Como mostrar um caminho no meio de muitos

- **cables.gl:** clicar num nó acende as ligações dele; passar o mouse num cabo acende as portas das duas pontas; cabo comprido **some aos poucos no meio** e volta inteiro no mouse ou no clique. `lido` [fev/2024](https://blog.cables.gl/february-2024-release/)
- **Unreal:** passar o mouse no pino destaca os fios dele. `lido` [Connecting Nodes](https://dev.epicgames.com/documentation/en-us/unreal-engine/connecting-nodes-in-unreal-engine)
- **VCV Rack:** transparência e folga dos cabos são ajustes gerais. `lido` [menu View](https://vcvrack.com/manual/MenuBar)
- **ComfyUI:** o cabo pode ser curvo, em ângulo reto, reto ou escondido. `lido` [Links](https://docs.comfy.org/basic-concepts/links)
- **Max:** curvo por padrão; também tem o de segmentos, e "Route Patch Cord" contorna os objetos. `lido` [Patch Cords](https://docs.cycling74.com/userguide/patch_cords/)
- **TouchDesigner:** fio da cor da família, animado quando passa dado. `lido` [Operator Wires](https://learn.derivative.ca/courses/100-fundamentals/lessons/101-navigating-the-environment/topic/manipulating-operator-wires/)

**Conclusão:** Max e ComfyUI deixam escolher o jeito do cabo. Não achei quem acenda o caminho inteiro, da fonte até a saída: os que li acendem só o cabo ou os vizinhos. O caminho inteiro seria ideia nossa.

## 3. Molduras de grupo

| | Criar | Levar junto | Tirar | Apagar a moldura |
|---|---|---|---|---|
| **Blender** `lido` [Frame](https://projects.blender.org/blender/blender-manual/src/branch/main/manual/interface/controls/nodes/types/layout/frame.rst), [Editing](https://projects.blender.org/blender/blender-manual/src/branch/main/manual/interface/controls/nodes/editing.rst) | `F` com nós escolhidos, já pede o nome | mover a moldura leva os de dentro | `Alt+P`, ou `F` enquanto arrasta | não li |
| **Unreal** `lido` [Comments](https://dev.epicgames.com/documentation/en-us/unreal-engine/comments-in-unreal-engine) | não li | leva os que estão dentro; dá para desligar | não li | os nós ficam |
| **ComfyUI** `lido` [guia de terceiro](https://comfyui.nomadoor.net/en/begin-with/group/) | não li | leva **todo nó que a moldura toca**, até o que você não queria | `Ctrl+Alt` move só a moldura | não li |
| **Nuke** `busca` [Backdrop](https://learn.foundry.com/nuke/content/comp_environment/organizing_scripts/grouping_nodes.html) | caixa atrás dos nós | leva os que ela sobrepõe | não achei | os nós ficam |

**Conclusão:** guardar quem é do grupo (Blender), e não decidir por quem a moldura toca (ComfyUI, que leva intruso).

## 4. Imagem e controle separados

- **Bitwig:** o botão do modulador parece uma saída com um cabo esperando. Clicar nele entra num modo: os destinos já ligados ficam coloridos, os possíveis ficam sombreados, e dá para escolher vários, cada um com a sua quantidade. `lido` [Modulation System](https://www.bitwig.com/userguide/latest/the_unified_modulation_system/)
- **Ableton:** aperta Map e clica no parâmetro; até oito destinos por modulador. `lido` [Max for Live Devices](https://www.ableton.com/en/live-manual/12/max-for-live-devices/)
- **Resolume:** o contrário, pela engrenagem do próprio parâmetro. `lido` [Parameter Animation](https://resolume.com/support/en/parameter-animation)

**Conclusão:** nos que li, ligar é "clica no modulador, clica no destino". Não achei uma faixa única com todos os ativadores da cena: é ideia sua, sem exemplo pronto para copiar. The Grid não foi pesquisado.

## 5. Slots e arrasto

- Arrastar é mais lento e erra mais que apontar. Mouse: 674 → 916 ms e 3,5% → 10,8% de erro. Trackball: 1101 → 1284 ms e 3,9% → 17,3%. `lido` [MacKenzie, Sellen e Buxton, 1991](https://www.yorku.ca/mack/CHI91.html). Não testaram touchpad, e não achei número para ele.
- Clicar e clicar foi mais rápido e errou menos que arrastar e soltar. Estudo com crianças; o texto diz que é parecido com o de adultos. `lido` [Inkpen, 2001](https://cin.ufpe.br/~if124/frame/turmas/turma_2013_1/artigos/mouse/MAIN_ARTICLE-p1-inkpen.pdf)
- Alvo de no mínimo 24 × 24 px. `lido` [WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html). Todo arrasto precisa de um jeito sem arrastar. `lido` [WCAG 2.5.7](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)

| Gesto | VCV `lido` [guia](https://vcvrack.com/manual/GettingStarted) | Blender `lido` | Unreal `lido` | Max `lido` |
|---|---|---|---|---|
| ligar | arrasta de porta a porta | arrasta | arrasta | arrasta **ou** clica e clica |
| cabo a mais da mesma saída | `Ctrl` + arrasta da saída | arrasta da saída | não li | `Shift` ao soltar |
| mudar um cabo de lugar | arrasta o plugue | `Ctrl` + arrasta da saída | `Ctrl` + arrasta | arrasta a bolinha da ponta |
| tirar | arrasta o plugue | larga no vazio | `Alt` + clique | larga no vazio |
| pôr no meio do fio | não tem | solta a caixa no fio | não li | `Shift` + arrasta o objeto |

- ComfyUI: as portas que servem acendem enquanto se puxa, e o cabo encaixa ao soltar. `lido` [Links](https://docs.comfy.org/basic-concepts/links)

**Conclusão:** os gestos do canvas antigo são os do VCV, com o clica-e-clica do Max. Para o touchpad, o clica-e-clica deve ser tão bom quanto o arrasto, não um plano B.

## 6. Esquema elétrico

- Ponto cheio = ligado. Nunca emendar em "+": usar dois "T", porque o "+" não deixa claro se liga ou só cruza. `lido` [Flux](https://unified.flux.ai/p/blog/pcb-schematic-best-practices)
- No lugar de um fio que atravessa a folha, um toco com nome: nomes iguais estão ligados. `lido` [Flux](https://unified.flux.ai/p/blog/pcb-schematic-best-practices), [KiCad](https://docs.kicad.org/8.0/en/eeschema/eeschema.html)

**Conclusão:** o rótulo já existe em parte: o mixer escreve "A1 p0" e a saída escreve "← A1 p0". Daí veio o slot "etiqueta". Trocar o cabo **só** pelo rótulo contraria o pedido (ver o caminho), então ele entra junto do cabo.

## O que não consegui
- Nuke: o manual recusou a leitura (403). Só o que apareceu na busca.
- Artigos de Ware e Xu: só o resumo; os números por tarefa eu não vi.
- Touchpad: nenhum número de arrasto.

## O que o desenho mostrou ([cabos.html](cabos.html), a cena das duas fotos)

| | Contorna | Por cima | Misto |
|---|---|---|---|
| quinas nos 7 cabos | 14 | 0 | 2 |
| cruzamentos (origens diferentes) | 5 | 4 | 4 |
| menor ângulo | 90° | 37° | 37° |
| cabo total | 3.698 px | 2.841 px | 2.837 px |
| por cima de caixa | 0 | 831 px | 831 px |
| disso, por cima de prévia | 0 | 23 px | 23 px |

São números de **uma** cena de 7 caixas. Não dizem o que acontece com 28.
