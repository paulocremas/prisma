# Handoff: ligar arrastando, com pouco esforço para entender (27/12/2026, notebook `karma-nb`)

Para o próximo chat do Claude, que não viu esta conversa. Raiz do repo: `prisma/`, branch `revisao-mapa`, base `d26d802`. Os caminhos partem da raiz.

```
 [1 pesquisa] ──▶ [2 desenhos] ──▶ [3 protótipo   ──▶ [4 ele     ──▶ [5 implementa
  PESQUISA.md      3 jeitos de      que arrasta]       escolhe]       com testes]
                   cabo + slot +                      ▲ parar aqui
                   grupo + faixa ◀─ mostrar a ele
```

## Andamento
- **Passo 1 feito** (27/12): [PESQUISA.md](PESQUISA.md).
- **Passo 2, primeira parte feita** (27/12): 3 cabos e 3 slots em [cabos.html](cabos.html) (dados em `cabos-cena.js` e `img/cabos/`, tirados do motor por `ferramentas/cena.py`). Página: https://claude.ai/artifact/KoZdrNDQza3c5Z1DZ6mzVM. **Ele escolheu em 27/12: cabo misto, slot seta e o mapa de hoje como base** (nem A, nem B, nem C).
- **Passo 2, segunda parte feita** (27/12): caminho em foco, grupos e faixa em [foco.html](foco.html), página https://claude.ai/artifact/5xYJKx1QuqJ4LCs831u6kS. **OK dele em 27/12: grupos dos dois jeitos** (os níveis viram molduras e ele cria outras) **e faixa sempre à vista**.
- **Passo 3 feito** (27/12): [arrasta.html](arrasta.html), página https://claude.ai/artifact/2WY9MpV1SqWeAwXfTYqHsz. É uma página solta, com cenas inventadas de 7 e 28 caixas e imagem calculada nela, e não um `?d=` no motor: abre em qualquer PC e não encosta no `dash5.html`. Teste: `.venv/bin/python design/regra-desenho/ferramentas/arrasta_teste.py` (4 partes ao mesmo tempo, perto de 25 s). **Esperando ele experimentar e escolher (passo 4).**
- **Passo 3, segunda volta** (27/12). Ele experimentou o `arrasta.html` e pediu, nas palavras dele:
  > faça outro formato para a entrada e saída, deixe os blocos limitados para onde eu posso arrastar, não quero poder soltar tudo em qualquer lugar, quero ordenado para ser teclado oriented ainda
  >
  > os cabos ao invés de cabos podem ser tipo caminhos de cirtuitos

  Resposta: [placa.html](placa.html), página https://claude.ai/artifact/L9QHTbrnSUDTFpyF9AccNF. **Vale no lugar do cabo misto e do slot seta; caixa em qualquer lugar (`mp`) sai.** Esperando ele escolher o formato e dizer o que incomodou.
  - **Casas**: coluna e linha. Fontes só na primeira coluna, saídas só na última, efeitos e mixers no meio. Casa ocupada = as duas trocam; corredor = abre coluna; coluna ou linha vazia some; sobra sempre uma livre no fim. Grupo = retângulo de casas.
  - **Trilhas**: só nos corredores, quina de 45°, uma faixa por origem em cada corredor, bolinha onde a mesma origem se divide, corte onde duas origens se cruzam. O roteador é a função `placa()`.
  - **3 formatos** de entrada e saída (tecla `T`): ilha, bola, encaixe.
  - **Teclado**: `S` saída, `E` entrada, `L` quem mexe, `I` entra numa trilha; cada destino mostra uma letra. `D` desliga, `G` grupo, `Alt+setas` muda de casa, `Enter` novo depois. S, E, I, D e G estão livres no mapa de hoje; `L`, `Enter`, `Alt+setas`, `Del`, `Shift+Del`, `− =` e os números têm sentido igual ou parecido.
  - Teste: `.venv/bin/python design/regra-desenho/ferramentas/placa_teste.py` (4 partes ao mesmo tempo, perto de 15 s): 13 tarefas só no teclado, as mesmas só no mouse, limites, e 600 gestos sorteados conferindo que trilha não passa por cima de caixa nem encosta em outra origem.
  - Para o passo 5: o `mp` (px) das caixas dele precisa virar casa; os níveis calculados por `MAPA.topo` dão a coluna inicial.
