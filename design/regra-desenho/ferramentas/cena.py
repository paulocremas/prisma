"""A CENA DAS DUAS FOTOS no motor de verdade (motor.py de pe' antes) -> <pasta>/cena.json + uma imagem 2x por caixa, pro cabos.html.
    .venv/bin/python design/regra-desenho/ferramentas/cena.py <pasta de saida> [vao entre colunas em px, padrao 48]
24 = o painel de hoje, sem mexer. Outro valor = o vao que os slots pedem (K.WG), com o mesmo roteador desviando deles."""
import sys, os, json, time, base64, subprocess, tempfile, shutil, urllib.request, signal
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,R+'/tests')
import dash_gestos as T
OUT=sys.argv[1]; WG=int(sys.argv[2]) if len(sys.argv)>2 else 48; os.makedirs(OUT,exist_ok=True)
H=os.environ.get('SAIDA','/tmp/prisma-desenho'); U='http://127.0.0.1:8794'
h=open(H+'/out.html').read()
SL=14   # o slot fica por fora da caixa e ocupa 14 px do vao de cada lado: o fio do roteador de hoje nao pode descer por cima dele (so' na copia)
if WG>24:
    for de,pra in [('WG: 24,',f'WG: {WG},'),('PASSA: 12}',f'PASSA: {12+SL+6}}}'),('(entC[c] && plugC[c] ? 12 : 0)',f'(entC[c] && plugC[c] ? {12+SL+6} : 0)'),
        ('L.gut[c] + 6, s.x + 8)',f'L.gut[c] + {6+SL}, s.x + {6+SL})'),('L.X[c] - 6, t.x - 14)',f'L.X[c] - {6+SL}, t.x - {6+SL})'),('L.gut[c] + 3; x -= 3',f'L.gut[c] + {3+SL}; x -= 3')]:
        assert h.count(de)==1,de; h=h.replace(de,pra)
    de='add({x: b.x - p.w, y: b.y + p.y + 1, w: p.w, h: p.h - 2}, id)'; assert h.count(de)==1; h=h.replace(de,'add({x: b.x - p.w - 6, y: b.y + p.y + 1, w: p.w, h: p.h - 2}, id)')   # 6 de folga antes do plugue
