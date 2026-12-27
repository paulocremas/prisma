"""FOTOS e medidas do prototipo no motor de verdade (motor.py de pe' antes): <SAIDA>/fotos/*.png e <SAIDA>/med-*.json.
    .venv/bin/python design/regra-desenho/ferramentas/foto.py [peq] [gav] [zoom] [grd]     (sem nome = tudo, ate 2 min)
peq = 9 caixas com movimento, grd = 28 caixas, zoom = pecas em 2x, gav = gavetas."""
import sys, os, json, time, base64, subprocess, tempfile, shutil, urllib.request
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); H=os.environ.get('SAIDA', '/tmp/prisma-desenho'); os.makedirs(H, exist_ok=True); sys.path.insert(0,R+'/tests')
import dash_gestos as T
U='http://127.0.0.1:8794'; OUT=H+'/fotos'; os.makedirs(OUT,exist_ok=True); so=sys.argv[1:]
tmpd=open(H+'/tmpdir').read(); shutil.copy(H+'/out.html',tmpd+'/dash5.html')
def post(p,o): urllib.request.urlopen(urllib.request.Request(U+p,data=json.dumps(o).encode(),method='POST'),timeout=8).read()
def cena(faixas, gerais):
    ov,bd,fins=[],{},[]
    for f,(img,fx) in enumerate(faixas):
        ant=f's{f}'; ov.append({'file':f'default/p{img}.png','opacity':1.0,'id':ant})
        for j,nm in enumerate(fx):
            off=nm.startswith('-'); nm=nm.lstrip('-'); rid=f'a{f}{j}'; ov.append({'file':'@'+ant,'opacity':1.0,'id':rid})
            bd['@'+ant]={'shaders':[{'file':f'presets/atomos/{nm}.frag','opacity':1.0,'in':'chain','id':'x'+rid,'fx':{},**({'off':1} if off else {})}],'fx':{}}; ant=rid
        fins.append(ant)
    ops=[.6,.5,1,1,1,1]
    ov.append({'kind':'mix','id':'m1','layers':[{'from':'@'+x,'opacity':ops[i] if i<len(fins)-1 else 1.0} for i,x in enumerate(fins)]}); ant='m1'
    for j,nm in enumerate(gerais):
        rid=f'g{j}'; ov.append({'file':'@'+ant,'opacity':1.0,'id':rid}); bd['@'+ant]={'shaders':[{'file':f'presets/atomos/{nm}.frag','opacity':1.0,'in':'chain','id':'x'+rid,'fx':{}}],'fx':{}}; ant=rid
    ov.insert(0,{'kind':'out','id':'o1','n':1,'layers':[{'from':'@'+ant,'opacity':.8}]})
    post('/bindings',{'bindings':bd,'save':True}); post('/overlays',{'overlays':ov,'save':True})
