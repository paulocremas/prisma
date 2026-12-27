"""O prototipo placa.html com teclado e mouse de verdade (CDP), sem motor:  .venv/bin/python design/regra-desenho/ferramentas/placa_teste.py [parte 1 a 4] [pasta das fotos]
1 = as 13 tarefas so' no TECLADO; 2 = as mesmas so' no MOUSE; 3 = limites da grade, letras, Esc, desfazer; 4 = 600 gestos sorteados conferindo a placa. Sem parte = as quatro ao mesmo tempo.
A placa: nenhuma trilha passa por cima de caixa, duas origens nunca dividem a mesma linha, uma caixa por casa, cada tipo na sua zona, mover nao muda ligacao."""
import sys, os, json, time, subprocess, urllib.request, tempfile, shutil, base64
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); sys.path.insert(0, R + '/tests'); import dash_gestos as T
if len(sys.argv) < 2 or not sys.argv[1].isdigit():
    ps = [subprocess.Popen([sys.executable, __file__, str(k)] + sys.argv[1:]) for k in (1, 2, 3, 4)]; sys.exit(max([p.wait() for p in ps]))
PARTE = int(sys.argv[1]); fotos = sys.argv[2] if len(sys.argv) > 2 else None; perfil = tempfile.mkdtemp(prefix='placa-'); PORTA = 9484 + PARTE
br = subprocess.Popen(['google-chrome', '--headless=new', f'--remote-debugging-port={PORTA}', '--user-data-dir=' + perfil, '--disable-gpu', '--window-size=1366,768', f'file://{R}/design/regra-desenho/placa.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
AL, CT, SH = 1, 2, 8
VK = {'ArrowLeft': 37, 'ArrowUp': 38, 'ArrowRight': 39, 'ArrowDown': 40, 'Enter': 13, 'Escape': 27, 'Delete': 46, 'Tab': 9, 'F2': 113, 'Home': 36, 'End': 35}
CONFERE = r"""
const E = P.E, L = P.PL, ruim = [], casas = {}; for (const [i, b] of Object.entries(E.cx)){ const k = b.c + ',' + b.r; if (casas[k]) ruim.push('duas na casa ' + k); casas[k] = i; if ((b.t == 'src') != (b.c == 0) || (b.t == 'out') != (b.c == E.cols)) ruim.push('fora da zona ' + i); }
E.gr.forEach((g, i) => { if (!P.doGr(g).length) ruim.push('grupo vazio'); if (g.c < 1 || g.c + g.w > E.cols) ruim.push('grupo fora'); E.gr.forEach((q, j) => { if (j > i && g.c < q.c + q.w && q.c < g.c + g.w && g.r < q.r + q.h && q.r < g.r + g.h) ruim.push('grupos em cima'); }); });
const seg = L.L.flatMap(l => l.pts.slice(1).map((p, i) => [l.pts[i], p, l.f.A, l.f.B]));
for (const [a, b, A, B] of seg){ const x0 = Math.min(a[0], b[0]), x1 = Math.max(a[0], b[0]), y0 = Math.min(a[1], b[1]), y1 = Math.max(a[1], b[1]); for (const [i, c] of Object.entries(E.cx)){ const x = L.X[c.c], y = L.Y[c.r]; if (x1 > x + 1 && x0 < x + 183 && y1 > y - 2 && y0 < y + P.alt(c) + 2) ruim.push(`trilha ${A}>${B} por cima de ${i}`); } }
for (let i = 0; i < seg.length; i++) for (let j = i + 1; j < seg.length; j++){ const [a, b, A] = seg[i], [c, d, B] = seg[j]; if (A == B) continue; for (const k of [0, 1]) if (a[k] == b[k] && c[k] == d[k] && Math.abs(a[k] - c[k]) < 5 && Math.min(Math.max(a[1 - k], b[1 - k]), Math.max(c[1 - k], d[1 - k])) - Math.max(Math.min(a[1 - k], b[1 - k]), Math.min(c[1 - k], d[1 - k])) > 5) ruim.push(`trilhas de ${A} e ${B} na mesma linha`); }
return [...new Set(ruim)]"""
try:
    for _ in range(80):
        try: pg = [p for p in json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORTA}/json/list', timeout=1)) if p['type'] == 'page' and 'placa' in p['url']][0]; break
        except Exception: time.sleep(.1)
    c = T.CDP(pg['webSocketDebuggerUrl']); c.send('Runtime.enable'); c.send('Emulation.setDeviceMetricsOverride', width=1366, height=680, deviceScaleFactor=1, mobile=False); time.sleep(.8)
    c.js("window.ERR = []; addEventListener('error', e => ERR.push(e.message)); document.querySelector('#zt').click(); return 1"); time.sleep(.2)
    w = lambda s=.05: time.sleep(s)
    def tecla(k, m=0, n=1):
        for _ in range(n):
            cod = VK.get(k, ord(k.upper()) if len(k) == 1 else 0); v = dict(key=k, code=('Key' + k.upper()) if len(k) == 1 and k.isalpha() else k, windowsVirtualKeyCode=cod, modifiers=m)
            c.send('Input.dispatchKeyEvent', type='rawKeyDown', **v); c.send('Input.dispatchKeyEvent', type='keyUp', **v)
        w()
    pt = lambda e: c.js(f"const p = {e}, t = P.tela.getBoundingClientRect(); return [p[0] + t.left, p[1] + t.top]"); so = lambda i, l, k=0: pt(f"P.so('{i}', '{l}', {k})"); tit = lambda i: pt(f"P.tit('{i}')"); at = lambda i: pt(f"P.pAt('{i}')"); ct = lambda i, k: (lambda p: [p[0] + 90, p[1]])(pt(f"P.pCt('{i}', {k})"))
    casa = lambda a, b: pt(f"P.pra([P.PL.X[{a}] + P.PL.wd[{a}] / 2, P.PL.Y[{b}] + 16])"); corredor = lambda k, r: pt(f"P.pra([P.PL.X[{k}] - 32, P.PL.Y[{r}] + 60])")
    fios = lambda: sorted(c.js("return P.fios().map(f => f.A + '>' + f.B)")); est = lambda: c.js("return JSON.stringify(P.E)"); lugar = lambda i: c.js(f"const b = P.E.cx['{i}']; return [b.c, b.r]"); vai = lambda i, k=-1: (c.js(f"P.vai('{i}', {k}); return 1"), w())
    def bom(o): r = c.js(CONFERE); assert r == [], (o, r)
    def letra(alvo):   # aperta a letra que esta' na tela em cima do destino
        q = c.js(f"const a = P.mao.al.find(a => {alvo}); return a && a.cod"); assert q, (alvo, c.js('return P.mao.al.map(a => a.txt)'))
        for k in q: tecla(k)
    def digita(t): c.send('Input.insertText', text=t); tecla('Enter'); w()
    def foto(n):
        if fotos: w(.15); open(f'{fotos}/{n}.png', 'wb').write(base64.b64decode(c.send('Page.captureScreenshot', format='png')['data']))
    F0 = fios(); assert F0 == ['A1>A2', 'A1>M', 'A1>S3', 'A2>A3', 'A2>M', 'A3>S2', 'M>S1'], F0; bom('abre'); foto(f'p{PARTE}-0')
    def passo_so(nome, gesto, espera, nada=False):
        a = est(); gesto(); w(); r = espera(); assert r is True, (nome, r, fios()); b = est(); bom(nome); assert (a == b) == nada, (nome, 'mudou' if nada else 'nao mudou')
        if not nada: tecla('z', CT); assert est() == a, (nome, 'Ctrl+Z nao voltou em 1 passo'); tecla('z', CT | SH); assert est() == b, (nome, 'refazer'); tecla('z', CT)
        assert c.js('return !P.mao'), nome; print('ok', nome)
    dif = lambda sai=(), entra=(): (lambda F: [F.remove(x) for x in sai] and 0 or sorted(F + list(entra)) == fios() or fios())(list(F0))
    ord_ = c.js('return P.TAR.map(t => t[0])')
    def tarefa(g, faz, espera):
        i = ord_.index(g); assert g == 'fio' and PARTE == 2 or c.js("return document.querySelector('#qd .ag').textContent") == str(i + 1), (g, 'a lista nao andou'); foto(f'p{PARTE}-{i + 1}'); a = est(); faz(); w(); r = espera(); assert r is True, (g, r); assert g in c.js('return P.FEZ'), (g, 'nao contou'); bom(g); print('ok', 'teclado' if PARTE == 1 else 'mouse', i + 1, g)
    if PARTE == 1:
        R_, L_, U_, D_ = 'ArrowRight', 'ArrowLeft', 'ArrowUp', 'ArrowDown'
        tarefa('anda', lambda: tecla(R_, 0, 3), lambda: c.js('return P.foco') == 'A3')
        tarefa('sai', lambda: (tecla('s'), foto('letras-s'), letra("a.s.id == 'S1'")), lambda: dif(['M>S1'], ['A3>S1']))
        tarefa('ent', lambda: (tecla(R_), tecla(D_, 0, 3), tecla('e'), foto('letras-e'), letra("a.s.id == 'A3'")), lambda: dif(['M>S1'], ['A3>S1', 'A3>M']))
        tarefa('tira', lambda: (tecla(U_, 0, 2), tecla('e'), foto('tira'), tecla('Delete')), lambda: dif(['M>S1', 'A1>M'], ['A3>S1', 'A3>M']))
        tarefa('ativ', lambda: (tecla(L_), tecla(D_), tecla('l'), foto('letras-l'), letra("a.at == 'LFO1'")), lambda: 'LFO1' in json.dumps(c.js('return P.E.cx.A3.kn')))
        tarefa('casa', lambda: tecla(D_, AL), lambda: lugar('A3') == [2, 1])
        tarefa('limite', lambda: (tecla('Home'), tecla(R_, AL)), lambda: lugar('A1') == [0, 0])
        tarefa('novo', lambda: (tecla(R_), tecla('Enter'), foto('menu'), tecla('3')), lambda: 'A2>E1' in fios() and lugar('E1') == [2, 0])
        tarefa('grupo', lambda: (vai('A3'), tecla(U_, SH), tecla('g', CT), digita('meu')), lambda: any(g['t'] == 'meu' for g in c.js('return P.E.gr')) or c.js('return P.E.gr')); F = fios()
        x0 = lugar('A3'); tarefa('move', lambda: (tecla('g'), tecla(R_, AL)), lambda: (fios() == F and lugar('A3')[0] > x0[0]) or (lugar('A3'), x0))
        tarefa('solta', lambda: (tecla('Escape'), vai('A3'), tecla('d')), lambda: c.js("return P.solta('A3')"))
        tarefa('fio', lambda: (tecla('i'), foto('letras-i'), letra("a.fio.B == 'S3'")), lambda: 'A1>A3' in fios() and 'A3>S3' in fios())
        tarefa('volta', lambda: tecla('z', CT), lambda: c.js("return P.solta('A3')")); foto('fim-teclado')
    if PARTE == 2:
        tarefa('anda', lambda: c.click(*tit('A3')), lambda: c.js('return P.foco') == 'A3'); pux = lambda: c.drag([(lambda v: v)(x) for x in c.js("const v = P.TAR[+document.querySelector('#qd .ag').textContent - 1][3](), r = P.tela.getBoundingClientRect(); return v.map(p => [p[0] + r.left, p[1] + r.top])")])
        tarefa('sai', pux, lambda: dif(['M>S1'], ['A3>S1'])); tarefa('ent', pux, lambda: dif(['M>S1'], ['A3>S1', 'A3>M'])); tarefa('tira', pux, lambda: dif(['M>S1', 'A1>M'], ['A3>S1', 'A3>M'])); tarefa('ativ', pux, lambda: 'LFO1' in json.dumps(c.js('return P.E.cx.A3.kn')))
        tarefa('casa', pux, lambda: lugar('A3') == [2, 1] or lugar('A3')); tarefa('limite', lambda: c.drag([tit('A1'), casa(2, 0)]), lambda: lugar('A1') == [0, 0])
        def novo(): c.click(*c.js("const r = document.querySelector('#mfx').getBoundingClientRect(); return [r.left + 9, r.top + 9]")); w(); t = tit('E1'); c.drag([t, (t[0] + 20, t[1] + 20), pt("P.pra((l => [(l.pts[0][0] + l.pts[1][0]) / 2, l.pts[0][1]])(P.PL.L.find(l => l.f.A == 'A1' && l.f.B == 'A2')))")])
        tarefa('novo', novo, lambda: 'A1>E1' in fios() and 'E1>A2' in fios() or fios())
        tarefa('grupo', lambda: (c.drag([pt("P.pra([P.PL.X[1] - 30, P.PL.Y[1] - 60])"), pt("P.pra([P.PL.X[2] + 100, P.PL.Y[0] + 60])")]), w(), tecla('g', CT), digita('meu')), lambda: any(g['t'] == 'meu' for g in c.js('return P.E.gr')) or c.js('return P.E.gr')); F = fios()
        def grupo(): t = pt("(r => P.pra([r[0] + 60, r[1] + 11]))(P.rectG(P.E.gr.find(g => g.t == 'meu')))"); c.drag([t, (t[0] + 10, t[1] + 60), (t[0], casa(1, 1)[1])]); w()
        tarefa('move', grupo, lambda: fios() == F and lugar('A2')[1] == 1 or lugar('A2')); foto('grupo-movido')
        def sacode(): 
            x, y = tit('A3'); M = lambda a, b: c.mouse('mouseMoved', a, b, 'left', 0, 1); c.mouse('mouseMoved', x, y); c.mouse('mousePressed', x, y, 'left', 1, 1)
            for k in range(8): M(x, y); M(x + (50 if k % 2 else -50), y)
            M(x, y); w(); c.mouse('mouseReleased', x, y, 'left', 1, 0)
        vai('A3'); tarefa('solta', sacode, lambda: c.js("return P.solta('A3')")); f = pt("P.pra((l => { const p = l.pts, n = p.length; return [(p[n - 1][0] + p[n - 2][0]) / 2, p[n - 1][1]]; })(P.PL.L.find(l => l.f.B == 'A2')))")
        t = tit('A3'); tarefa('fio', lambda: c.drag([t, (t[0] + 10, t[1] + 20), f]), lambda: 'A3>A2' in fios() or fios()); tarefa('volta', lambda: tecla('z', CT), lambda: c.js("return P.solta('A3')"))
    if PARTE == 3:
        # mouse: casa livre, troca, corredor, fora da zona, vazio
        passo_so('casa livre', lambda: c.drag([tit('A3'), casa(2, 2)]), lambda: lugar('A3') == [2, 2] and fios() == F0)
        passo_so('casa ocupada = troca', lambda: c.drag([tit('A2'), casa(2, 0)]), lambda: lugar('A2') == [2, 0] and lugar('A3') == [1, 0] and fios() == F0)
        passo_so('corredor = abre coluna', lambda: c.drag([tit('M'), corredor(2, 0)]), lambda: [lugar(i) for i in ('A2', 'M', 'A3')] == [[1, 0], [2, 0], [3, 0]] and fios() == F0 or [lugar(i) for i in ('A2', 'M', 'A3')])
        passo_so('efeito na coluna das fontes = para na 1a', lambda: c.drag([tit('A2'), casa(0, 0)]), lambda: lugar('A2') == [1, 0], nada=True)
        passo_so('efeito na coluna das saidas = para na ultima antes', lambda: c.drag([tit('A2'), casa(5, 1)]), lambda: lugar('A2') == [3, 1] or lugar('A2'))
        passo_so('saida so sobe e desce', lambda: c.drag([tit('S1'), tit('S2')]), lambda: lugar('S1')[1] == 1 and lugar('S2')[1] == 0)
        passo_so('fonte no meio = volta', lambda: c.drag([tit('A1'), casa(3, 0)]), lambda: lugar('A1') == [0, 0], nada=True)
        def esc(): c.drag([tit('A2'), casa(2, 2)], cancel=True)
        a = est(); esc(); w(); assert est() == a and c.js('return !P.mao'); print('ok Esc no arrasto')
        o = so('S2', 'in'); c.click(*o); w(); assert c.js('return !!P.mao'); c.click(*so('A1', 'out')); w(); assert dif(['A3>S2'], ['A1>S2']) is True, fios(); tecla('z', CT); assert est() == a; print('ok clique e clique')
        if fotos:   # no meio do arrasto: casa, corredor; e a janela menor
            for nome_, q in (('arrasto-casa', casa(3, 0)), ('arrasto-corredor', corredor(2, 0))):
                x, y = tit('A3'); c.mouse('mouseMoved', x, y); c.mouse('mousePressed', x, y, 'left', 1, 1); c.mouse('mouseMoved', x + 9, y + 9, 'left', 0, 1); c.mouse('mouseMoved', *q, 'left', 0, 1); foto(nome_); tecla('Escape'); c.mouse('mouseReleased', *q, 'left', 1, 0); w(); assert est() == a
            c.send('Emulation.setDeviceMetricsOverride', width=1000, height=600, deviceScaleFactor=1, mobile=False); w(.2); foto('menor'); c.send('Emulation.setDeviceMetricsOverride', width=1366, height=680, deviceScaleFactor=1, mobile=False); w(.2)
        # teclado
        vai('A2'); passo_so('Alt+seta troca', lambda: tecla('ArrowRight', AL), lambda: lugar('A2') == [2, 0] and lugar('A3') == [1, 0]); vai('A2'); passo_so('Alt+Shift+seta abre coluna', lambda: tecla('ArrowRight', AL | SH), lambda: [lugar(i)[0] for i in ('A3', 'A2', 'M')] == [1, 2, 3] or [lugar(i)[0] for i in ('A3', 'A2', 'M')])
        vai('A2'); tecla('g'); passo_so('grupo pula o vizinho', lambda: tecla('ArrowRight', AL), lambda: [lugar(i)[0] for i in ('M', 'A2', 'A3')] == [1, 2, 3] or [lugar(i)[0] for i in ('M', 'A2', 'A3')])
        vai('S1'); passo_so('E na saida, Enter = o realcado', lambda: (tecla('e'), tecla('Tab'), tecla('Enter')), lambda: fios() != F0); vai('A3'); a = est(); tecla('s'); tecla('ArrowRight'); foto('realce'); tecla('Escape'); assert est() == a and c.js('return !P.mao'); print('ok Esc nas letras')
        vai('A3', 1); passo_so('Del solta o ativador', lambda: tecla('Delete'), lambda: c.js('return P.E.cx.A3.kn[1].mv') == []); vai('LFO1'); passo_so('S na faixa', lambda: (tecla('s'), foto('letras-faixa'), letra("a.ct && a.ct[0] == 'S2'")), lambda: c.js('return P.E.cx.S2.in[0].mv') == ['LFO1'])
        vai('kick'); passo_so('evento -> envelope', lambda: (tecla('s'), letra("a.at == 'ENV1'")), lambda: c.js("return P.E.at.find(a => a.id == 'ENV1').de") == 'kick'); vai('A3', 1); a = est(); tecla('=', 0, 4); assert c.js('return P.E.cx.A3.kn[1].v') == 64; tecla('z', CT); assert est() == a; print('ok valor = um passo')
        vai('A2'); passo_so('Shift+Del apaga e fecha', lambda: tecla('Delete', SH), lambda: 'A1>A3' in fios() and not c.js('return !!P.E.cx.A2')); vai('A1'); passo_so('fonte nao vai de lado', lambda: tecla('ArrowRight', AL), lambda: True, nada=True)
        for k in range(3): tecla('t'); foto(f'formato{(k + 1) % 3}')
        tecla('?'); foto('ajuda'); tecla('Escape'); vai('A3'); tecla('ArrowDown', AL); foto('foco'); tecla('z', CT)
        c.js("document.querySelector('#c28').click(); return 1"); w(.4); bom('28'); foto('grande'); vai('B5'); tecla('s'); foto('grande-s'); assert c.js('return P.mao.al.length') > 26; letra("a.s.id == 'G2'"); assert 'B5>G2' in fios(); bom('28 s'); tecla('z', CT)
        c.js("document.querySelector('#zp').click(); document.querySelector('#zp').click(); document.querySelector('#zp').click(); document.querySelector('#zp').click(); return 1"); vai('M3'); w(.1); foto('grande-perto')
    if PARTE == 4:
        c.js("window.CONF = new Function(" + json.dumps(CONFERE) + "); return 1")
        r = c.js(r"""let q = 7; const rnd = n => (q = (q * 1103515245 + 12345) % 2147483648) % n, tk = (key, o = {}) => dispatchEvent(new KeyboardEvent('keydown', {key, bubbles: true, ...o})), log = [], F = () => P.fios().map(f => f.A + '>' + f.B).sort().join(), S = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'], conta = {};
          for (const b of document.querySelectorAll('#cxs')) KeyboardEvent.prototype.__x = 1;
          const tkb = (key, o) => { const e = new KeyboardEvent('keydown', {key, bubbles: true, cancelable: true, ...o}); document.body.dispatchEvent(e); };
          for (const cena of ['#c7', '#c28']){ document.querySelector(cena).click(); for (let n = 0; n < 300; n++){ const ids = Object.keys(P.E.cx), id = ids[rnd(ids.length)]; P.vai(id, rnd(3) - 1); const antes = JSON.stringify(P.E), f = F(), op = ['move', 'move', 'abre', 'grupo', 's', 's', 'e', 'i', 'd', 'novo', 'varias', 'junta', 'apaga'][rnd(13)], seta = S[rnd(4)];
            if (op == 'move') tkb(seta, {altKey: true}); if (op == 'abre') tkb(seta, {altKey: true, shiftKey: true}); if (op == 'grupo'){ tkb('g'); tkb(seta, {altKey: true}); } if (op == 'varias' || op == 'junta'){ tkb(S[rnd(4)], {shiftKey: true}); op == 'junta' ? tkb('g', {ctrlKey: true}) : tkb(seta, {altKey: true}); }
            if ('sei'.includes(op)){ tkb(op); if (P.mao){ if (!P.mao.al.length) tkb('Escape'); else for (const k of P.mao.al[rnd(P.mao.al.length)].cod) tkb(k); } } if (op == 'd') tkb('d'); if (op == 'novo' && ids.length < 32){ tkb('Enter'); tkb(String(1 + rnd(5))); } if (op == 'apaga' && ids.length > 9) tkb('Delete', {shiftKey: true});
            if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); const r = CONF(); if (r.length) return [cena, n, op, seta, id, r, antes]; if (['move', 'abre', 'grupo', 'varias', 'junta'].includes(op) && F() != f) return [cena, n, op, 'mudou ligacao'];
            const d = JSON.stringify(P.E); if (d != antes){ conta[op] = (conta[op] || 0) + 1; tkb('z', {ctrlKey: true}); if (JSON.stringify(P.E) != antes) return [cena, n, op, 'desfazer']; tkb('z', {ctrlKey: true, shiftKey: true}); if (JSON.stringify(P.E) != d) return [cena, n, op, 'refazer']; } } }
          return conta""")
        assert isinstance(r, dict), json.dumps(r)[:1500]; print('ok 600 gestos sorteados, os que mudaram a cena:', r); foto('sorteio')
        c.js("document.querySelector('#c28').click(); return 1"); w(.4); ms = c.js("const t = performance.now(); let q = 0; await new Promise(ok => { const f = () => { if (++q < 60) requestAnimationFrame(f); else ok(); }; requestAnimationFrame(f); }); return (performance.now() - t) / 60"); t = c.js("const t = performance.now(); for (let i = 0; i < 20; i++){ P.E.cx.A2.r = i % 2 ? 0 : 5; P.PL; } return (performance.now() - t) / 20"); print(f'28 caixas: {ms:.1f} ms por quadro, {t:.1f} ms para refazer a placa (sem placa de video)')
    assert c.js('return ERR') == [], c.js('return ERR'); print('parte', PARTE, 'inteira ok')
finally:
    br.terminate(); br.wait()
    for _ in range(30):
        shutil.rmtree(perfil, ignore_errors=True)
        if not os.path.exists(perfil): break
        time.sleep(.1)
