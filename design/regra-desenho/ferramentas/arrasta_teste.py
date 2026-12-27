"""Os gestos do prototipo arrasta.html com mouse e teclado de verdade (CDP), sem motor:  .venv/bin/python design/regra-desenho/ferramentas/arrasta_teste.py [parte 1 a 4] [pasta das fotos]
Parte 1 = cabos arrastando, 2 = cabos de clique e clique, 3 = grupos, foco, sacudir e a cena grande, 4 = os 14 gestos do roteiro, na ordem, pelas setas de exemplo; sem parte = as quatro ao mesmo tempo (uns 15 s).
Cada gesto confere o RESULTADO nos dados, que Ctrl+Z volta em UM passo, e que mover nao muda ligacao nenhuma."""
import sys, os, json, time, subprocess, urllib.request, tempfile, shutil, base64
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); sys.path.insert(0, R + '/tests'); import dash_gestos as T
if len(sys.argv) < 2 or not sys.argv[1].isdigit():
    ps = [subprocess.Popen([sys.executable, __file__, str(k)] + sys.argv[1:]) for k in (1, 2, 3, 4)]; sys.exit(max([p.wait() for p in ps]))
PARTE = int(sys.argv[1]); fotos = sys.argv[2] if len(sys.argv) > 2 else None; perfil = tempfile.mkdtemp(prefix='arrasta-'); PORTA = 9474 + PARTE
br = subprocess.Popen(['google-chrome', '--headless=new', f'--remote-debugging-port={PORTA}', '--user-data-dir=' + perfil, '--disable-gpu', '--window-size=1366,768', f'file://{R}/design/regra-desenho/arrasta.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
SH, CT = 8, 2
try:
    for _ in range(80):
        try: pg = [p for p in json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORTA}/json/list', timeout=1)) if p['type'] == 'page' and 'arrasta' in p['url']][0]; break
        except Exception: time.sleep(.1)
    c = T.CDP(pg['webSocketDebuggerUrl']); c.send('Runtime.enable'); c.send('Emulation.setDeviceMetricsOverride', width=1366, height=680, deviceScaleFactor=1, mobile=False); time.sleep(.8)
    c.js("window.ERR = []; addEventListener('error', e => ERR.push(e.message)); document.querySelector('#zt').click(); return 1"); time.sleep(.2)
    pt = lambda e: c.js(f"const p = {e}, t = P.tela.getBoundingClientRect(); return [p[0] + t.left, p[1] + t.top]")
    so = lambda i, l, k=0: pt(f"P.so('{i}', '{l}', {k})"); tit = lambda i: pt(f"P.tit('{i}')"); ct = lambda i, k: (lambda p: [p[0] + 90, p[1]])(pt(f"P.pCt('{i}', {k})")); at = lambda i: pt(f"P.pAt('{i}')")
    fios = lambda: sorted(c.js("return P.fios().map(f => f.A + '>' + f.B + (P.E.cx[f.B].t == 'mix' ? f.i : ''))")); est = lambda: c.js("return JSON.stringify(P.E)"); mv = lambda i, k: c.js(f"return P.ctrls(P.E.cx['{i}'])[{k}].o.mv")
    gr = lambda: c.js("return Object.fromEntries(P.E.gr.map(g => [g.t, [...g.ids].sort()]))"); w = lambda s=.06: time.sleep(s)
    def puxa(a, b, mods=0, clique=False):
        c.mods = mods
        if clique: c.click(*a); w(); c.mouse('mouseMoved', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); c.click(*b)
        else: c.drag([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 30), b])
        c.mods = 0; w()
    def foto(n):
        if fotos: w(.15); open(f'{fotos}/{n}.png', 'wb').write(base64.b64decode(c.send('Page.captureScreenshot', format='png')['data']))
    tecla = lambda k, m=0: (c.key(k, m), w())
    F0 = fios(); assert F0 == ['A1>A2', 'A1>M0', 'A1>S3', 'A2>A3', 'A2>M1', 'A3>S2', 'M>S1'], F0; n = 0
    def caso(nome, gesto, espera, nada=False):
        """gesto -> confere -> Ctrl+Z volta tudo num passo"""
        global n; a = est(); gesto(); r = espera(); assert r is True, (nome, r, fios(), gr()); b = est()
        if nada: assert b == a, (nome, 'mudou a cena')
        else:
            assert b != a, (nome, 'nao mudou'); tecla('z', CT); assert est() == a, (nome, 'Ctrl+Z nao voltou em 1 passo'); tecla('z', CT | SH); assert est() == b, (nome, 'refazer'); tecla('z', CT)
        assert fios() == F0 and c.js('return !P.mao'), nome; n += 1; print('ok', nome)
    dif = lambda sai=(), entra=(): (lambda r: True if r == sorted([f for f in F0 if f not in sai] + list(entra)) else r)(fios())
    for clique in {1: (False,), 2: (True,), 3: (), 4: ()}[PARTE]:
        q = ' (clique e clique)' if clique else ''; p = lambda a, b, m=0: (lambda: puxa(a, b, m, clique)); vz = (700, 560)
        caso('saida -> entrada = mais um cabo, no lugar do antigo' + q, p(so('A3', 'out'), so('S1', 'in')), lambda: dif(['M>S1'], ['A3>S1']))
        caso('entrada vazia do mixer -> saida' + q, p(so('M', 'in', 2), so('A3', 'out')), lambda: dif((), ['A3>M2']))
        caso('entrada ligada -> OUTRA saida' + q, p(so('A3', 'in'), so('A1', 'out')), lambda: dif(['A2>A3'], ['A1>A3']))
        caso('ponta da entrada -> outra entrada' + q, p(so('S3', 'in'), so('S1', 'in')), lambda: dif(['A1>S3', 'M>S1'], ['A1>S1']))
        caso('troca a ordem dentro do mixer' + q, p(so('M', 'in', 0), so('M', 'in', 1)), lambda: dif(['A1>M0', 'A2>M1'], ['A2>M0', 'A1>M1']))
        caso('saida ligada -> outra saida = troca a origem' + q, p(so('M', 'out'), so('A3', 'out')), lambda: dif(['M>S1'], ['A3>S1']))
        caso('ponta no vazio = tira' + q, p(so('S2', 'in'), vz), lambda: dif(['A3>S2']))
        caso('saida ligada no vazio = tira o ultimo' + q, p(so('M', 'out'), vz), lambda: dif(['M>S1']))
        caso('Shift na saida, no vazio = nada' + q, p(so('M', 'out'), vz, SH), lambda: dif(), nada=True)
        caso('soltar no corpo da caixa' + q, p(so('A3', 'out'), tit('M')), lambda: dif((), ['A3>M2']))
        caso('entrada na mesma saida = nada' + q, p(so('A3', 'in'), so('A2', 'out')), lambda: dif(), nada=True)
        caso('ativador -> controle (soma)' + q, p(at('LFO1'), ct('A3', 1)), lambda: mv('A3', 1) == ['ENV2', 'LFO1'])
        caso('evento -> envelope' + q, p(at('kick'), at('ENV1')), lambda: c.js("return P.E.at.find(a => a.id == 'ENV1').de == 'kick'"))
        caso('evento -> controle cria envelope' + q, p(at('drop'), ct('A2', 1)), lambda: mv('A2', 1) == ['ENV3'])
        caso('ativador: a etiqueta vai para outro controle' + q, p(pt("P.pCt('A2', 2)"), ct('A2', 3)), lambda: [mv('A2', 2), mv('A2', 3)] == [[], ['ENV1']])
        caso('ativador: a etiqueta no vazio = solta' + q, p(pt("P.pCt('A3', 1)"), vz), lambda: mv('A3', 1) == [])
    if PARTE < 3: print('parte', PARTE, n, 'casos'); sys.exit()
    if PARTE == 4:
        for i, g in enumerate(c.js('return P.TAR.map(t => t[0])')):
            assert c.js("return document.querySelector('#qd .ag').textContent") == str(i + 1), (g, 'a lista nao andou'); v = c.js(f"const v = P.TAR[{i}][2] && P.TAR[{i}][2](), r = P.tela.getBoundingClientRect(); return v && v.slice(0, 2).map(p => [p[0] + r.left, p[1] + r.top])"); foto(f't{i + 1}'); F = fios()
            if g == 'clica': c.click(*v[0]); w(); c.click(*v[1])
            elif g == 'esc': c.click(*so('A1', 'out')); w(); tecla('Escape')
            elif g == 'varias': c.drag(v); w(); x = tit('A2'); c.drag([x, (x[0], x[1] + 40)])
            elif g == 'grupo': tecla('g', CT); c.send('Input.insertText', text='abc'); c.send('Input.dispatchKeyEvent', type='keyDown', key='Enter', code='Enter', windowsVirtualKeyCode=13)
            elif g == 'sacode':
                s0 = c.js("return Object.keys(P.E.cx).filter(i => P.E.cx[i].t == 'fx').at(-1)"); x, y = tit(s0); M = lambda a, b: c.mouse('mouseMoved', a, b, 'left', 0, 1); c.mouse('mouseMoved', x, y); c.mouse('mousePressed', x, y, 'left', 1, 1)
                for k in range(7): M(x, y); M(x + (50 if k % 2 else -50), y)
                M(x, y); w(); c.mouse('mouseReleased', x, y, 'left', 1, 0)
            elif g == 'fio': x = tit(s0); f = pt("P.pra((f => { const q = P.rota(P.pOut(f.A), P.pIn(f.B, f.i)).pts, k = q.length >> 1; return q.length > 9 ? q[k] : [(q[k - 1][0] + q[k][0]) / 2, (q[k - 1][1] + q[k][1]) / 2]; })(P.fios().find(f => f.B == 'S3')))"); c.drag([x, (x[0], x[1] + 30), f])
            elif g == 'volta': tecla('z', CT)
            else: c.drag([v[0], v[1]])
            w(); assert g in c.js('return P.FEZ'), (g, 'nao contou', v, F, fios()); print('ok roteiro', i + 1, g)
            if g in ('varias', 'grupo', 'move', 'entra'): assert fios() == F, (g, 'mudou ligacao')
        foto('t15'); assert c.js('return ERR') == []; sys.exit()
    # Esc no meio devolve; clique tremido do touchpad (6 px) deixa o cabo na mao
    o = so('S2', 'in'); a = est(); c.drag([o, (o[0] + 5, o[1] + 3)]); w(); assert c.js('return !!P.mao'), 'clique tremido'; foto('mao'); tecla('Escape'); assert est() == a and c.js('return !P.mao'); c.drag([o, (600, 560)], cancel=True); w(); assert est() == a, 'Esc no arrasto'; print('ok Esc')
    # alvo: 12 px fora do centro ainda pega, em qualquer zoom
    for zz in (0, 1, 2, 3):
        c.js("document.querySelector('#zm').click(); return 1"); w(); o = so('S2', 'in'); c.click(o[0] - 8, o[1] + 9); w(); assert c.js("return P.mao && P.mao.id") == 'S2', ('alvo', zz, c.js('return P.z')); tecla('Escape')
    c.js("document.querySelector('#zt').click(); return 1"); w(); print('ok alvo de 24 px')
    # Shift+clique junta varios controles
    a = est(); c.mods = SH; c.click(*at('LFO1')); w(); c.click(*ct('A2', 1)); w(); c.click(*ct('A2', 3)); w(); c.mods = 0; assert mv('A2', 1) == ['LFO1'] and mv('A2', 3) == ['LFO1'] and c.js('return !!P.mao'); tecla('Escape'); tecla('z', CT); tecla('z', CT); assert est() == a; print('ok Shift junta controles')
    # grupos
    ret = lambda: c.drag([pt("P.pra([P.E.cx.A2.x - 30, P.E.cx.A2.y - 34])"), pt("P.pra([P.E.cx.A3.x + 60, P.E.cx.A3.y + 270])")])
    ret(); w(); assert sorted(c.js('return P.sel')) == ['A2', 'A3'], c.js('return P.sel'); a = est(); t = tit('A2'); c.drag([t, (t[0] + 10, t[1] + 200)]); w(); b = json.loads(est())['cx']; assert fios() == F0 and b['A2']['y'] - json.loads(a)['cx']['A2']['y'] == b['A3']['y'] - json.loads(a)['cx']['A3']['y'] > 100; tecla('z', CT); assert est() == a; print('ok varias juntas')
    G0 = gr(); a = est(); tecla('g', CT); assert c.js("return document.activeElement.tagName") == 'INPUT'; c.send('Input.insertText', text='meu grupo'); c.key('Enter'); c.send('Input.dispatchKeyEvent', type='keyDown', key='Enter', code='Enter', windowsVirtualKeyCode=13); w(); g = gr(); assert g.get('meu grupo') == ['A2', 'A3'] and 'EFEITOS 1' not in g, g; tecla('z', CT); tecla('z', CT); assert gr() == G0; tecla('Escape'); print('ok Ctrl+G')
    alca = lambda i: pt(f"(r => P.pra([r[0] + 60, r[1] + 11]))(P.rectG(P.E.gr[{i}]))")
    def movegr(): t = alca(1); c.drag([t, (t[0] + 20, t[1] + 150), (t[0] + 5, t[1] + 210)]); foto('grupo')
    caso('mover a moldura', movegr, lambda: (gr() == G0 and fios() == F0) or gr())
    def paradentro(): t = tit('A3'); m = tit('A1'); c.drag([t, (m[0], m[1] + 60)])
    caso('caixa entra noutra moldura', paradentro, lambda: gr() == {'FONTE': ['A1', 'A3'], 'EFEITOS 1': ['A2'], 'MIX 1': ['M'], 'SAÍDA': ['S1', 'S2', 'S3']} or gr())
    caso('caixa sai da moldura', lambda: c.drag([tit('A3'), (560, 520)]), lambda: gr()['EFEITOS 1'] == ['A2'] or gr())
    t = alca(1); a = est(); r = c.js("const u = document.querySelectorAll('.gr u')[1].getBoundingClientRect(); return [u.left + 8, u.top + 8]"); caso('apagar so a moldura', lambda: c.click(*r), lambda: 'EFEITOS 1' not in gr() and fios() == F0)
    # sacudir, e o solto entra num fio no MESMO arrasto ou noutro
    def sacode(fim):
        x, y = tit('A3'); M = lambda a, b: c.mouse('mouseMoved', a, b, 'left', 0, 1); c.mouse('mouseMoved', x, y); c.mouse('mousePressed', x, y, 'left', 1, 1)
        for i in range(7): M(x, y + 2 * i); M(x + (50 if i % 2 else -50), y + 2 * i)
        for a, b in fim: M((x + a) / 2, (y + b) / 2); M(a, b)
        w(); c.mouse('mouseReleased', *fim[-1], 'left', 1, 0); w()
    caso('sacudir = sai da corrente, que se fecha', lambda: sacode([(560, 520)]), lambda: dif(['A2>A3', 'A3>S2'], ['A2>S2']))
    m = pt("P.pra(((a, b) => [(a[0] + b[0]) / 2, a[1]])(P.pOut('A1'), P.pIn('A2', 0)))")
    caso('sacudir e soltar num fio', lambda: (sacode([(560, 520), m]), foto('fio')), lambda: dif(['A2>A3', 'A3>S2', 'A1>A2'], ['A2>S2', 'A1>A3', 'A3>A2']))
    x, y = tit('A3'); caso('caixa LIGADA por cima de fio so anda', lambda: c.drag([(x, y), (m[0], m[1] + 3)]), lambda: dif())
    # foco, apagar, faixa
    c.click(*tit('A3')); w(); assert c.js('return P.foco') == 'A3'; foto('foco'); a = est(); tecla('Delete'); assert dif(['A2>A3', 'A3>S2'], ['A2>S2']) is True, fios(); tecla('z', CT); assert est() == a
    q = c.js("const u = document.querySelector('[data-at=ENV1]').getBoundingClientRect(); return [u.left + 20, u.top + 10]"); c.click(*q); w(); assert c.js('return P.foco') == 'ENV1' and c.js('return !P.mao'); foto('ativador'); tecla('Escape'); print('ok foco e Delete')
    c.js("document.querySelector('#mfx').click(); return 1"); w(); assert c.js("return P.solta(P.sel[0])"); tecla('z', CT); assert fios() == F0
    c.js("document.querySelector('#c28').click(); return 1"); w(.5); assert c.js("return Object.keys(P.E.cx).length") == 28, c.js("return Object.keys(P.E.cx).length"); foto('grande'); F1 = fios(); a = est(); t = alca(2); c.drag([t, (t[0] + 30, t[1] + 60)]); w(); assert fios() == F1 and est() != a; tecla('z', CT); assert est() == a
    ms = c.js("const t = performance.now(); let q = 0; await new Promise(ok => { const f = () => { if (++q < 60) requestAnimationFrame(f); else ok(); }; requestAnimationFrame(f); }); return (performance.now() - t) / 60"); print(f'ok 28 caixas, {ms:.1f} ms por quadro (sem placa de video)')
    assert c.js('return ERR') == [], c.js('return ERR'); print(n, 'casos com desfazer; feitos na lista:', c.js('return P.FEZ'))
finally:
    br.terminate(); br.wait()
    for _ in range(30):   # os filhos do navegador ainda gravam no perfil por um instante
        shutil.rmtree(perfil, ignore_errors=True)
        if not os.path.exists(perfil): break
        time.sleep(.1)
