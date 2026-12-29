#!/usr/bin/env python3
"""MAPA (painel novo, PROMPT 3 · rodada 2): o layout PURO do dash5.html no node, sem navegador.

Corta o bloco entre as linhas "// MAPA:início" e "// MAPA:fim" do dash5.html e confere:
  1. VOLTA: as 3 mesas do clicável (design/prototipos-painel/clicavel/cena.js) viram OVERLAYS/BINDINGS de verdade e o MAPA.topo
     devolve as MESMAS faixas, ramos, níveis, entradas do MIX e marcas (▒ / ↺) — o rótulo de cada etapa = o do clicável;
  2. as CENAS DE VERDADE (src/tuning.py do repo e o da pasta de dados do app, se houver) passam pelo topo sem perder nada;
  3. (27/12/2026) a PLACA: cada mesa MONTA em casas: uma caixa por casa, fonte só na coluna 0, saída só na última, caixa nenhuma por cima de outra, trilha
     nenhuma por cima de caixa, duas origens nunca na mesma linha (cruzar em ângulo reto pode), grupo sem encavalar e nunca vazio;
  4. com 0, 1, 2 e todos os efeitos com movimento, o mesmo;
  5. MUDANÇAS AO ACASO (semente fixa): mover caixa e grupo, abrir coluna, trocar, agrupar, pôr e tirar etapa: tudo de (3) segue valendo, mover nunca muda
     fio, o limite recusa, e a casa gravada volta igual (o que o painel grava = o que ele desenha);
  6. a caixa NOVA nasce no lugar que se espera (depois de A; no meio do fio; em paralelo; fonte e saída nas colunas delas).
Uso: .venv/bin/python tests/mapa_layout.py [-v]   (precisa do node; sem ele, avisa e sai 0)"""
import glob, json, os, re, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'src'))
import dash_data as D   # noqa: E402

def bloco():
    linhas = open(os.path.join(RAIZ, 'dash5.html'), encoding='utf-8').read().split('\n')
    a = linhas.index('// MAPA:início')
    b = linhas.index('// MAPA:fim')
    return '\n'.join(linhas[a + 1:b])


def meta():
    """família, knobs (// fx:) e opções (// opcoes:) de cada átomo: o que o dash mostra numa caixa."""
    out, pasta = {}, os.path.join(RAIZ, 'shaders', 'presets')
    for d, _, fs in os.walk(pasta):
        for f in fs:
            if not f.endswith('.frag'):
                continue
            src = open(os.path.join(d, f), encoding='utf-8').read()
            m = D.parse_meta(src)
            fx = re.search(r'(?m)^//\s*fx:\s*(.+)$', src)
            ks = [(k.strip(), float(v)) for k, _, v in (x.partition('=') for x in fx.group(1).split(',')) if k.strip() and v.strip()] if fx else []
            op = re.search(r'(?m)^//\s*opcoes:\s*(.+)$', src)
            os_ = {k.strip(): v.split('|') for k, _, v in (x.partition('=') for x in op.group(1).split(',')) if v} if op else {}
            out[os.path.relpath(os.path.join(d, f), os.path.join(RAIZ, 'shaders'))] = {'cat': m.get('cat', ''), 'nome': m.get('nome') or f[:-5], 'knobs': ks, 'os': os_}
    return out


def cenas_reais():
    """(nome, overlays, bindings) de cada cena dos tuning.py que existem aqui (o do repo e o da pasta de dados do app). Só LÊ."""
    caminhos = [os.path.join(RAIZ, 'src', 'tuning.py'), os.path.expanduser('~/.local/share/prisma/src/tuning.py')]
    out = []
    for p in caminhos:
        if not os.path.exists(p):
            continue
        ns = {}
        try:
            exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
        except Exception as e:   # tuning estragado: não é deste teste
            print(f'  (pulei {p}: {e})')
            continue
        tag = 'repo' if p.startswith(RAIZ) else 'app'
        for s in ns.get('SCENES') or []:
            ov = s.get('sources') or s.get('overlays') or []
            out.append((f"{tag}:{s.get('name')}", D.migrate_graph(json.loads(json.dumps(ov))), s.get('bindings') or {}))
        if ns.get('OVERLAYS'):
            out.append((f'{tag}:ao vivo', D.migrate_graph(json.loads(json.dumps(ns['OVERLAYS']))), ns.get('BINDINGS') or {}))
    return out


