# PROMPT: plano de pesquisa para melhorar o PRISMA (mistura de efeitos; usabilidade e qualidade)

Escrito em 29/12/2026, no fim do chat que fez a ordem do mixer. Cole isto no chat novo: "Leia PROMPT_PESQUISA.md e siga".

## O que ele pediu (palavras dele, 29/12/2026)
> como podemos fazer uma pesquisa e plano para melhorar a usabilidade e qualidade do software, ou então revisão da estrutura de efeitos para saber se é possível melhorar o framework
> para criar transições mais misturadas entre efeitos, ao tirar a opacidade de um efeito que cobre outro por exemplo. (…) vamos fazer a pesquisa para fazer o plano de pesquisa. descubra
> os termos e técnicas sobre isso e com o nome deles vamos fazer o plano de pesquisa para extrair o melhor para então fazer o plano de melhoria

São três passos. **Este prompt cobre só o 1 e para para ele aprovar.**

```
1. PLANO DE PESQUISA  ──▶  2. PESQUISA           ──▶  3. PLANO DE MELHORIA
   termos, perguntas,       ler as fontes,            o que mudar, em que ordem,
   como decidir             provar em imagens         como medir
   ◀── ele aprova           ◀── ele escolhe vendo     ◀── ele aprova; só então código
```

## Frente A: a mistura entre efeitos

**O que o código faz hoje (lido em 29/12; confira as linhas):**
- A opacidade do efeito é um dry/wet: `mix(entrada, saída, a)` por pixel, igual na tela toda. `LAYER_BLEND_SRC` em `src/native_synth.py` (~4661; `u_aout` 3 = quem desenha, 5 = filtro que troca).
- Essa conta é feita no valor gravado (gama), em 8 bits. **As transições de cena já misturam em luz** (`luz_` em `transitions/*.glsl`: quadrado, mistura, raiz). O efeito e o mixer não.
- Modos: normal, soma, tela, multiplicar, clarear (`LAYER_BLENDS` em `src/dash_server.py`).
- Em parte dos filtros o fader já é a `forca`, não a opacidade (`atom_quanto` em `src/dash_data.py`; `DECISOES.md`, 18/12): no zero o efeito para, em vez de virar fantasma.
- EM CIMA (`STACK_SRC`) já calcula a MARCA de um filtro (onde a saída difere da entrada). Pode servir de máscara para uma mistura por região.
- Transição de cena existe (23, em `transitions/`); entre dois EFEITOS da mesma cena, não.

**O problema, dito com precisão (hipóteses, a confirmar em imagem):** no meio do fader aparecem as duas imagens sobrepostas (fantasma), o contraste cai, e um efeito de forma não
"vira" o outro: só fica transparente. São três problemas diferentes, com soluções diferentes.

| Família | Termos para buscar | O que resolveria |
|---|---|---|
| Conta certa | linear-light blending, gamma-correct compositing, premultiplied alpha, Porter-Duff "over" | meio do fader escuro ou sujo |
| Dissolver sem apagar | **"cross dissolve without cross fade"**, contrast / color / salience preserving compositing, histogram- ou variance-preserving blending | contraste que cai no meio |
| Cada região no seu tempo | threshold / luma dissolve, transition map, height blending, matte | efeito que sai aos pedaços, pela forma da imagem, e não por igual |
| Por escala de detalhe | Laplacian pyramid blending, multiresolution spline, GPU-friendly Laplacian texture blending | emenda e fantasma: grosso mistura devagar, fino troca rápido |
| Mexer no efeito, não na imagem | parameter interpolation, preset / snapshot morphing, wet/dry vs. effect amount | efeito de forma que vira o outro de verdade |
| Mover antes de misturar | image morphing, optical flow warping, domain warping, warp field interpolation | dois efeitos que entortam: misturar os deslocamentos |
| Com memória | feedback crossfade, state handoff, MilkDrop soft cut | o efeito que sai continua no rastro do que entra |

## Frente B: usabilidade e qualidade
Já existe trabalho; não recomece: `design/revisao-mapa/` (PLANO, ACHADOS, MATRIZ, ROTEIRO, HANDOFF). **O ROTEIRO das 10 tarefas espera ele fazer** e vale mais que qualquer artigo. Há uma
memória que diz o que não contar antes disso (`ensaio-roteiro-notas`): respeite e não repita o conteúdo dela para ele.

| Família | Termos para buscar |
|---|---|
| Avaliar o programa | heuristic evaluation, cognitive walkthrough, Cognitive Dimensions of Notations (feito para ferramentas de cabo e notação), keystroke-level model |
| Ver em uso | task-based usability test, think-aloud, critical incident technique, diary study (só ele testa: métodos de uma pessoa) |
| Palco | VJ HCI, expressive interaction, interface for live performance, error recovery under pressure |
| Qualidade | ISO/IEC 25010, FMEA (o que pode falhar no show e quanto dói), flaky tests, visual regression, mutation testing |

