# Handoff: mudar a ordem das entradas do mixer (27/12/2026, notebook `karma-nb`)

Para o próximo chat do Claude, que não viu esta conversa. **Nada foi implementado**: isto é o pedido, o que já foi conferido e um plano. Raiz do repo: `prisma/`, branch
`revisao-mapa`, base `fc142c4` (no GitHub). As linhas citadas são desse commit.

## O pedido, nas palavras dele
> não ser possível reordenar a ordem dos itens no mixer e isso deve ser possível com botão + seta ou arrastando

"Botão + seta" foi lido como **segurar uma tecla e apertar a seta**. Se ele quis dizer botões ▲ ▼ na tela, os dois itens na lista da entrada (passo 4) já cobrem.

```
        HOJE                                      PEDIDO
 ┌ M2 mixer ──────────┐                    ┌ M2 mixer ──────────┐
 │ A3 Matiz   normal ▾│                    │⠿ B3 Onda   normal ▾│ ▲  Ctrl+↑
 │ entrada ███░░░  60 │   nada muda        │ entrada ██████ 100 │ │  ou arrastar pelo ⠿
 │ B3 Onda    normal ▾│   a ordem     ──▶  │⠿ A3 Matiz  normal ▾│ ▼  Ctrl+↓
 │ entrada ██████ 100 │                    │ entrada ███░░░  60 │
 │ + entrada ▾        │                    │ + entrada ▾        │
 └────────────────────┘                    └────────────────────┘
                                 a entrada leva tudo dela: opacidade, mistura, liga/desliga, movimento, MIDI
```

## O que foi conferido hoje
`GESTOS_SLOT=7 .venv/bin/python design/ordem-mixer/sonda.py` repete a tabela em 13 s, numa cópia, sem tocar nas cenas dele.

| Gesto no mixer | O que acontece hoje |
|---|---|
| Arrastar o **pino** de uma entrada até outra do mesmo mixer | Troca só a **imagem** (`from`). Opacidade, mistura e movimento ficam no lugar: a imagem ganha os ajustes da outra (`levaFio`, `dash5.html:7938`) |
| Arrastar o **nome** da entrada | Nada. O nome é alça da caixa inteira |
| `Alt+↓` com a entrada em foco | A **caixa** muda de casa |
| `Ctrl+↓` com a entrada em foco | Nada: está livre (`dash5.html`, o `keydown` do `MAPAV` sai em `if (ctrl \|\| e.altKey) return`) |

**A tela está ao contrário do que os textos dizem.** Os textos dizem "a de cima fica na frente", mas na caixa a entrada de **cima é a de trás** e a de baixo é a da frente:
- os dados guardam `layers` de trás para a frente (`slot` 0 = na frente = último da lista) e o motor pinta nessa ordem (`mix_node`, `native_synth.py:6435`);
- o mapa desenha `u.L` na ordem da lista (`MAPA.topo`, `dash5.html:7559`), então o último, o da frente, sai embaixo;
- foto do motor: em `design/regra-desenho/img/peq-a.png`, a mistura mostra a B3, que está embaixo a 100%, e a A3 de cima some.

Quem diz o contrário: os toasts de `newMix` (4424) e `cruza` (8018), `docs/wiki.html` (577, 588, 593) e `docs/index.html` (273, 279).

## Decidir com ele antes de fazer
1. **Em cima = na frente?** Sugestão minha: sim, virando a **tela** e não os dados. Fica igual aos textos, e a entrada nova (que entra atrás) passa a nascer embaixo, junto do
   "+ entrada". O telão não muda; muda a posição das linhas em todo mixer dele, e a ordem e as letras das faixas nas cenas sem casa gravada. A alternativa é só corrigir os textos.
2. **A tecla.** Sugestão minha: `Ctrl+↑↓`. `Alt+↑↓` não serve: no mixer o foco está sempre numa entrada (ele não tem controle próprio), então a caixa perderia o jeito de subir e descer.
3. **O pino.** Sugestão minha: arrastar um pino para outro do mesmo mixer passa a trocar as duas entradas **com** os ajustes. Assim os três gestos fazem a mesma coisa.