JS = r"""
const entrada = JSON.parse(require('fs').readFileSync(0, 'utf8'));
eval(entrada.bloco + '\nglobalThis.MAPA = MAPA;');
const {LY, topo, veste} = MAPA;
const vm = require('vm'), fs = require('fs');
const C = {}; vm.runInNewContext(fs.readFileSync(entrada.cena, 'utf8') + '\nObject.assign(C, {cenaPequena, cenaGrande, cenaLotada});', {C});

/* o que a placa promete, medido na geometria */
function confere(G, L){
  const ruim = [], E = L.E, casas = {}, cx = Object.entries({...L.caixas, ...L.sats}).map(([id, b]) => ({id, ...b}));
  for (const [i, b] of Object.entries(E.cx)){ const k = b.c + ',' + b.r; if (casas[k]) ruim.push(`duas na casa ${k}: ${casas[k]} e ${i}`); casas[k] = i;
    const nv = G.nos[i].nv; if ((nv == 1 && !G.nos[i].sem) != (b.c == 0) || (nv == 5) != (b.c == E.cols)) ruim.push('fora da zona: ' + i); }
  E.gr.forEach((g, i) => { if (!LY.doGr(E, g).length) ruim.push('grupo vazio'); if (g.c < 1 || g.c + g.w > E.cols) ruim.push('grupo fora');
    E.gr.forEach((q, j) => { if (j > i && g.c < q.c + q.w && q.c < g.c + g.w && g.r < q.r + q.h && q.r < g.r + g.h) ruim.push('grupos em cima um do outro'); }); });
  for (let i = 0; i < cx.length; i++) for (let j = i + 1; j < cx.length; j++){ const a = cx[i], b = cx[j];
    if (a.x < b.x + b.w - .5 && b.x < a.x + a.w - .5 && a.y < b.y + b.h - .5 && b.y < a.y + a.h - .5) ruim.push(`caixa sobre caixa: ${a.id} × ${b.id}`); }
  for (const b of cx) if (b.x < -.5 || b.x + b.w > L.W + .5 || b.y < LY.K.ZH || b.y + b.h > L.H + .5) ruim.push(`caixa fora do mapa: ${b.id}`);
  const seg = L.fios.flatMap(f => f.pts.slice(1).map((p, i) => [f.pts[i], p, f.de, f.para]));
  for (const [a, b, A, B] of seg){ const x0 = Math.min(a[0], b[0]), x1 = Math.max(a[0], b[0]), y0 = Math.min(a[1], b[1]), y1 = Math.max(a[1], b[1]);
    for (const c of cx) if (x1 > c.x + 1 && x0 < c.x + c.w - 1 && y1 > c.y - 2 && y0 < c.y + c.h + 2) ruim.push(`trilha ${A}→${B} por cima de ${c.id}`); }
  for (let i = 0; i < seg.length; i++) for (let j = i + 1; j < seg.length; j++){ const [a, b, A] = seg[i], [c, d, B] = seg[j]; if (A == B) continue;
    for (const k of [0, 1]) if (a[k] == b[k] && c[k] == d[k] && Math.abs(a[k] - c[k]) < 5 && Math.min(Math.max(a[1 - k], b[1 - k]), Math.max(c[1 - k], d[1 - k])) - Math.max(Math.min(a[1 - k], b[1 - k]), Math.min(c[1 - k], d[1 - k])) > 5) ruim.push(`trilhas de ${A} e ${B} na mesma linha`); }
  for (const id of Object.keys(G.nos)) if (!L.caixas[id]) ruim.push(`sumiu: ${id}`);
  const quer = LY.arestas(G).map(f => f.de + '>' + f.para + '>' + (f.en ?? '')).sort() + '', tem = L.fios.map(f => f.de + '>' + f.para + '>' + (f.en ?? '')).sort() + ''; if (quer != tem) ruim.push('trilha a mais ou a menos');
  for (const f of L.fios){ const a = L.caixas[f.de], b = L.caixas[f.para], p = f.pts[0], q = f.pts[f.pts.length - 1]; if (p[0] != a.x + a.w || p[1] != a.y + LY.K.SY || q[0] != b.x || q[1] != b.y + b.geo.ent[f.en ?? 0]) ruim.push(`a trilha ${f.de}→${f.para} não toca os pinos`); }
  return [...new Set(ruim)];
}
const V0 = {nCenas: 8};
function varre(nome, G){
  const r = {nome, naoMonta: 0, ruim: [], ms: 0}, t0 = performance.now(); let L;
  try { L = LY.monta(G, V0); } catch (e){ r.ruim.push(`ERRO ${e.message} ${(e.stack || '').split('\n')[1] || ''}`); return r; }
  r.ms = performance.now() - t0; if (!L){ r.naoMonta = Object.keys(G.nos).length ? 1 : 0; return r; }
  r.ruim = confere(G, L); r.H = L.fios.filter(f => f.k == 'H').length; r.fios = L.fios.length; r.grupos = L.E.gr.map(g => g.t); return r;
}

/* 1. VOLTA: a mesa do clicável → OVERLAYS/BINDINGS de verdade (o id da fileira = o rótulo do clicável) → topo */
function real(g){
  const ov = [], bd = {}; let n = 0;
  const atomo = (id, de, no) => { const o = {file: de ? '@' + de : '@-', dup: ++n, id}, k = o.file + '#' + o.dup, m = /^[▒↺] (\S+)/.exec(no.ref || '');
    ov.push(o); bd[k] = {shaders: [{file: (no.nv == 1 ? 'gen:' : 'fx:') + id, id: id + '_a', ...(m ? {ins: ['@' + m[1]]} : {})}]}; };
  for (const f of g.faixas){ let ant = f.de || null;
    for (const id of f.etapas){ const no = g.nos[id];
      if (no.nv == 1 && /^(cam|vid)$/.test(no.im)) ov.push({file: 'src:' + id, id}); else atomo(id, ant, no);
      ant = id; } }
  for (const [id, no] of Object.entries(g.nos)){ if (no.nv < 3) continue;
    if (no.en) ov.push({kind: 'mix', id, layers: no.en.map(e => ({from: '@' + e.de})).reverse()});   // (os dados vão de trás pra frente; na tela, em cima = na frente)
    else if (no.nv == 5) ov.push({kind: 'out', id, layers: no.de ? [{from: '@' + no.de}] : []});
    else atomo(id, no.de, no); }
  (g.soltos || []).forEach((s, i) => { const o = {file: '@-', dup: ++n, id: 'solto' + i}; ov.push(o); bd['@-#' + n] = {shaders: [{file: 'fx:' + s}]}; });
  return {ov, bd};
}
const volta = [], resultados = [];
for (const [nome, fn] of [['pequena', C.cenaPequena], ['grande', C.cenaGrande], ['lotada', C.cenaLotada]]){
  const g = fn(), {ov, bd} = real(g), T = topo(ov, bd, f => f.startsWith('gen:') ? 'gerador' : '');
  const rid = r => { const u = T.un[r]; return u && u.row.id; }, erros = [];
  // o rótulo de cada caixa = o do clicável (menos o MIX: M1/M2 no lugar de M1/M) e a forma igual
  const faixa = T.G.faixas.map(f => ({l: f.l, de: f.de && rid(f.de), etapas: f.etapas.map(rid)}));
  const orig = g.faixas.map(f => ({l: f.l, de: f.de, etapas: f.etapas}));
  if (JSON.stringify(faixa) != JSON.stringify(orig)) erros.push(`faixas: ${JSON.stringify(faixa)}\n  clicável: ${JSON.stringify(orig)}`);
  for (const [r, no] of Object.entries(T.G.nos)){ const id = rid(r), o = g.nos[id];
    if (!o){ erros.push(`${r} (${id}) não existe no clicável`); continue; }
    if (o.en == null && r != id) erros.push(`rótulo ${r} ≠ ${id}`);
    if (no.nv != o.nv) erros.push(`${id}: nível ${no.nv} ≠ ${o.nv}`);
    if (!o.en && o.nv >= 3 && rid(no.de) != o.de) erros.push(`${id}: lê ${rid(no.de)} ≠ ${o.de}`);
    if (o.en){ const a = (no.en || []).map(e => rid(e.de)).join(), b = o.en.map(e => e.de).join(); if (a != b) erros.push(`${id}: entradas ${a} ≠ ${b}`); }
    const rf = (no.ref || '').replace(/\S+$/, x => rid(x) || x); if (rf != (o.ref || '')) erros.push(`${id}: marca “${rf}” ≠ “${o.ref || ''}”`); }
  if (T.G.soltos.length != (g.soltos || []).length) erros.push(`soltos ${T.G.soltos.length} ≠ ${(g.soltos || []).length}`);
  volta.push({nome, erros});
  // veste com a roupa do clicável (os mesmos controles) e o mesmo botão: o layout tem de dar o MESMO mapa
  const G = veste(T, u => { const o = g.nos[u.row.id] || {}; return {nm: o.nm || u.file, im: o.im, cs: o.cs || [], inf: o.inf, infm: o.infm}; },
    (u, x) => { const o = g.nos[u.row.id]; const e = o.en[o.en.length - 1 - x.i]; return {nm: e.nm, md: e.md, c: e.c}; });
  resultados.push(Object.assign(varre('clicável:' + nome, G), {clicavel: 1}));
}

/* 2. as cenas de verdade: roupa = a dos átomos (knobs, opções, movimento), como a caixa do dash mostra */
const M = entrada.meta, cat = f => (M[f] || {}).cat || '';
const pct = v => Math.round(Math.max(0, Math.min(1, +v || 0)) * 100);
const quem = m => !m ? {q: 'mao', r: ''} : (m.b || []).includes('lfo') || m.lfo ? {q: 'alt', r: 'LFO', g: '∿'} : (m.b || []).length ? {q: 'som', r: String(m.b[0]).toUpperCase().slice(0, 6), g: '∿'} : {q: 'alt', r: 'ALT', g: '∿'};
const roupa = (u, r) => {
  if (u.kind == 'src') return {nm: String(u.file).split(/[\/:]/).pop().replace(/\.[^.]*$/, '').slice(0, 24) || 'fonte', cs: [], inf: [String(u.file).slice(0, 30)], infm: String(u.file).slice(0, 16)};
  if (u.kind == 'mix') return {nm: u.row.nome || 'MIX', cs: []};
  if (u.kind == 'out') return {nm: (u.row.nome || 'saída').toUpperCase(), cs: [{n: 'master', v: 100, q: 'mao', r: ''}], inf: ['telão'], infm: 'telão'};
  const m = M[u.file] || {knobs: [], os: {}, nome: String(u.file).split('/').pop()}, fx = u.it.fx || {}, mod = u.it.mod || {};
  return {nm: m.nome.toLowerCase().slice(0, 24), cs: m.knobs.map(([n, d]) => ({n, v: pct(fx[n] ?? d), ...quem(mod[n]), ...(m.os[n] ? {os: m.os[n], v: 0} : {})}))};
};
const ent = (u, x, de) => ({nm: de, md: x.L.blend || 'normal', c: {n: 'opac.', v: pct(x.L.opacity ?? 1), q: 'mao', r: ''}});
for (const [nome, ov, bd] of entrada.reais){
  const T = topo(ov, bd, cat), G = veste(T, roupa, ent);
  const perdidos = [];   // toda unidade vira caixa ou solto; todo de/en aponta pra uma caixa
  for (const [r, no] of Object.entries(G.nos)){ for (const d of [no.de, ...(no.en || []).map(e => e.de)]) if (d && !G.nos[d]) perdidos.push(`${r} lê ${d}, que não é caixa`); }
  const R = varre(nome, G); R.perdidos = perdidos; R.caixas = Object.keys(G.nos).length; R.soltos = G.soltos.length; R.faixas = G.faixas.length;
  resultados.push(R);
}
/* 3. os casos raros do formato de verdade (cada um: o topo responde o que se espera, e o mapa monta) */
const casos = [];
const caso = (nome, ov, bd, espera, lt) => { let erro = null, T;
  try { T = topo(ov, bd, f => /Gera/.test(f) ? 'gerador' : '', lt); const x = espera(T.G, T.un); if (x !== true) erro = x || 'não bateu'; }
  catch (e){ erro = 'ERRO ' + e.message; }
  if (!erro){ const G = veste(T, (u, r) => ({nm: r, cs: [{n: 'força', v: 50, q: 'mao', r: ''}]}), (u, x, de) => ({nm: de, md: 'normal', c: {n: 'opac.', v: 100, q: 'mao', r: ''}}));
    const R = varre('caso ' + nome, G); if (R.naoMonta || R.ruim.length) erro = 'mapa: ' + [...(R.naoMonta ? ['não monta'] : []), ...R.ruim].slice(0, 3).join(' | '); }
  casos.push({nome, erro}); };
const at = (file, o = {}) => ({shaders: [{file, ...o}]}), J = x => JSON.stringify(x);
caso('solto e gerador', [{file: 'cam', id: 'c'}, {file: '@-', dup: 1, id: 's'}, {file: '@-', dup: 2, id: 'g'}, {kind: 'out', id: 'o', layers: [{from: '@c'}, {from: '@g'}]}],
  {'@-#1': at('Borrar'), '@-#2': at('Gera')}, G => G.soltos.length == 1 && G.nos.S1 && G.nos.S1.en && G.nos.S1.en.length == 2 && G.faixas.length == 2 || J(G));
caso('solto lido vira raiz', [{file: '@-', dup: 1, id: 's'}, {kind: 'mix', id: 'm', layers: [{from: '@s'}]}, {kind: 'out', id: 'o', layers: [{from: '@m'}]}],
  {'@-#1': at('Borrar')}, G => G.soltos.length == 0 && G.nos.A1 && G.nos.A1.nv == 1 && G.nos.M.en[0].de == 'A1' && G.nos.S1.de == 'M' || J(G));
caso('fileira sem átomo passa adiante', [{file: 'cam', id: 'c'}, {file: '@c', dup: 1, id: 'p'}, {file: '@p', dup: 2, id: 'e'}, {kind: 'out', id: 'o', layers: [{from: '@e'}]}],
  {'@c#1': {shaders: []}, '@p#2': at('Matiz')}, G => J(G.faixas) == J([{l: 'A', etapas: ['A1', 'A2']}]) && G.nos.S1.de == 'A2' || J(G));
caso('mixer: em cima = na frente (o último da lista)', [{file: 'a', id: 'a'}, {file: 'b', id: 'b'}, {file: 'c', id: 'c'}, {kind: 'mix', id: 'm', layers: [{from: '@a'}, {from: '@sumiu'}, {from: '@b'}, {from: '@c'}]}, {kind: 'out', id: 'o', layers: [{from: '@m'}]}], {},
  (G, un) => J(un.M.L.map(x => [x.L.from, x.i])) == J([['@c', 3], ['@b', 2], ['@a', 0]]) && J(G.nos.M.en.map(e => e.de)) == J(['A1', 'B1', 'C1']) && un.A1.file == 'c' || J([G, un.M.L]));
{ const lets = {a: 'A', b: 'B', d: 'B'};   // a letra é da caixa: c não tem (pega a 1ª livre), d repete a do b (fica com quem veio antes)
  caso('a letra guardada não muda com a ordem', [{file: 'a', id: 'a'}, {file: 'b', id: 'b'}, {file: 'c', id: 'c'}, {file: 'd', id: 'd'}, {kind: 'mix', id: 'm', layers: ['a', 'd', 'b', 'c'].map(x => ({from: '@' + x}))}, {kind: 'out', id: 'o', layers: [{from: '@m'}]}], {},
    (G, un) => J(G.nos.M.en.map(e => e.de + un[e.de].file)) == J(['C1c', 'B1b', 'D1d', 'A1a']) || J(G), u => lets[u.row.id]); }
caso('saída vazia e mix vazio', [{file: 'cam', id: 'c'}, {kind: 'mix', id: 'm', layers: []}, {kind: 'out', id: 'o', layers: []}], {},
  G => G.nos.M && G.nos.S1 && !G.nos.S1.de || J(G));
caso('átomo que lê a saída', [{file: 'cam', id: 'c'}, {kind: 'out', id: 'o', layers: [{from: '@c'}]}, {file: '@o', dup: 1, id: 'x'}], {'@o#1': at('Matiz')},
  G => G.nos.G1 && !G.nos.G1.de && G.nos.G1.ref == '↺ S1' || J(G));   // o fio voltaria: vira a marca de laço
caso('máscara e entrada B', [{file: 'cam', id: 'c'}, {file: 'vid', id: 'v'}, {file: '@c', dup: 1, id: 'e'}, {kind: 'out', id: 'o', layers: [{from: '@e'}]}],
  {'@c#1': {shaders: [{file: 'Matiz', ins: ['@v']}], matte: {items: [{file: 'Luma', ins: ['@v']}]}}},
  G => /▒ B1/.test(G.nos.A2.ref) && /máscara ▒ B1/.test(G.nos.A2.ref) || J(G));
caso('pilha antiga de 3 na fonte', [{file: 'cam', id: 'c'}, {kind: 'out', id: 'o', layers: [{from: '@c'}]}], {cam: {shaders: [{file: 'A'}, {file: 'B'}, {file: 'C'}]}},
  (G, un) => J(G.faixas) == J([{l: 'A', etapas: ['A1', 'A2', 'A3', 'A4']}]) && G.nos.S1.de == 'A4' && un.A3.j == 1 && un.A3.key == 'cam' || J(G));
caso('ramo do meio de uma pilha', [{file: 'cam', id: 'c'}, {file: '@i2', dup: 1, id: 'r'}, {kind: 'out', id: 'o', layers: [{from: '@c'}, {from: '@r'}]}],
  {cam: {shaders: [{file: 'A', id: 'i1'}, {file: 'B', id: 'i2'}, {file: 'C', id: 'i3'}]}, '@i2#1': at('Matiz')},
  G => J(G.faixas) == J([{l: 'A', etapas: ['A1', 'A2', 'A3', 'A4']}, {l: 'B', de: 'A3', etapas: ['B4']}]) || J(G));
caso('laço sem fonte', [{file: '@y', dup: 1, id: 'x'}, {file: '@x', dup: 2, id: 'y'}, {kind: 'out', id: 'o', layers: [{from: '@y'}]}],
  {'@y#1': at('A'), '@x#2': at('B')}, G => !!G.nos.S1 || J(G));
caso('cena antiga sem saída (migrate_graph)', entrada.antiga, {}, G => G.nos.S1 && G.nos.S1.en && G.nos.S1.en.length == 2 || J(G));
/* 4. a CAIXA NOVA e as MUDANÇAS AO ACASO: uma mesa de mentira (fontes, efeitos, mixers, saídas) passando pelo topo de verdade a cada passo */
const novas = [], acaso = {passos: 0, erros: [], recusas: 0, moveu: 0, novos: 0, grupos: 0};
{ const mesa = () => ({ov: [{file: 'cam', id: 'c'}, {file: 'vid', id: 'v'}, {file: '@c', dup: 1, id: 'e1'}, {file: '@e1', dup: 2, id: 'e2'}, {file: '@v', dup: 3, id: 'f1'},
    {kind: 'mix', id: 'm', layers: [{from: '@f1'}, {from: '@e2'}]}, {file: '@m', dup: 4, id: 'g1'}, {kind: 'out', id: 'o', layers: [{from: '@g1'}]}, {kind: 'out', id: 'p', layers: [{from: '@e1'}]}], n: 4, gr: null});
  const lugar = {}, grafo = M => { const bd = {}; for (const o of M.ov) if (!o.kind && o.file[0] == '@') bd[o.file + '#' + o.dup] = {shaders: [{file: 'E', id: 'a_' + o.id}]};
    const T = topo(M.ov, bd, () => ''), id = r => T.un[r].row.id;
    const G = veste(T, (u, r) => ({nm: r, cs: u.kind === 'atom' ? [{n: 'força', v: 50, q: 'mao', r: ''}, ...(u.row.id > 'f' ? [{n: 'giro', v: 20, q: 'alt', r: 'LFO1'}] : [])] : [], ...(u.kind == 'mix' ? {inf: ['+']} : {}), ...(M.casa && M.casa[u.row.id] ? {casa: M.casa[u.row.id]} : {})}),
      (u, x, de) => ({nm: de, md: 'normal', c: {n: 'opac.', v: 100, q: 'mao', r: ''}})); if (M.gr) G.grupos = M.gr; return {G, T, id}; };
  const grava = (M, E, id) => { M.casa = Object.fromEntries(Object.entries(E.cx).map(([r, b]) => [id(r), [b.c, b.r]])); M.gr = E.gr.map(g => ({...g})); };
  const onde = M => { const {G, id} = grafo(M), E = LY.casas(G); return Object.fromEntries(Object.entries(E.cx).map(([r, b]) => [id(r), b.c + ',' + b.r])); };
  const caso2 = (nome, mexe, quer) => { const M = mesa(), a = grafo(M); grava(M, LY.casas(a.G), a.id); const antes = onde(M); mexe(M); const d = onde(M), x = quer(d, antes); novas.push({nome, erro: x === true ? null : JSON.stringify([x, antes, d])}); };
  const le = (M, id) => M.ov.find(o => o.id == id), novo = (M, id, de) => { M.ov.push({file: '@' + de, dup: ++M.n, id}); };
  caso2('gravar não muda nada', () => {}, (d, a) => JSON.stringify(d) == JSON.stringify(a));
  caso2('no meio do fio e2 → mix: abre uma coluna entre os dois', M => { novo(M, 'n', 'e2'); le(M, 'm').layers[1].from = '@n'; }, (d, a) => d.n == '3,0' && d.e2 == a.e2 && d.m[0] == +a.m[0] + 1 || 'n devia ficar em 3,0');
  caso2('depois do último (g1): a coluna do lado', M => { novo(M, 'n', 'g1'); le(M, 'o').layers[0].from = '@n'; }, (d, a) => d.n == (+a.g1[0] + 1) + ',' + a.g1.slice(2) || d.n);
  caso2('em paralelo (lê a câmera, como e1): a mesma coluna, embaixo', M => novo(M, 'n', 'c'), (d, a) => d.n[0] == '1' && d.n != a.e1 && d.e1 == a.e1 || d.n);
  caso2('fonte nova: na coluna das fontes, embaixo', M => M.ov.push({file: 'foto', id: 'n'}), (d, a) => d.n == '0,2' || d.n);
  caso2('saída nova lendo o mix: na coluna das saídas', M => M.ov.push({kind: 'out', id: 'n', layers: [{from: '@m'}]}), (d, a) => d.n[0] == d.o[0] && new Set([d.n, d.o, d.p]).size == 3 || d.n);
  caso2('apagar o efeito do meio: a coluna dele some', M => { M.ov = M.ov.filter(o => o.id != 'e2'); le(M, 'm').layers[1].from = '@e1'; }, (d, a) => d.m[0] == +a.m[0] - 1 || d.m);
  /* os LIMITES: o que a placa recusa (e por quê), e o que aceita */
  { const M = mesa(), {G, id} = grafo(M), E = LY.casas(G), de = i => Object.keys(E.cx).find(r => id(r) == i), ult = E.cols - 1 - E.cx[de('g1')].c, gi = E.gr.findIndex(g => g.t == 'EFEITOS A');
    const p = (i, d, g = null) => LY.plano(E, g == null ? [de(i)] : LY.doGr(E, E.gr[g]), g, d), lim = (nome, q, quer) => novas.push({nome: 'limite: ' + nome, erro: quer(q || {}) ? null : JSON.stringify(q)});
    lim('fonte não sai da coluna', p('c', {dc: 1}), q => q.limite && /fonte/.test(q.nao)); lim('saída não sai da coluna', p('o', {dc: -1}), q => q.limite && /saída/.test(q.nao));
    lim('efeito não entra nas fontes', p('e1', {dc: -1}), q => q.limite && /fontes/.test(q.nao)); lim('efeito não entra nas saídas', p('g1', {dc: ult + 1}), q => q.limite && /saídas/.test(q.nao));
    lim('abrir coluna antes das fontes', p('e1', {k: 0}), q => q.limite); lim('abrir coluna depois das saídas', p('e1', {k: E.cols}), q => q.limite);
    lim('acima da primeira linha', p('c', {dr: -1}), q => q.nao); lim('abaixo da linha de sobra', p('v', {dr: 2}), q => q.nao); lim('a linha de sobra vale', p('v', {dr: 1}), q => q.faz);
    lim('fonte troca com fonte', p('c', {dr: 1}), q => /^troca/.test(q.txt)); lim('ocupada troca', p('e1', {dc: 1}), q => /^troca/.test(q.txt)); lim('vazia aceita', p('f1', {dc: 1}), q => q.txt == 'casa livre');
    lim('grupo não passa por cima de caixa', p(0, {dr: 1}, gi), q => q.nao); lim('grupo anda pra linha vazia', p(0, {dr: 2}, gi), q => q.faz); }
  let sm = 7; const ale = n => (sm = (sm * 1103515245 + 12345) % 2147483648) % n, de1 = L => L[ale(L.length)];
  for (let rodada = 0; rodada < 6; rodada++){ const M = mesa();
    for (let p = 0; p < 90; p++){ const {G, id} = grafo(M), E = LY.casas(G), ids = Object.keys(E.cx), F0 = LY.arestas(G).map(f => f.de + f.para) + ''; let q = null, nome = ''; acaso.passos++;
      const t = ale(10);
      if (t < 6){ const gi = E.gr.length && t < 2 ? ale(E.gr.length) : null, sel = gi != null ? LY.doGr(E, E.gr[gi]) : t == 5 ? [...new Set([de1(ids), de1(ids)])] : [de1(ids)];
        const d = ale(4) ? {dc: ale(5) - 2, dr: ale(5) - 2} : {k: ale(E.cols + 1), dr: ale(3) - 1}; nome = `mover ${sel} ${JSON.stringify(d)}${gi != null ? ' grupo' : ''}`; q = LY.plano(E, sel, gi, d); if (q.faz){ q.faz(); LY.arruma(E); acaso.moveu++; } else acaso.recusas++; grava(M, E, id); }
      else if (t == 6){ const L = ids.filter(i => E.cx[i].z == 1); if (L.length > 1){ nome = 'agrupar'; LY.agrupa(E, [de1(L), de1(L)], 'G', 'g' + p); LY.arruma(E); acaso.grupos++; } grava(M, E, id); }
      else { grava(M, E, id); const fx = M.ov.filter(o => !o.kind && o.file[0] == '@');
        if (t == 7 && fx.length > 2){ const o = de1(fx); nome = 'apagar ' + o.id; M.ov = M.ov.filter(x => x != o); for (const x of M.ov){ if (x.file == '@' + o.id) x.file = o.file, x.dup = ++M.n; for (const l of x.layers || []) if (l.from == '@' + o.id) l.from = o.file; } }
        else if (t == 8 && M.ov.length < 26){ const a = de1(M.ov.filter(o => o.kind != 'out')), n = 'n' + rodada + '_' + p; nome = `nova ${n} depois de ${a.id}`; acaso.novos++; const lay = ale(3) ? null : 1; M.ov.push(lay ? {kind: 'mix', id: n, layers: [{from: '@' + a.id}, {from: '@' + de1(M.ov.filter(o => o.kind != 'out' && o != a) ).id}]} : {file: '@' + a.id, dup: ++M.n, id: n}); if (ale(2)) for (const x of M.ov) if (x.id != n) for (const l of x.layers || []) if (l.from == '@' + a.id){ l.from = '@' + n; break; } }
        else { const m = de1(M.ov.filter(o => o.kind)); nome = 'religar ' + m.id; m.layers = [{from: '@' + de1(M.ov.filter(o => o.kind != 'out' && o != m)).id}, ...(m.kind == 'mix' ? m.layers.slice(1) : [])]; } }
      const B = grafo(M), L = LY.monta(B.G, V0), ruim = L ? confere(B.G, L) : ['não montou']; if (t < 7 && LY.arestas(B.G).map(f => f.de + f.para) + '' != F0) ruim.push('mover mudou os fios');
      if (ruim.length && acaso.erros.length < 6) acaso.erros.push(`rodada ${rodada}, passo ${p} (${nome}): ${ruim.slice(0, 3).join(' | ')}`); } } }
/* 5. (revisão, A1) o PLUGUE do movimento ocupa o vão antes da caixa: com 0, 1, 2 e todos os efeitos com movimento, nenhum fio passa por dentro de
   caixa nem fica sem caminho. Em cada mesa daqui (a fixa dos gestos, faixas longas com pulos, o clicável e as cenas de verdade). */
const plugues = [];
{ const PLUG = {q: 'alt', r: 'LFO1', g: '∿'};
  const mesas = [];
  const jaMao = G => { const H = JSON.parse(JSON.stringify(G)); for (const no of Object.values(H.nos)) for (const k of [...(no.cs || []), ...(no.en || []).map(e => e.c)]){ k.q = 'mao'; k.r = ''; delete k.g; } return H; };
  const deOv = (nome, ov, bd) => { const T = topo(ov, bd, () => ''); mesas.push([nome, jaMao(veste(T, (u, r) => ({nm: r, cs: u.kind === 'atom' ? [{n: 'força', v: 50}, {n: 'giro', v: 20}, {n: 'limiar', v: 20}] : []}),
    (u, x, de) => ({nm: de, md: 'normal', c: {n: 'opac.', v: 100}})))]); };
  // a mesa fixa dos gestos (v6_open): câmera → Contornar → Matiz; o MIX lê as três; três saídas
  deOv('a fixa dos gestos', [{file: 'cam', id: 'c'}, {file: '@c', dup: 1, id: 'e1'}, {file: '@e1', dup: 2, id: 'e2'}, {kind: 'mix', id: 'm', layers: [{from: '@c'}, {from: '@e1'}, {from: '@e2'}]},
    {kind: 'out', id: 'o', layers: [{from: '@m'}]}, {kind: 'out', id: 'p', layers: [{from: '@e1'}]}, {kind: 'out', id: 'q', layers: [{from: '@c'}]}], {'@c#1': at('A'), '@e1#2': at('B')});
  // duas faixas de 5 efeitos; o MIX lê a fonte, o meio e o fim de cada uma; dois efeitos gerais; uma saída lê o MIX direto
  { const ov = [], bd = {}; let n = 0; const lay = [];
    for (const f of ['a', 'b']){ ov.push({file: f, id: f}); let ant = f; lay.push({from: '@' + f});
      for (let i = 1; i <= 5; i++){ const id = f + i; ov.push({file: '@' + ant, dup: ++n, id}); bd[`@${ant}#${n}`] = at('E'); ant = id; if (i == 2 || i == 5) lay.push({from: '@' + id}); } }
    ov.push({kind: 'mix', id: 'm', layers: lay}, {file: '@m', dup: ++n, id: 'g1'}); bd['@m#' + n] = at('E'); ov.push({file: '@g1', dup: ++n, id: 'g2'}); bd['@g1#' + n] = at('E');
    ov.push({kind: 'out', id: 'o', layers: [{from: '@g2'}]}, {kind: 'out', id: 'p', layers: [{from: '@m'}]});
    deOv('duas faixas com pulos', ov, bd); }
  for (const [nome, fn] of [['clicável pequena', C.cenaPequena], ['clicável grande', C.cenaGrande], ['clicável lotada', C.cenaLotada]]){ const g = fn(), {ov, bd} = real(g); deOv(nome, ov, bd); }
  for (const [nome, ov, bd] of entrada.reais) mesas.push([nome, jaMao(veste(topo(ov, bd, cat), roupa, ent))]);
  for (const [nome, G0] of mesas){
    const ids = Object.keys(G0.nos).filter(r => (G0.nos[r].cs || []).length), conj = [[], ...ids.map(r => [r])];
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) conj.push([ids[i], ids[j]]);
    conj.push(ids);
    const r = {nome, conj: 0, com: {}, ex: [], W: [0, 0]};
    for (const cj of conj){ const G = JSON.parse(JSON.stringify(G0)); for (const id of cj) for (const k of G.nos[id].cs) Object.assign(k, PLUG);
      const L = LY.monta(G, V0), n = cj.length > 2 ? 'todos' : cj.length, ruim = L ? confere(G, L) : []; r.conj++;
      if (cj.length == 0) r.W[0] = L ? L.W : 0; if (cj.length == ids.length) r.W[1] = L ? L.W : 0;
      if (ruim.length){ r.com[n] = (r.com[n] || 0) + 1; if (r.ex.length < 4) r.ex.push(`[${cj}] ` + ruim.slice(0, 3).join(' | ')); } }
    plugues.push(r); } }
process.stdout.write(JSON.stringify({volta, resultados, casos, novas, acaso, plugues}));
"""


