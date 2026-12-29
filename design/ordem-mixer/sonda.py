"""Mostra a ordem das entradas de um mixer (dados x tela) e o que cada gesto faz com ela. Numa cópia, sem tocar nas cenas dele.
GESTOS_SLOT=7 .venv/bin/python design/ordem-mixer/sonda.py   (da raiz do repo)"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
import dash_gestos as D

def corpo(c):
    """sonda"""
    D._mapa_monta(c)
    c.js("""const f = lastShaderList.find(f => /atomos\\/Matiz/.test(f)), src = lastOverlays.find(o => !o.kind && !isTapKey(o.file)), m = newMix('mix', null, [2000, 2000]); window.__mx = m.id; window.__ids = [];
      for (let i = 0; i < 3; i++){ const n = newNode('@' + ensureRowId(src), [40, 9000 + i * 300], newModule(f)); __ids.push(n.id); entraNoMix(chKey(n), 0, rowById(m.id)); }
      window.__nome = f => 'E' + (1 + __ids.findIndex(x => f.includes(x) || (stackOf(chKey(rowById(x)))[0] || {}).id === f.slice(1)));
      for (const L of rowById(m.id).layers){ const i = +__nome(L.from)[1] - 1; L.opacity = [0.9, 0.5, 0.2][i]; if (i == 1) L.blend = 'soma'; } sendOverlays(true); MAPAV.refaz(true); return 1""")
    time.sleep(.8)
    c.js("undoStack.length = 0; return 1")
    R = c.js("const U = MAPAV.dados().T.un; return Object.keys(U).find(r => U[r].row.id === __mx)")
    def ve(t):
        a, b, casa = c.js(f"const M = rowById(__mx); return [M.layers.map(L => `${{__nome(L.from)}} slot ${{L.slot}} ${{Math.round((L.opacity ?? 1) * 100)}}% ${{L.blend || 'normal'}}`), MAPAV.dados().T.un[{json.dumps(R)}].L.map(x => __nome(x.L.from)), MAPAV.estado().casas[{json.dumps(R)}]]")
        print(f'{t:34} lista (tras -> frente): {" | ".join(a)}\n{"":34} tela (cima -> baixo): {" ".join(b)}   casa {casa}')
    meio = lambda q, i=0, dx=None: c.js(f"const b = MAPAV.sh.querySelectorAll({json.dumps(q)})[{i}].getBoundingClientRect(); return [b.left + {dx or 'b.width / 2'}, b.top + b.height / 2]")
    def arrasta(a, b):
        ev = lambda t, p, **k: c.send('Input.dispatchMouseEvent', type=t, x=p[0], y=p[1], **k)
        ev('mouseMoved', a); ev('mousePressed', a, button='left', clickCount=1)
        for k in range(1, 9): ev('mouseMoved', [a[j] + (b[j] - a[j]) * k / 8 for j in (0, 1)], button='left', buttons=1); time.sleep(.02)
        ev('mouseReleased', b, button='left', clickCount=1); time.sleep(.5)
    foca = lambda: (c.js(f"MAPAV.focaEm({json.dumps(R)}, 0); return 1"), time.sleep(.4))
    volta = lambda: (c.js("if (undoStack.length) undo(); return 1"), time.sleep(.5), foca())
    foca(); ve('antes')
    pino = lambda i: meio(f'.pn[data-in="{R}|{i}"]')
    arrasta(pino(0), pino(2)); ve('pino de cima -> pino de baixo'); volta()
    nome = lambda i: meio(f'.bx[data-id="{R}"] .en1', i, 30)
    arrasta(nome(0), nome(2)); ve('nome de cima -> nome de baixo'); volta()
    D.tecm(c, 'ArrowDown', mods=1); time.sleep(.4); ve('Alt+baixo na 1a entrada'); volta()
    D.tecm(c, 'ArrowDown', mods=2); time.sleep(.4); ve('Ctrl+baixo na 1a entrada')

if __name__ == '__main__':
    c, br, tmp, tp = D.boot()
    try:
        D.v6(corpo)(c)
    finally:
        print('erros', D.errors(c)); D.kill_browser(br)