## Plano
1. **Uma função só** no `MAPAV`, `moveEnt(key, from, para)`, usada por tudo. Tira a camada **inteira** da lista e põe no lugar novo, renumera os `slot` (o último da lista = 0), `mesa('o')`,
   `refaz(true)`. O foco e o cabo escolhido seguem a entrada (o foco é por índice, `foco.ci`; ache de novo pelo `from`).
2. **Se ele disser sim ao 1**: inverter o `u.L` só do `kind: 'mix'`, no fim do `map` da linha 7559. O `i` de cada item já guarda a posição real na lista. Conferir quem usa a posição:
   7595 (ordem das faixas), 7929, 7936, 7940, 8978 e os `data-in`/`data-en`.
3. **Teclado**: `Ctrl+↑↓` no `keydown` do `MAPAV`, antes do `if (ctrl || e.altKey) return`, no mapa e na lente. Na ponta, um toast ("já é a da frente"). Pôr em `MAPAV.TECLAS` e no rodapé `TK()`.
4. **Lista da entrada** (`entradaPal`, 7955): "trazer pra frente" e "mandar pra trás", com a tecla à direita.
5. **Arrastar**: uma alça `⠿` no nome da entrada (`.en1`, 8249) e na linha da lente. O resto da caixa continua movendo a caixa: foi pedido dele em 27/12. Copiar o jeito das cenas
   (`scDragStart`, 3813), que ele já aprovou: 8 px antes de virar arrasto, passou da metade da vizinha já troca, `Esc` cancela, o clique de depois é engolido. Durante o arrasto,
   `segura` e `activeDrag = 'mapa'`, senão o SSE troca os objetos no meio do gesto. Com uma entrada só, sem alça.
6. **Pino** (`levaFio`, 7940): chamar a mesma função, trocando as duas.

## Armadilhas
- **Mudar só a ordem da lista não dura**: `outOneInput` (3460) reordena o mixer pelo `slot`. Mudar os dois.
- Mixer de cena antiga, sem `jacks`, não tem `slot`: ali vale só a ordem da lista.
- MIDI (`lay:<mixer>:<from>`) e a suavização do motor usam o `from`, não a posição: movendo a camada inteira, o atalho e o movimento vão junto. Pela leitura do código, motor e servidor não mudam.
- No PRÉ, a mesa é a da cena que vai entrar: usar `mesa('o')`, nunca um `post` direto.
- A **saída** tem uma entrada só: nada a ordenar.

## Teste e entrega
- Teste novo `t6_mixer_ordem` em `tests/dash_gestos.py` (a sonda serve de base): tecla, alça no mapa, alça na lente, lista e pino; opacidade, mistura, movimento e MIDI vão junto;
  a ponta não faz nada; `Esc` cancela; **um** `Ctrl+Z` desfaz; volta igual ao reabrir; mixer antigo sem `slot`; no PRÉ, a cena do ar não muda; arrastar o resto da caixa ainda move a caixa.
- Uma foto do motor com duas entradas a 100%, antes e depois: a da frente tem de trocar.
- `tests/mapa_layout.py`, os gestos em partes (`tests/dash_gestos.py i/n`) e `tests/tudo.sh`.
- Decisão em `DECISOES.md`; verbete Mixer da `docs/wiki.html` (com a pergunta "como mudo a ordem?") e os textos da lista acima.

## Regras desta pasta
- **O PRISMA dele estava aberto** ao escrever isto, rodando o código do repo: salvar `dash5.html` muda na hora o que ele usa. Conferir com `pgrep -af "native_synth|dist/prisma/prisma"` e avisar.
- `src/tuning.py` tem mudança dele: não tocar nem commitar. `PROMPT_REVISAO_MAPA_0.md` e `_1.md` ficam fora do git até ele dizer.
- Commit, push e PR só quando ele pedir (o push de 27/12 valeu para aquele commit). O app instalado (`dist/prisma/` e `~/.local/share/prisma/`) só recebe a mudança quando copiada.
- Respostas para ele: português, desenho primeiro, até 3 notas curtas.
