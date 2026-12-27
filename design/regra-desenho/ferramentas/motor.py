"""O motor numa COPIA do repo (porta 8794, HOME proprio, oculto, sem webcam), com imagens de teste e o <SAIDA>/out.html no lugar do dash5.html.
Fica de pe' ate' SIGTERM/Ctrl+C (ou 40 min) e apaga a copia. SAIDA = /tmp/prisma-desenho. A pasta da copia fica escrita em <SAIDA>/tmpdir.
    .venv/bin/python design/regra-desenho/ferramentas/motor.py &      depois: foto.py; no fim: kill %1"""
import os, sys, subprocess, json, time, urllib.request, signal, shutil
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); H=os.environ.get('SAIDA', '/tmp/prisma-desenho'); os.makedirs(H, exist_ok=True)
sys.path.insert(0,R+'/tests')
import escurece_motor as M, cv2, numpy as np
tmp=M.make_copy(); shutil.copy(H+'/out.html',tmp+'/dash5.html')
rng=np.random.default_rng(3); y,x=np.mgrid[0:360,0:640].astype(np.float32)
def grava(i,b,g,r): cv2.imwrite(f'{tmp}/media/default/p{i}.png',np.clip(np.dstack([b,g,r]),0,255).astype(np.uint8))
d=np.hypot(x-320,y-180)
grava(0,60+140*(np.sin(d/14)>0),40+90*(y/360),200*(x/640)+40)                          # aneis
grava(1,200*(((x//40+y//40)%2)>0),160*(x/640),60+150*(y/360))                          # xadrez
n=cv2.resize(rng.random((9,16)).astype(np.float32),(640,360),interpolation=cv2.INTER_CUBIC)
grava(2,230*n,120*n*n*2,255*(n>.55))                                                   # manchas
grava(3,255*(np.sin((x+y)/22)>.2),200*(y/360),90+0*x)                                  # diagonais
home=tmp+'/home'; os.makedirs(home)
env=dict(os.environ,HOME=home,PRISMA_HIDDEN='1',PRISMA_PORT='8794',PRISMA_NO_BROWSER='1'); env.setdefault('XAUTHORITY',os.path.expanduser('~/.Xauthority'))
p=subprocess.Popen([M.PY,'src/native_synth.py','--screen'],cwd=tmp,env=env,stdout=open(tmp+'/native.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
open(H+'/tmpdir','w').write(tmp)
def fim(*a):
    try: os.killpg(p.pid,signal.SIGTERM); p.wait(10)
    except Exception:
        try: os.killpg(p.pid,signal.SIGKILL)
        except Exception: pass
    shutil.rmtree(tmp,ignore_errors=True); sys.exit(0)
signal.signal(signal.SIGTERM,fim); signal.signal(signal.SIGINT,fim)
signal.alarm(2400); signal.signal(signal.SIGALRM,fim)
while p.poll() is None: time.sleep(.5)   # (p.wait() aqui trava o p.wait do sinal)
fim()
