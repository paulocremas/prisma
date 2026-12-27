"""PROTOTIPO da regra do desenho (27/12/2026), contra o dash5.html do d26d802. NAO mexe no repo:
    python3 prototipo.py ../../../dash5.html /tmp/prisma-desenho/out.html
gera a copia do dash5.html com 3 ideias atras de ?d=  (a = cotado, b = visao geral, c = gavetas no traco do mapa). Sem ?d = o de hoje."""
import sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def t(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
# ── flags e medidas
t("const MAPA = (() => {\nconst LY = (() => {", "const DZ = new URLSearchParams(location.search).get('d') || '', DA = DZ.includes('a'), DB = DZ.includes('b');\nif (DZ) document.body.classList.add(...[...DZ].map(x => 'd-' + x));\nconst MAPA = (() => {\nconst LY = (() => {")
t("const cw = px => px * 0.602;", "if (DA) Object.assign(K, {RL: 40, HEAD: 24, INFO: 26, L1: 20});\nconst cw = px => px * 0.602;")
t("const tagW = (k, px = 10) =>", "const tagW = (k, px = DA ? 13 : 10) =>")
t("const t12 = s => cw(12) * [...s].length, t11 = s => cw(11) * [...s].length;\n  let m = (modo == 'dob'", "const t12 = s => cw(DA ? 13 : 12) * [...s].length, t11 = s => cw(DA ? 13 : 11) * [...s].length;\n  let m = (modo == 'dob'")
t("+ (k.os ? Math.max(...k.os.map(o => [...o].length)) : valW(k));", "+ (k.os ? Math.max(...k.os.map(o => [...o].length)) : valW(k)) + (DA && k.lo != null ? 8 : 0);")
t("m = Math.max(m, cw(mini ? 11 : 12) * nv + 16", "m = Math.max(m, cw(mini ? 11 : DA ? 13 : 12) * nv + 16")
t('<span class="lg">clique = próxima</span>', "<span class=\"lg\">${DA ? 'clique: próx.' : 'clique = próxima'}</span>")
# ── (a) o plugue diz O QUE mexe
t("if (m.modo === 'disparo') return {q: 'alt', r: 'ENV' + n};", "if (DA && m.modo === 'disparo' && m.ev) return {q: 'alt', r: evTxt(m.ev.src).replace('seção ', '').split(' (')[0]};\n    if (DA && (m.b || []).includes('lfo') && m.lfo && m.lfo.r) return {q: 'alt', r: m.lfo.r + ' bat'};\n    if (m.modo === 'disparo') return {q: 'alt', r: 'ENV' + n};")
# ── (a) a faixa escrita na linha
t("""${esc(o.nome || k.n)}</span><span class="v">${esc(valTxt(k, v))}</span>${modo == 'mini' ? '' : barH(k, v)}${q}</div>`;""",
  """${esc(o.nome || k.n)}${DA && k.lo != null ? ` <span class="fxa">${k.lo}→${k.hi}</span>` : o.ve != null ? ` <b>vê-se ${o.ve}%</b>` : ''}</span><span class="v">${esc(valTxt(k, v))}</span>${modo == 'mini' ? '' : barH(k, v)}${q}</div>`;""")
# ── (a) contas prontas: quanto de cada entrada aparece no mixer; quanto vai pro telao
t("s += rowH(id, ci, en.c, m, {y: e.y + LY.K.L1, h: e.h - LY.K.L1, cf: fci == ci, nb: nbDe(ci)}); }", "s += rowH(id, ci, en.c, m, {y: e.y + LY.K.L1, h: e.h - LY.K.L1, cf: fci == ci, nb: nbDe(ci), ve: DA ? conta(no, e.i) : null}); }")
t("  const focoCaixa = () =>", """  // quanto de cada entrada APARECE: a ULTIMA da lista fica na frente e tapa as de antes. So' com a mistura normal e imagem que enche o quadro
  function conta(no, i){ const E = no.en || []; if (E.some(e => !/^(normal|desligada)$/.test(e.md))) return null;
    const on = e => e.md === 'desligada' ? 0 : vivo(e.c) / 100; let r = on(E[i]); for (let j = i + 1; j < E.length; j++) r *= 1 - on(E[j]); return Math.round(r * 100); }
  const focoCaixa = () =>""")
t("<span class=\"lg\">${sai ? (PRE.cena ? '● NO AR (o do ar)' : '● NO AR') :", "<span class=\"lg\">${sai ? (PRE.cena ? '● NO AR (o do ar)' : DA && cs[0] ? `● NO AR ${Math.round(vivo(cs[0]) * masterVal())}%` : '● NO AR') :")
t("const ks = [...new Set([...MAIN.querySelectorAll('.th canvas')].map(c => c.dataset.k))].slice(0, 25);", "const ks = [...new Set((DB ? [...MAIN.querySelectorAll('.vt')].sort((a, b) => pvVez(a) - pvVez(b)).map(e => e.querySelector('canvas')).filter(Boolean) : [...MAIN.querySelectorAll('.th canvas')]).map(c => c.dataset.k))].slice(0, 25);")
# ── (b) a visao geral em cima: 5 blocos, uma linha por faixa, clique = vai
t("  function lenteH(hh){", """  function visaoH(){
    const N = Object.entries(G.nos), dn = n => N.filter(([, x]) => x.nv == n).map(([r]) => r), tl = r => `<i class="vt ${foco && foco.id == r ? 'fo' : ''} ${G.nos[r].off ? 'of' : ''}" data-vg="${r}" title="${esc(r + ' ' + G.nos[r].nm)}"><span class="th" data-pv="${esc(pvKey(r))}"></span></i>`;
    const fx = G.faixas.map(f => [f.l, f.etapas.filter(r => G.nos[r].nv == 2)]).filter(x => x[1].length), of = dn(2).filter(r => G.nos[r].off).length;
    const bl = (n, t, c, h) => `<div class="vb5"><div class="vc"><b>${n} ${t}</b> ${c}</div><div class="vl">${h}</div></div>`, lin = r => `<div class="vf5">${r.map(tl).join('')}</div>`;
    const en = dn(3).reduce((a, r) => a + (G.nos[r].en || []).length, 0);
    return `<div class="visao">${bl(1, 'FONTE', dn(1).length, dn(1).map(r => lin([r])).join(''))}${bl(2, 'EFEITOS', `${dn(2).length} em ${fx.length} faixa${fx.length == 1 ? '' : 's'}${of ? ` · ${of} desligado${of > 1 ? 's' : ''}` : ''}`, fx.map(([l, e]) => `<div class="vf5"><b>${l}</b>${e.map(tl).join('')}</div>`).join(''))}${bl(3, 'MIX', `${en} entram`, lin(dn(3)))}${bl(4, 'GERAIS', dn(4).length, dn(4).length ? lin(dn(4)) : '')}${bl(5, 'SAÍDA', dn(5).length, lin(dn(5)))}<div class="vista5"></div></div>`; }
  const pvVez = e => (G.nos[e.dataset.vg] || {}).nv >= 3 ? 0 : e.classList.contains('na') ? 1 : 2;   // o atlas leva 25: 1o mix/gerais/saida, depois o que esta' na tela
  function marcaVista(){   // o que esta' na tela agora: borda branca, e a conta
    const ro = MAIN.querySelector('.rola'), v = MAIN.querySelector('.vista5'); if (!ro || !v) return; const R = ro.getBoundingClientRect(); let n = 0, tot = 0;
    for (const e of MAIN.querySelectorAll('[data-vg]')){ const b = MAIN.querySelector(`.bx[data-id="${e.dataset.vg}"]`); if (!b) continue; const r = b.getBoundingClientRect(), th = r.top + r.height * .3;
      const d = r.left >= R.left - 4 && r.right <= R.right + 4 && r.top >= R.top - 4 && th <= R.bottom; tot++; n += d; e.classList.toggle('na', d); }
    v.innerHTML = `<b>${n}</b> de ${tot}<br>na tela<br><span class="dim">faltam ${tot - n}</span>`; }
  function lenteH(hh){""")
t("""MAIN.innerHTML = `<div class="rola" style="height:${ha}px">""", """const hv = DB ? 34 + 23 * Math.max(2, Math.min(4, Math.max(G.faixas.length, 1))) : 0;
    MAIN.innerHTML = `${DB ? visaoH() : ''}<div class="rola" style="height:${ha - hv}px;top:${hv}px">""")
t("    andaQ(); andaL();\n  }\n  // a caixa em foco à vista", "    andaQ(); andaL();\n    if (DB){ marcaVista(); rola.addEventListener('scroll', marcaVista, {passive: true}); for (const e of MAIN.querySelectorAll('[data-vg]')) e.onclick = () => focaEm(e.dataset.vg); }\n  }\n  // a caixa em foco à vista")
t("const k = th.dataset.pv, pk = k + (th.closest('.painel') ? '|L' : '');", "const k = th.dataset.pv, pk = k + (th.closest('.painel') ? '|L' : th.closest('.visao') ? '|V' : '');")
CSSA = """
:host(.d-a){--dim:#98a0a9;font-size:13px}
:host(.d-a) .bx>h3,:host(.d-a) .cenas>h3{height:24px;font-size:13px}:host(.d-a) .bx>h3 .lg,:host(.d-a) .cenas>h3 .lg,:host(.d-a) .en1 .md,:host(.d-a) .info,:host(.d-a) .info [data-abre],:host(.d-a) .cenas div{font-size:13px}:host(.d-a) .bx>h3 [data-lg]{line-height:23px}
:host(.d-a) .bx.sai>h3 .lg{color:var(--ar)}:host(.d-a) .en1{height:20px}:host(.d-a) .en1 .md b{color:#fff}:host(.d-a) .info [data-abre]{height:24px}
:host(.d-a) .cheia .r{row-gap:2px;column-gap:4px}:host(.d-a) .cheia .bar,:host(.d-a) .cheia .seg{height:16px}:host(.d-a) .cheia .bar:before{content:"";position:absolute;inset:-6px 0}:host(.d-a) .seg i{border-color:#666}:host(.d-a) .bar{border-color:#666}
:host(.d-a){--mao:#69727c}:host(.d-a) .tg.mao{color:var(--dim)}:host(.d-a) .cenas>h3{white-space:nowrap}:host(.d-a) .fxa{color:var(--c)}:host(.d-a) .pl .tg{font-size:13px;line-height:20px}:host(.d-a) .nv{font-size:13px}:host(.d-a) .nv kbd{font-size:13px}
:host(.d-a) #vis .f,:host(.d-a) #tk{font-size:13px}
.visao{position:absolute;left:0;right:0;top:0;display:flex;gap:18px;padding:2px 0 6px;border-bottom:1px solid var(--ln);overflow:hidden;font-size:13px}
.vc{white-space:nowrap;margin-bottom:4px;color:var(--tx)}.vl{display:flex;flex-direction:column;flex-wrap:wrap;gap:3px 14px;max-height:92px;align-content:flex-start}
.vf5{display:flex;gap:3px;align-items:center;height:20px}.vf5>b{width:12px}
.vt{position:relative;width:34px;height:20px;border:1px solid #444;opacity:.55;cursor:pointer;background:#000}.vt .th{left:0;top:0;bottom:0;height:100%}.vt.na{border-color:#fff;opacity:1}.vt.fo{outline:2px solid var(--sel);opacity:1}.vt.of .th{opacity:.25}
.vista5{margin-left:auto;text-align:right;font-size:13px;line-height:19px;white-space:nowrap}
"""
t("""sh.innerHTML = `<style>${CSS}</style><div id="vis"></div><div id="main"></div>""", """if (DA) host.classList.add('d-a');
  sh.innerHTML = `<style>${CSS}""" + CSSA.replace(':host(.d-a){', ':host(.d-a){') + """</style><div id="vis" class="${DA ? '' : ''}"></div><div id="main"></div>""")
s = s.replace(".d-a ", ":host(.d-a) ") if False else s
# ── (a)+(c) CSS da pagina: cabecalho e gavetas
PG = """
<style>
body.d-a #faders .fader.fxamt .f-fill{background:var(--tx)!important}
body.d-a #blk,body.d-c #blk{background:#3a1517!important;background-image:none!important;box-shadow:none!important}body.d-a #blk::before,body.d-a #blk::after,body.d-c #blk::before,body.d-c #blk::after{display:none!important}
body.d-c{--pnl:var(--s1);--pnl-edge:var(--line2);--pnl-sh:none;--keyb:var(--s1);--keyb-h:var(--s3);--well-sh:none;--panel-font:"DejaVu Sans Mono",ui-monospace,monospace;--sans:"DejaVu Sans Mono",ui-monospace,monospace;--r:0px;--r2:0px}
body.d-c :is(#eq,#sos,.drawer,#left,.nmenu,#tpop,#toast),body.d-c :is(#eq,#sos,.drawer,#left,.nmenu,#tpop) *{border-radius:0!important;box-shadow:none!important;text-shadow:none!important;font-family:"DejaVu Sans Mono",ui-monospace,monospace!important;font-stretch:100%!important;letter-spacing:0!important}
body.d-c :is(#eq,#sos,#left,.nmenu,#tpop) :is(b,span,small,button,label,h6,p,div,select,input,summary,em){font-size:13px!important}
body.d-c :is(#eq .box,#eq .dh,.drawer .dh,#eq .seg button.on,#eq .kgroup,#eq .out-jan){background:var(--s1)!important;background-image:none!important}
body.d-c #eq .box{border:1px solid var(--line2)!important}body.d-c .drawer .dh,body.d-c #eq .dh{background:var(--s3)!important;border-bottom:0!important}
body.d-c #eq-tri{background:var(--bg)!important}body.d-c #eq .btn,body.d-c #left .btn{border:1px solid #666!important;background:none!important}
body.d-c #left{border:1px solid var(--line2)!important;background:var(--s1)!important}body.d-c #scenes .pad{background:none!important;border:1px solid var(--line2)!important}body.d-c #scenes .pad.active{border-color:var(--live)!important;color:var(--live)!important}
body.d-c #eq{width:min(700px,calc(100vw - 30px))!important;grid-template-columns:232px minmax(0,1fr)!important}body.d-c #eq :is(.k-lb,.k-val){max-width:none!important;overflow:visible!important;white-space:nowrap}
</style>
"""
i = s.rindex('</body>') if '</body>' in s else len(s)
s = s[:i] + PG + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