PEQ=([(0,['Contornar','Matiz']),(1,['Polar','Onda'])],['Vinheta'])
GRD=([(0,['Contornar','Matiz','Onda','Paleta']),(1,['Polar','Onda','-Neon','Matiz']),(2,['Lente','Paleta','Espelhar','Saturar']),(3,['Onda','Matiz','Polar','-Contornar']),(0,['Espelhar','Neon','Lente','Paleta'])],['Vinheta','Saturar'])
prof=tempfile.mkdtemp(prefix='desenho-'); P=9471
exe=next(shutil.which(b) for b in T.BROWSERS if shutil.which(b))
br=subprocess.Popen([exe,'--headless=new',f'--remote-debugging-port={P}',f'--user-data-dir={prof}','--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-gpu','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
for _ in range(100):
    try: pg=next(p for p in json.load(urllib.request.urlopen(f'http://127.0.0.1:{P}/json/list',timeout=1)) if p['type']=='page'); break
    except Exception: time.sleep(.1)
c=T.CDP(pg['webSocketDebuggerUrl']); c.send('Runtime.enable'); c.send('Page.enable')
c.send('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
def abre(d):
    c.send('Page.navigate',url=U+'/v6'+('?d='+d if d else ''))
    for _ in range(80):
        time.sleep(.15)
        try:
            if c.js("return !!(MAPAV.on && lastShaderList.length && Object.keys(MAPAV.dados().G.nos).length > 3)"): break
        except RuntimeError: pass
    time.sleep(1.6)
def foto(n):
    open(f'{OUT}/{n}.png','wb').write(base64.b64decode(c.send('Page.captureScreenshot',format='png')['data'])); print('foto',n)
MED=r"""const S=MAPAV.sh, r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*10)/10)}, bx=[...S.querySelectorAll('.bx')], mp=S.querySelector('.mapa'), ro=S.querySelector('.rola');
 const px={}; for(const e of S.querySelectorAll('*')){ if(e.closest('svg,style'))continue; const t=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()); if(t){const k=getComputedStyle(e).fontSize; px[k]=(px[k]||0)+1;} }
 let b0=S.querySelector('.bx .bar'), hit=0; if(b0){const q=b0.getBoundingClientRect(); for(let y=q.top-16;y<q.bottom+16;y++){const e=S.elementFromPoint(q.left+q.width/2,y); if(e&&e.closest('.bar')===b0)hit++;}}
 const cort=[...S.querySelectorAll('.bx .n,.bx h3 span')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX!='visible').map(e=>e.textContent);
 return {mapa:[mp.offsetWidth,mp.offsetHeight], vista:[ro.clientWidth,ro.clientHeight], caixas:Object.fromEntries(bx.map(e=>[e.dataset.id,r(e)])), px, barra:b0?r(b0):0, pega:hit, linha:b0?r(b0.closest('.r')):0, avisos:MAPAV.dados().L.avisos, cort}"""
M={}
def med(n): M[n]=c.js(MED)
try:
    q=lambda w: not so or w in so
    if q('peq') or q('gav'):
        cena(*PEQ); time.sleep(1); abre('')
        c.js("""const at=(n)=>{const o=lastOverlays.filter(o=>o.file&&stackOf(chKey(o)).some(s=>s.file.includes('/'+n+'.')));return chKey(o[0])};
          applyPreset(at('Contornar'),0,knobsOf(stackOf(at('Contornar'))[0].file)[0],'pulsa'); applyPreset(at('Matiz'),0,knobsOf(stackOf(at('Matiz'))[0].file)[0],'respira');
          applyPreset(at('Onda'),0,knobsOf(stackOf(at('Onda'))[0].file)[0],'drop'); lastGrade.master=.9; sendGrade(true); return 1"""); time.sleep(1.2)
    if q('peq'):
        for d in ('','a','b','ab'):
            abre(d); foto('peq-'+(d or 'hoje')); med('peq-'+(d or 'hoje'))
        for d in ('','a'):
            abre(d); c.js("MAPAV.focaEm('A2',1); MAPAV.act('lente'); return 1"); time.sleep(.6); foto('lente-'+(d or 'hoje'))
    if q('gav'):
        for d in ('','c'):
            abre(d); c.js("openDrawer('eq','saida'); return 1"); time.sleep(1); foto('eq-'+(d or 'hoje')); c.js("openDrawer('eq'); return 1"); time.sleep(.4)
            c.js("abreCenas(true); return 1"); time.sleep(.7); foto('cenas-'+(d or 'hoje'))
    if q('zoom'):
        cena(*PEQ); time.sleep(1); abre('')
        c.js("""const at=(n)=>{const o=lastOverlays.filter(o=>o.file&&stackOf(chKey(o)).some(s=>s.file.includes('/'+n+'.')));return chKey(o[0])};
          applyPreset(at('Contornar'),0,knobsOf(stackOf(at('Contornar'))[0].file)[0],'pulsa'); applyPreset(at('Matiz'),0,knobsOf(stackOf(at('Matiz'))[0].file)[0],'respira');
          lastGrade.master=.9; sendGrade(true); return 1"""); time.sleep(1)
        for d in ('','a'):
            abre(d)
            for cx in ('A2','M','O1'):
                R_=c.js("const S=MAPAV.sh, e=[...S.querySelectorAll('.bx')].find(e=>'%s'=='O1'?e.classList.contains('sai'):e.dataset.id=='%s'), g=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*10)/10)}; const L=e.querySelectorAll('.r'); return {cx:g(e), th:g(e.querySelector('.th')), tit:g(e.querySelector('h3')), r:[...L].map(g), bar:[...L].map(x=>g(x.querySelector('.bar,.seg'))), fonte:getComputedStyle(L[0].querySelector('.n')).fontSize}"%(cx,cx))
                x,y,w,h=R_['cx']; clip={'x':x-46,'y':y-2,'width':w+52,'height':h+4,'scale':2}; R_['clip']=[clip['x'],clip['y'],clip['width'],clip['height']]
                open(f"{OUT}/z-{cx}-{d or 'hoje'}.png",'wb').write(base64.b64decode(c.send('Page.captureScreenshot',format='png',clip=clip)['data'])); M[f"z-{cx}-{d or 'hoje'}"]=R_
    if q('grd'):
        cena(*GRD); time.sleep(1.5)
        for d in ('','a','b'):
            abre(d); time.sleep(1); foto('grd-'+(d or 'hoje')); med('grd-'+(d or 'hoje'))
            if d=='b': print(c.js("return MAPAV.sh.querySelector('.vista5').innerText")); c.js("openDrawer('sos'); return 1"); time.sleep(.5); print(c.js("return document.querySelector('#sos').innerText.slice(0,500)"))
finally:
    json.dump(M,open(H+f"/med-{'-'.join(so) or 'tudo'}.json",'w'),ensure_ascii=False,indent=0)
    import signal; os.killpg(br.pid,signal.SIGKILL); br.wait(); shutil.rmtree(prof,ignore_errors=True)
for k,v in M.items():
  if k[0]!='z': print(k,{x:v[x] for x in('mapa','vista','px','barra','pega','linha','avisos','cort')})
