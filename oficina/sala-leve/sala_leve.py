# A sala do RPG: mesma sala, com muito menos triangulo, objetos fora do caminho dos dados e uma bandejinha por cadeira.
import sys; sys.path.insert(0,'/home/claude/mesa/tools')
import numpy as np, pickle, json, subprocess, os
from collections import Counter
import sala as S
D=pickle.load(open('/home/claude/mesa/build/sala.pkl','rb'));PART=D['PART'];MY=.76
ce=lambda p:p['P'].mean(0)
def anda(p,d): p['P']=p['P']+np.array(d,float)
for p in PART:
    c=ce(p);g=p['g']
    if (g=='noz') or (g=='obj' and np.hypot(c[0]-.03,c[2]-.92)<.05 and c[1]<1.): anda(p,[-.03,0,1.10])      # tigela vai pra ponta da mesa
    elif g=='obj' and np.hypot(c[0]-.36,c[2]-.74)<.05 and c[1]<1.1: anda(p,[.03,0,-.25])
    elif g=='obj' and np.hypot(c[0]+.36,c[2]-.72)<.05 and c[1]<1.1: anda(p,[-.05,0,-.38])
    elif g=='livro' and c[0]>.1 and abs(c[2]+1.30)<.1: anda(p,[-.76,0,-.72])                                # livros do mestre pra tras do escudo
n0=len(S.PART);S.PART.clear()
for s in (-1,1):
    for z in S.ZC:
        k=len(S.PART)*1.7
        S.giro([(.001,.0035),(.060,.0035),(.0665,.0042),(.0685,.0085),(.0715,.0125),(.0755,.0135),(.0790,.0115),(.0805,.0065),(.0790,.0012),(.0745,0)],(s*.352,MY+.0003,z),S.CARV,(.150,.075,.036),30,.22,g='bandeja',ruido=.004)
PART+=S.PART
ENF=pickle.load(open('/home/claude/mesa/build/enfeite.pkl','rb'));PART+=ENF
R=np.diag([-1.,1,-1]);LA=[p for p in PART if p['g']=='lamp']
for dz in (-2.92,-.92):
    for p in LA: q={k:(v.copy() if hasattr(v,'copy') else v) for k,v in p.items()};q['P']=p['P']@R+[0,0,dz];q['N']=p['N']@R;PART.append(q)
lp=np.concatenate([p['P'] for p in LA]);print('lampiao',lp.min(0).round(3),lp.max(0).round(3),len(LA),[(len(p['F']),p['P'].min(0).round(2).tolist(),p['P'].max(0).round(2).tolist()) for p in LA])
c0=[-2.70,1.70+.02,-2.62];D['LUZ']['lampioes']=[c0,[2.70,c0[1],-.30],[2.70,c0[1],1.70]]
AL=dict(arma=1.,pano=1.,porta=.62,barril=.9,cadeira=3300/7100,trono=.5,lareira=.34,lenha=.27,viga=.42,vela=.34,escudo=.60,ramo=.55,castical=.52,mesa=.48,obj=.55,pe=.32,livro=.72,lambri=.5,noz=.45,garrafa=.6,jarro=.55,papel=.35,lamp=.7,janela=.7,prat=.7,vaso=.7)
W=[];I=[];J=[];v0=i0=0
for p in PART:
    nv,ni=len(p['P']),p['F'].size;f=AL.get(p['g'],1.);tam=np.linalg.norm(np.ptp(p['P'],0))
    W.append(np.concatenate([p['P'],p['N'],p['U'],np.sqrt(np.clip(p['C'],0,1))],1).astype(np.float32));I.append(p['F'].astype(np.uint32).ravel());J.append(dict(v0=v0,nv=nv,i0=i0,ni=int(ni),alvo=int(ni*f),erro=.06 if p['g'] in('cadeira','trono','escudo') else .09,uv=.35 if p['g'] in('livro','obj','lamp') else .12));v0+=nv;i0+=ni
d='/home/claude/mesa/leve/tmp';os.makedirs(d,exist_ok=True);np.concatenate(W).tofile(d+'/v.bin');np.concatenate(I).tofile(d+'/i.bin');json.dump(J,open(d+'/pecas.json','w'));print(subprocess.run(['node','/home/claude/mesa/leve/reduz.mjs',d],capture_output=True,text=True))
K=json.load(open(d+'/pecas2.json'));X=np.fromfile(d+'/i2.bin',np.uint32).astype(int);c=Counter();v=Counter();NP=[]
for p,k in zip(PART,K):
    F=X[k['i0']:k['i0']+k['ni']].reshape(-1,3)
    if not len(F): continue
    u,inv=np.unique(F,return_inverse=True);q=dict(p);q['F']=inv.reshape(-1,3)
    for a in('P','N','U','L','C','B'): q[a]=p[a][u]
    NP.append(q);c[p['g']]+=len(q['F']);v[p['g']]+=len(u)
D['PART']=NP;pickle.dump(D,open('/home/claude/mesa/build/mesa.pkl','wb'));print(c.most_common());print('v',sum(v.values()),'t',sum(c.values()))