- **Passo 4 feito** (27/12): ele escolheu **ilha**, coluna/linha vazia **some sozinha** e "pode passar pro painel".
- **Passo 5 feito** (27/12, sem commit): a placa está no `dash5.html`. O que vale: última seção do `DECISOES.md`; testes `t6_placa_*` e `tests/mapa_layout.py`. O resto deste arquivo é histórico.
- **Faixa feita** (27/12 à noite, sem commit): das 3 direções de [faixa.html](faixa.html) (https://claude.ai/artifact/Q4HgMBGpCFDEuz2BuLV3eS) ele escolheu a **A** com a bancada da **C** dentro e o ADSR completo; a B foi pro `BACKLOG.md`. O que vale: última seção do `DECISOES.md`; teste `t6_faixa_bancada`.
- **Depois de ele usar** (27/12, sem commit): "delete não funciona… fácil adicionar grupos como de mix… bugado sobre clicar… selecionar o cabo… cores diferentes nos cabos". Feito no `dash5.html`: última seção do `DECISOES.md`; testes `t6_cabo_escolhe`, `t6_clique_e_arrasto`, `t6_grupo_novo`.
- As linhas daqui até "Fora do protótipo" são do primeiro protótipo.
- Escolhas minhas no protótipo, para ele confirmar: puxar de uma saída ligada segue o canvas antigo (entrada = mais um cabo, outra saída = troca a origem, vazio = tira o último); caixa ligada por cima de um cabo só anda, e só a solta entra no fio (o mapa de hoje deixa a ligada entrar); sacudir em 0,9 s (era 0,7); caixa em um grupo só; agrupar solta a escolha; evento num controle cria um envelope.
- Regra do cabo misto com caixa em qualquer lugar: vão menor que 232 px (não cabe outra caixa) e nada no caminho = reto ou uma dobra; senão, curva por cima.
- Fora do protótipo: teclado para ligar, a lente, a barra de vídeo, modos de mistura.
- A moldura guarda quem é dela; `Ctrl+G` está livre hoje; a faixa tem 40 px, com cabo só no foco. Na cena das fotos sobra 1 px de altura em 1366 × 768.
- Medido: com slot de 14 px por fora da caixa, o vão de hoje não serve. O contorna precisou de 50 px (72 onde há ativador) e o mapa foi de 1104 para 1192 px.

## O que ele pediu, nas palavras dele
> está ficando bom, faça mais umas pesquisas para conseguir deixar ele com um design que exija pouco esforço para entender e mantenha as funcionalidades de "ligar cabos" que tinha antes, essa manipualação de arrasta e solta deve se reproduzivel
>
> o slot com "+" (pode ter um de recepção tbm) pode ser tornar outro simbolo para ligação, faça também uma versão que cabos que passam por cima para que o caminho fique bem claro, faça tudo meio arrastavel como era antes mas com os slots (eles não precisam ficar necessáriamente em cima da imagem de preview, podem fica pra fora um pouco)
>
> faça com que seja manipulavel os grupos tipo efeitos mix, para que seja possivel adicionar varios e muda-los de lugar, mantendo suas conexões
>
> o que vc acha dos ativadores terem sua propria faixa horizontal de onde da pra listar, agrupar a visualização, e usar para ligar nas coisas, durante o foco de um quadrado tb deve ser posśivel ver seu caminho.
>
> notei que o software apesar de ter um fluxo direto ele ta mais para uma placa eletronica com varios caminhos vão e voltam que necessariamente um vluxo

"Está ficando bom" foi sobre a [página da proposta](https://claude.ai/artifact/8Q2k4UnCXzjnDR5jMqmozU) (A mapa cotado, B visão geral, C gavetas). **Ele não escolheu A, B ou C.** Usar a A como base
visual do que vier é suposição minha: dizer isso a ele.

## Onde está cada coisa
| | |
|---|---|
| O "como era antes" | commit `488ccd4`, o último com o canvas G6. Foto: [referencia/canvas-antigo-488ccd4.png](referencia/canvas-antigo-488ccd4.png) |
| A mesma cena no mapa de hoje | [referencia/mapa-hoje-mesma-cena.png](referencia/mapa-hoje-mesma-cena.png) |
| Protótipo A/B/C | [prototipo.patch](prototipo.patch), contra o `dash5.html` do `d26d802`. `?d=a`, `b`, `c` ou juntos; sem `?d` = o de hoje |
| Ferramentas | [ferramentas/](ferramentas/): `prototipo.py` gera a cópia, `motor.py` sobe o motor numa cópia oculta, `foto.py` fotografa e mede |
| O que cada gesto antigo virou | [../painel-novo/INVENTARIO.md](../painel-novo/INVENTARIO.md), seções 2, 3 e 5 |
| Pesquisa já feita, não repetir | [../prototipos-painel/PESQUISA_VJ_TMUX.md](../prototipos-painel/PESQUISA_VJ_TMUX.md) |

Nada foi aplicado no `dash5.html` e não há commit desta pasta: ela só existe neste notebook até ele pedir.

## O arrasta e solta: o que havia e o que falta
"Hoje" é o que li no código e no inventário; a terceira coluna é o teste antigo, em `git show 488ccd4:tests/dash_gestos.py`. **Esses testes são a especificação do "como era antes".**

| Gesto | Hoje no mapa | Teste antigo |
|---|---|---|
| puxar da saída até uma caixa | tem: arrastar o `+` (só para efeito, mixer e saída) | `puxar_ponta_e_ligar` ✓ |
| puxar da ENTRADA até uma saída | falta: não há slot de entrada | `in_ate_o_out` ✓ |
| pegar a ponta de um cabo e levar para outro lugar | falta | `out_pega_cabo` ✓ |
| soltar a ponta no vazio = tirar o cabo | falta | `puxar_ponta_e_ligar` ✓ |
| clique pega, clique solta; `Esc` devolve | falta (o clique no `+` abre lista) | `clique_pega_cabo` ✓ |
| `Shift` ou `Ctrl` na saída = cabo a mais | falta; o arrasto do `+` já soma, não troca a origem | `out_pega_cabo` ✓ |
| cabo do ativador até um controle | falta: só pela tecla `L` ou pelo menu | `cabo_de_controle` ✓ |
| soltar uma caixa num fio = entra no meio | tem (`insereNoFio`) | `fio_recebe_modulo` ✓ |
| retângulo pega várias, arrastar uma leva todas | falta | `retangulo_grupo` ✓ |
| sacudir = sai da corrente | falta (menu › soltar) | `sacudir_solta` ✗ falhou aqui no próprio commit; não investiguei |

✓ = rodei hoje no `488ccd4` e passou. "Reproduzível" eu entendi como: volta a funcionar igual, e repetível num teste.

## O que eu acho (opinião, ele ainda não decidiu)

**Faixa dos ativadores: sim.** Imagem anda na horizontal, controle sobe na vertical. São duas direções, então dá para saber o que é cada fio sem ler.
```
  1 FONTE        2 EFEITOS                 3 MIX          5 SAÍDA
 [A1 ■]━━━━━━━━▶[A2 ■]━━━━━━━━▶[A3 ■]━━━━▶[M ■]━━━━━━━▶[saída ■]
                  ▲ limiar        ▲ giro
 ─────────────────┼───────────────┼──────────────────────────────  ATIVADORES
  EVENTO [kick]───┘ [drop]   RELÓGIO [4 bat]┘ [LFO]   SOM [grave]   MIDI [F3]   MÃO [M1]
```
- Embaixo do mapa e sempre à vista, no lugar do Q de hoje, que só abre com a tecla e cobre 118 px. Agrupada por tipo; cada ativador tem um slot para puxar.
- **Os cabos dela só aparecem para o que está em foco** (o ativador ou a caixa). Todos juntos trazem a teia de volta. O plugue com o nome continua no controle.
- Risco: altura. A vista do mapa tem 656 px em 1366 × 768. Desenhar magra (perto de 40 px) e medir. Com a visão geral da B (126 px) por cima, sobra pouco.

**Placa eletrônica: ele tem razão.** Uma saída alimenta várias caixas, há mistura no meio e fio que volta. Na cena das duas fotos, a câmera alimenta três lugares. Consequências:
- As colunas 1 a 5 são leitura, não regra: não podem impedir pôr uma caixa em qualquer lugar.
- O que falta é **seguir UM caminho**. Foco numa caixa = acende tudo que chega nela e tudo que sai dela até a saída, e apaga o resto.
- Emendar de propósito: linha que cruza sem ligar e linha que liga precisam ser diferentes à vista, como a bolinha do esquema elétrico (hoje: quadrado no nó).
- Falta prova com cena dele: neste notebook as cenas têm no máximo 7 nós e nenhuma ramifica. Pedir o `.prisma` das grandes (Zander, Garage Fuzz).

**Grupos.** O nível (efeitos, mix…) hoje é **calculado** da ligação por `MAPA.topo`, não é guardado: não há o que mover. Minha leitura do pedido:
```
 ┌─ EFEITOS 1 ──────────┐        ┌─ MIX 1 ─┐        grupo = moldura com nome, criada por ele
 │ [A2]━━▶[A3]          │━━━━━━━▶│ [M]     │        arrastar o título leva tudo junto
 └──────────────────────┘        └─────────┘        nenhuma ligação muda; pode ter vários
```
- Confirmar com um desenho antes de programar: ele quer mover os níveis que já existem, ou criar molduras livres? Pode ser os dois.
- Dado provável: um id de grupo ao lado do `mp` (no átomo ou na fileira) e a lista de grupos na cena. O servidor filtra chaves: copiar o caminho do `_mp` no `src/dash_server.py`. O motor ignora.
- Não encolher grupo sozinho: em 23/12 ele disse "não gostei das dobradas".

**Slots.** Um de entrada na borda esquerda e um de saída na direita, meio para fora e fora da prévia. Cheio = ligado, vazio = livre. O mixer tem um por entrada, mais um vazio no fim.
Desenhar 3 símbolos. Alvo de pelo menos 24 px, mesmo que o desenho seja menor. Conta a fazer: o vão entre colunas tem 24 px (`K.WG`) e o plugue do ativador já mora nele.

## Decisões antigas que este pedido reabre
| Era | Agora |
|---|---|
| 25/12: fio nunca passa por cima de caixa (ele escolheu pelas fotos) | ele quer ver **uma versão** com cabo por cima. Fazer as duas; não apagar o roteador |
| 22/12: ativadores moram no Q | faixa própria (a confirmar) |
| 23/12: o cabo virou lente, `L` e menu | o cabo volta. **Lente, `L` e menu ficam**: são os caminhos do teclado |

Continuam valendo: caixas cheias que não dobram, lente modal, caixa livre (`mp`), cabeçalho em colunas, terminal plano, peles escuras, PRÉ como moldura, imagem em toda etapa.
O pedido de volta é dos **gestos** e da clareza dos cabos, não do metal, das sombras e dos parafusos do canvas antigo.

## Passo 1: pesquisa
Gravar em `design/regra-desenho/PESQUISA.md`, com fonte e link em cada afirmação, e terminar em regras que se possam desenhar. Perguntas:
1. Cabo por cima ou contornando: o que os estudos de leitura de grafos medem (cruzamento, dobra, ângulo, continuidade)? E quando se desenha só parte do fio?
2. Como outros mostram **um** caminho no meio de muitos? (TouchDesigner, VCV Rack, Max, Blender, Nuke, Unreal, ComfyUI, cables.gl)
3. Molduras de grupo: como se cria, entra, sai e move? (Blender "frame", Nuke "backdrop", Unreal "comment", grupos do ComfyUI)
4. Imagem e controle separados: quem põe os moduladores numa faixa própria e como liga? (Bitwig, Ableton, Resolume, The Grid)
5. Slots: formato, tamanho de alvo, o que acende enquanto se puxa. Arrastar com touchpad: distância, clique que gruda.
6. Esquema elétrico: rótulo de rede no lugar de fio comprido serve aqui?

## Passo 2: o que desenhar (página para ele, com a skill `desenho`)
A **mesma cena** em todos, a das duas fotos, para comparar:
- 3 cabos: **contorna** (hoje), **por cima** (curvo, como antes) e **misto** (vizinho reto, salto longo por cima). Contar em cada um os cruzamentos, as dobras e os px de cabo.
- O caminho de uma caixa em foco, nos 3. Os 3 símbolos de slot, cotados. Grupo antes e depois de mover. A faixa de ativadores, com e sem foco.

Mostrar primeiro só os 3 cabos e os slots; o resto depois do OK dele. No cabo por cima, a prévia embaixo dele tem de continuar legível.

## Passo 3: protótipo que arrasta
Foto não prova arrastar: desta vez precisa ser clicável. Caminho mais curto: outra letra no `?d=` do `prototipo.py`, rodando pelo `motor.py`.
Medir o esforço, em vez de supor: perguntas cronometradas com ele, como em `~/Documents/desenho-primeiro.md` ("de onde vem a saída 2?", "o que o kick mexe?"), hoje × versão nova.

**Pronto para ele escolher quando:** cada gesto da tabela funciona com mouse e touchpad; `Ctrl+Z` desfaz cada um num passo; `Esc` no meio devolve tudo; mover grupo não muda nenhuma ligação (comparar os
dados antes e depois); todo slot com 24 px ou mais. Só implementar no `dash5.html` depois da escolha dele.

## No código (linhas do `d26d802`)
- `dash5.html`: bloco `MAPA` 7316 (`topo` 7798, `rota` 7628, `geral` 7675, medidas em `K`); `MAPAV` 7904 (`fiosSVG`, `ligaEm` 8157, arrasto do `+` 8850, arrasto da caixa 8839 a 8906, `blocos` do Q 8306).
- Mexer nos dados só por `plug` 4288, `unplug` 4309, `linkMv` 4626, `spliceOut` 3549, `entraNo` 3201. Cada gesto dentro de `umPasso`, com `mesa(...)`. `connect()` é o SSE, não é cabo.
- Dentro do `MAPAV`, `CSS` é o texto do estilo: `CSS.escape` quebra calado.
- No mixer, a **última** entrada da lista fica na frente.
- Testes: `tests/dash_gestos.py <palavra>`, `tests/mapa_layout.py`. O `mapa_layout` acusa fio por dentro de caixa: a versão "por cima" precisa de regra própria, sem afrouxar a de hoje.

Rodar o protótipo:
```
export SAIDA=/tmp/prisma-desenho; F=design/regra-desenho/ferramentas; mkdir -p $SAIDA
python3 $F/prototipo.py dash5.html $SAIDA/out.html
.venv/bin/python $F/motor.py &            # painel em http://127.0.0.1:8794/v6?d=a
.venv/bin/python $F/foto.py zoom          # peq | gav | zoom | grd; os quatro juntos: até 2 min
kill %1
```
O canvas antigo: `git archive 488ccd4 | tar -x -C <pasta vazia>`, ligar o `.venv` do repo lá dentro e rodar os testes de lá. Ele ignora `GESTOS_SLOT`: usa sempre as portas 8799 e 9333, então um por vez.

## Cuidados
- `src/tuning.py` tem mudança dele: não tocar nem commitar. Commit, push e PR só quando ele pedir. Conferir se o PRISMA está aberto antes de salvar no repo: `pgrep -af "native_synth|dist/prisma/prisma"`.
- **O roteiro da revisão do mapa ainda não foi feito** ([../revisao-mapa/HANDOFF.md](../revisao-mapa/HANDOFF.md)). Não contar a ele as notas do ensaio. Este pedido passou na frente; perguntar se o roteiro ainda interessa ou espera o mapa novo.
- Defeito de hoje, não consertado, sem OK dele ainda: com mais de 25 caixas as últimas miniaturas ficam pretas, inclusive a da saída (`pedeAtlas`, 8677, corta em 25 na ordem do desenho).