## Fontes já achadas
Atenção: só vi **resumos de busca**; nenhuma foi lida inteira. Ler antes de citar como fato.
- [Cross Dissolve Without Cross Fade](https://www.cl.cam.ac.uk/research/rainbow/projects/compositing/EG06-Cross-Dissolve-Without-Cross-Fade.pdf) (Eurographics 2006): pelo título, é o problema dele. **Comece por esta.**
- [GPU-Friendly Laplacian Texture Blending](https://arxiv.org/abs/2502.13945) (Wronski, 2025): por escala, dentro do shader, usando mipmaps; [Burt e Adelson, 1983](https://cs.brown.edu/courses/cs129/labs/lab_compositing/BurtAdelson_LaplacianPyramidBlending_1983.pdf), o original.
- [Histogram-preserving Blending](https://www.jcgt.org/published/0008/04/02/paper.pdf) (Burley, 2019): a perda de contraste; elevar os pesos a uma potência reduz o fantasma.
- [Advanced Terrain Texture Splatting](https://gamedev.net/tutorials/programming/graphics/advanced-terrain-texture-splatting-r3287) (Mishkinis, 2013): height blending.
- [Correct alpha and gamma](https://lomont.org/posts/2023/correctalphagammaforimages/) e [alpha compositing](https://en.wikipedia.org/wiki/Alpha_compositing): a conta em luz.
- [Creative COW](https://creativecow.net/?p=2413601): por que voltar o original por cima não é o mesmo que baixar a força do efeito.
- [Resolume, effects](https://resolume.com/support/en/7.7/effects), [Hydra, blending](https://hydra.ojack.xyz/docs/docs/learning/video-synth-basics/blending), [disguise, video transition](https://help.disguise.one/designer/layers/layer-types/effect/video-transition), [MilkDrop, authoring](https://www.geisswerks.com/milkdrop/milkdrop_preset_authoring.html), [PolyBrute, morphing](https://support.arturia.com/hc/en-us/articles/4405748086290-PolyBrute-Morphing): como os outros fazem.
- [Warping and morphing](https://people.csail.mit.edu/fredo/comp-photo-book/06-warping-and-morphing-03-morphing.html): alinhar antes de misturar.
- Uso ao vivo: [Correia e Tanaka, 2014](https://eprints-gro.gold.ac.uk/11074/1/correia.pdf), [tese de Hook](https://dspace.ncl.ac.uk/jspui/bitstream/10443/1945/1/Hook%20J.D.%2013.pdf), [tese da Aalto sobre TouchDesigner](https://aaltodoc.aalto.fi/server/api/core/bitstreams/a4357100-515e-429e-bfc7-2bb6c5efc553/content), [Cognitive Dimensions](https://en.wikipedia.org/wiki/Cognitive_dimensions_of_notations) e [Nash, na música](https://uwe-repository.worktribe.com/output/834132).
- Método: [mapeamento sistemático, Petersen 2008](https://www.cse.chalmers.se/~feldt/publications/petersen_ease08_sysmap_studies_in_se.pdf).

Termos das tabelas que não aparecem nesta lista vieram de conhecimento geral: conferir o nome antes de usar.

## O que fazer neste chat
1. Ler `DECISOES.md` (18/12, fader = força; mistura em luz das transições), `design/refatora/PESQUISA.md` (pesquisa anterior de síntese visual: não repetir) e `shaders/ATOMO.md` §7.
2. Conferir os termos: abrir as fontes principais, seguir as citações para trás e para a frente (snowballing), acrescentar os nomes que faltam e tirar os que não servem.
3. Escrever `design/pesquisa-mistura/PLANO_DE_PESQUISA.md`, com:
   - as perguntas (até 5 por frente), cada uma dizendo **que decisão ela destrava**;
   - para cada pergunta: termos, onde buscar, quando parar de buscar;
   - a ficha de cada técnica: que problema resolve, custo na placa (o limite é 60 fps no notebook), se serve a todo par de efeitos ou exige mudar cada um, se muda a imagem das cenas que já existem;
   - **a prova em imagem**: os mesmos pares de efeitos (cor × forma, forma × forma, quem desenha × filtro, com memória), a 0, 25, 50, 75 e 100%, um quadro por técnica, lado a lado com o de hoje. Ele escolhe vendo, não lendo.
4. Mostrar a ele em desenho e **parar**. Nada de mudar motor, painel ou átomo neste chat.

**Recomendação do chat anterior:** começar pela frente A. A B depende do roteiro, que só ele pode fazer.

## Regras que não podem se perder
- Cena que existe não muda de imagem sem ele decidir (precedente: `DECISOES.md`, 18/12). Os 60 fps e o atraso medido (`design/refatora/MEDIDAS.md`) não pioram.
- Regra geral no motor antes de uma solução por efeito (`shaders/ATOMO.md`). São 119 átomos.
- Resposta para ele: em português, desenho primeiro, até 3 notas curtas, ele nunca precisa calcular.
- Sem commit nem push sem ele pedir. Avisar antes de salvar `dash5.html` com o PRISMA aberto. Não tocar em `src/tuning.py` (são as cenas dele).

## Estado do repositório
Branch `revisao-mapa`, com push. A ordem do mixer e a letra presa à caixa (27 e 29/12) entraram no mesmo commit que este arquivo. `src/tuning.py` modificado é dele: fica fora.
Testes que falham também sem essa mudança: `gira_motor.py` ("sem fim"), `transicoes.py` (custo na placa, varia por rodada) e `transicoes_motor.py` ("a cena que entra nasce pronta",
às vezes: 2 em 12 no `fc142c4`, 1 em 12 depois). Os dois últimos são de transição: valem uma linha no plano de pesquisa.