open(open(H+'/tmpdir').read()+'/dash5.html','w').write(h)
def post(p,o): urllib.request.urlopen(urllib.request.Request(U+p,data=json.dumps(o).encode(),method='POST'),timeout=8).read()
at=lambda nm,i,**fx:{'shaders':[{'file':f'presets/atomos/{nm}.frag','opacity':1.0,'in':'chain','id':i,'fx':fx}],'fx':{}}   # valores que deixam as previas DIFERENTES entre si
out=lambda n,de:{'kind':'out','id':f'o{n}','n':n,'layers':[{'from':'@'+de,'opacity':1.0}]}
prof=tempfile.mkdtemp(prefix='desenho-'); P=9471
exe=next(shutil.which(b) for b in T.BROWSERS if shutil.which(b))
br=subprocess.Popen([exe,'--headless=new',f'--remote-debugging-port={P}',f'--user-data-dir={prof}','--window-size=1366,900','--no-first-run','--no-default-browser-check','--disable-gpu','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
try:
    for _ in range(100):
        try: pg=next(p for p in json.load(urllib.request.urlopen(f'http://127.0.0.1:{P}/json/list',timeout=1)) if p['type']=='page'); break
        except Exception: time.sleep(.1)
    c=T.CDP(pg['webSocketDebuggerUrl']); c.send('Runtime.enable'); c.send('Page.enable')
    c.send('Emulation.setDeviceMetricsOverride',width=1366,height=900,deviceScaleFactor=1,mobile=False)
    post('/bindings',{'bindings':{'@s0':at('Contornar','xa',limiar=.05,borda=.6,fundo=1.0),'@a':at('Matiz','xb',giro=.7)},'save':True})
    post('/overlays',{'overlays':[out(1,'m1'),out(2,'b'),out(3,'s0'),{'file':'default/p0.png','opacity':1.0,'id':'s0'},{'file':'@s0','opacity':1.0,'id':'a'},{'file':'@a','opacity':1.0,'id':'b'},
        {'kind':'mix','id':'m1','layers':[{'from':'@s0','opacity':1.0},{'from':'@a','opacity':.6}]}],'save':True}); time.sleep(1)
    def abre():
        c.send('Page.navigate',url=U+'/v6')
        for _ in range(80):
            time.sleep(.15)
            try:
                if c.js("return !!(MAPAV.on && lastShaderList.length && Object.keys(MAPAV.dados().G.nos).length == 7)"): return
            except RuntimeError: pass
        raise SystemExit('o mapa nao abriu com as 7 caixas')
    abre(); time.sleep(1)
    c.js("""const at=n=>chKey(lastOverlays.filter(o=>o.file&&stackOf(chKey(o)).some(s=>s.file.includes('/'+n+'.')))[0]);
      applyPreset(at('Contornar'),0,'espessura','drop'); editMod(at('Contornar'),0,m=>{ m.espessura=Object.assign({},m.espessura,{lo:.9}); }); applyPreset(at('Matiz'),0,knobsOf(stackOf(at('Matiz'))[0].file)[0],'pulsa'); return 1"""); time.sleep(1.2)
    abre(); c.js(f"MAPAV.sh.querySelector('style').textContent+='svg.w,.jk,[data-jk],.cenas,.pl{{visibility:hidden!important}}'; return 1")
    time.sleep(4)
    d=c.js("""const {G,L}=MAPAV.dados(), S=MAPAV.sh, m=S.querySelector('.mapa').getBoundingClientRect(), o={W:L.W,H:L.H,wg:MAPA.LY.K.WG,m:[m.x,m.y],zonas:L.zonas,nos:L.nos,cx:{},fios:L.fios.map(f=>({A:f.A,B:f.B,en:f.en,pts:f.pts}))};
      for(const [id,b] of Object.entries(L.caixas)) o.cx[id]={x:b.x,y:b.y,w:b.w,h:b.h,col:b.col,nv:G.nos[id].nv,th:b.geo.th,ens:(b.geo.ens||[]).map(e=>e.l1),plugs:(b.geo.plugs||[]).map(p=>({...p,k:undefined,t:MAPA.LY.tagTxt(MAPAV.dados().G.nos[id].cs[p.i])})),nm:G.nos[id].nm};
      return o""")
    for i in d['cx']:
        r=c.js("const e=MAPAV.sh.querySelector('.bx[data-id=\"%s\"]'),b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]"%i)
        d['cx'][i]['px']=r
        open(f'{OUT}/cx-{i}.png','wb').write(base64.b64decode(c.send('Page.captureScreenshot',format='png',clip=dict(x=r[0],y=r[1],width=r[2],height=r[3],scale=2))['data']))
    for i in d['cx']:   # cada caixa EM FOCO, e a A1 sem foco (com o foco noutra)
        c.js(f"MAPAV.focaEm('{i}'); return 1"); time.sleep(.5); r=d['cx'][i]['px']
        fot=lambda n,r: open(f'{OUT}/{n}.png','wb').write(base64.b64decode(c.send('Page.captureScreenshot',format='png',clip=dict(x=r[0],y=r[1],width=r[2],height=r[3],scale=2))['data']))
        fot('cf-'+i,r)
        if i=='A2': fot('cx-A1',d['cx']['A1']['px'])
    c.js("MAPAV.focaEm('A1'); return 1"); c.send('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False); time.sleep(.6)
    d['vista']=c.js("const r=MAPAV.sh.querySelector('.rola');return [r.clientWidth,r.clientHeight]")
    c.js("MAPAV.act('qm'); return 1"); time.sleep(.8)
    d['q']=c.js("const S=MAPAV.sh;return {blocos:[...S.querySelectorAll('.nq')].map(e=>({t:e.querySelector('.tg').textContent,c:e.className,w:e.offsetWidth,txt:e.innerText})),painel:(e=>e&&[e.className,e.offsetHeight])(S.querySelector('.painel'))}")
    open(f'{OUT}/tela.png','wb').write(base64.b64decode(c.send('Page.captureScreenshot',format='png')['data']))
    json.dump(d,open(f'{OUT}/cena.json','w'),ensure_ascii=False); print(json.dumps(d,ensure_ascii=False)[:3500])
finally:
    os.killpg(br.pid,signal.SIGKILL); br.wait(); shutil.rmtree(prof,ignore_errors=True)