def main():
    v = '-v' in sys.argv
    node = shutil.which('node') or next(iter(sorted(glob.glob(os.path.expanduser('~/.local/node-*/bin/node')), reverse=True)), None)   # (rodada 6) o node fora do PATH também
    if not node:
        print('mapa_layout: sem node aqui — pulei (o layout do mapa precisa do node pra rodar fora do navegador)')
        return 0
    antiga = D.migrate_graph([{'file': 'webcam:/dev/video0', 'opacity': 0.5}, {'file': 'default/a.mp4'}])
    entrada = {'antiga': antiga, 'bloco': bloco(), 'cena': os.path.join(RAIZ, 'design', 'prototipos-painel', 'clicavel', 'cena.js'), 'meta': meta(),
               'reais': cenas_reais()}
    p = subprocess.run([node, '-e', JS], input=json.dumps(entrada), capture_output=True, text=True, timeout=600)
    if p.returncode:
        print(p.stderr[-3000:])
        raise SystemExit('mapa_layout: o node falhou')
    r = json.loads(p.stdout)
    falhas = []
    for x in r['volta']:
        if x['erros']:
            falhas.append(f"VOLTA {x['nome']}: o topo não devolve a mesa do clicável:\n  " + '\n  '.join(x['erros'][:12]))
    for x in r['casos']:
        if x['erro']:
            falhas.append(f"caso {x['nome']}: {x['erro'][:400]}")
    print(f"  {len(r['casos'])} casos raros do formato de verdade: {sum(not x['erro'] for x in r['casos'])} ok")
    for x in r['novas']:
        if x['erro']:
            falhas.append(f"caixa nova ({x['nome']}): {x['erro'][:500]}")
    print(f"  {len(r['novas'])} lugares de caixa nova: {sum(not x['erro'] for x in r['novas'])} ok")
    a = r['acaso']
    print(f"  {a['passos']} mudanças ao acaso ({a['moveu']} moveram, {a['recusas']} recusadas, {a['novos']} caixas novas, {a['grupos']} grupos)")
    falhas += ['ao acaso: ' + e for e in a['erros']]
    if min(a['moveu'], a['recusas'], a['novos'], a['grupos']) < 20:
        falhas.append(f'as mudanças ao acaso quase não testaram: {a}')
    for x in r['plugues']:
        print(f"  movimento em 0, 1, 2 e todos os efeitos · {x['nome']}: {x['conj']} mapas, com problema: {sum(x['com'].values())}, largura {x['W'][0]:.0f} → {x['W'][1]:.0f}")
        if x['com']:
            falhas.append(f"movimento ({x['nome']}): {sum(x['com'].values())} de {x['conj']} mapas com problema:\n  " + '\n  '.join(x['ex']))
    for x in r['resultados']:
        cab = f"{x['nome']}: {x['ms']:.1f} ms, {x.get('fios', 0)} trilhas ({x.get('H', 0)} pelo corredor), molduras: {', '.join(x.get('grupos') or []) or 'nenhuma'}"
        if 'caixas' in x:
            cab += f" · {x['caixas']} caixas, {x['faixas']} faixas, {x['soltos']} soltos"
        print(' ', cab)
        if x['naoMonta']:
            falhas.append(f"{x['nome']}: não monta")
        if x['ruim']:
            falhas.append(f"{x['nome']}: {len(x['ruim'])} problemas:\n  " + '\n  '.join(x['ruim'][:12]))
        for q in x.get('perdidos') or []:
            falhas.append(f"{x['nome']}: {q}")
        if x['ms'] > 60:
            falhas.append(f"{x['nome']}: a placa levou {x['ms']:.0f} ms (a cada mudança de forma)")
    if falhas:
        print('\n'.join('FALHA ' + f for f in falhas))
        return 1
    print('mapa_layout ok')
    return 0


if __name__ == '__main__':
    sys.exit(main())
