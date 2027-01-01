# Luz da sala calculada de verdade (raio por raio, com rebatida). 16 canais: cada chama e a janela separadas, pra tremer no jogo.
import sys
from caminhos import MESA,REPO
import numpy as np, math, pickle, json, time, os, multiprocessing as mp
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
t0=time.time();Q=float(sys.argv[1]) if len(sys.argv)>1 else 1.
D=pickle.load(open(MESA+'/build/sala.pkl','rb'));PART,PLANO,LUZ=D['PART'],D['PLANO'],D['LUZ']
M=np.array([[0,0,.01,-.86],[0,.01,0,0],[-.01,0,0,-.76]])
# ---------- malhas
V=np.concatenate([p['P'] for p in PART]);N=np.concatenate([p['N'] for p in PART]);C=np.concatenate([p['C'] for p in PART]);o=0;F=[]
for p in PART: F.append(p['F']+o);o+=len(p['P'])
F=np.concatenate(F);NV=len(V);NF=len(F);rho=np.clip(C@np.array([.55,.38,.07]),.01,.85)
# ---------- atlas dos planos
AT=1024;CX={'tampo':(0,0,1024,288),'piso':(0,292,300,400),'teto':(304,292,300,400),'dir':(608,292,400,150),'esq':(608,446,400,150),'fundo':(608,600,300,150),'porta':(0,696,300,150)}
Smn,Smx,SZ0,SZ1=-3.,3.,-4.3,3.7
def rect(pl):
    """canto e tamanho em pixels do plano dentro do atlas, e mapeamento"""
    x,y,w,h=CX[pl['nome']];o=np.array(pl['o'],float);u=np.array(pl['u'],float);v=np.array(pl['v'],float)
    if pl['nome']=='tampo': return x,y+h*pl['uv0'][1],w,h*(pl['uv1'][1]-pl['uv0'][1])
    if pl['nome']=='esq': return x+w*(o[2]-SZ0)/8.,y+h*o[1]/3.,w*np.linalg.norm(u)/8.,h*np.linalg.norm(v)/3.
    return x,y,w,h
PV=[];PF=[];TX=[];TP=[];TN=[];off=NV
for i,pl in enumerate(PLANO):
    o,u,v,n=[np.array(pl[k],float) for k in('o','u','v','n')];PV.append(np.stack([o,o+u,o+u+v,o+v]));PF.append(np.array([[0,1,2],[0,2,3]])+off);off+=4
    x,y,w,h=rect(pl);pl['lm']=[x/AT,y/AT,w/AT,h/AT];xs=np.arange(math.floor(x-1),math.ceil(x+w+1));ys=np.arange(math.floor(y-1),math.ceil(y+h+1));X,Y=np.meshgrid(xs,ys);s=(X+.5-x)/w;t=(Y+.5-y)/h;ok=(X>=0)&(X<AT)&(Y>=0)&(Y<AT)&(s>-1.6/w)&(s<1+1.6/w)&(t>-1.6/h)&(t<1+1.6/h)
    X,Y,s,t=X[ok],Y[ok],s[ok],t[ok];s=np.clip(s,.0008,.9992);t=np.clip(t,.002,.998);TX.append(np.stack([X,Y],1));TP.append(o+u*s[:,None]+v*t[:,None]);TN.append(np.tile(n,(len(X),1)))
PV=np.concatenate(PV);PF=np.concatenate(PF);TX=np.concatenate(TX);TP=np.concatenate(TP);TN=np.concatenate(TN);NT=len(TP);PR=[float(np.dot(p.get('cor',(.36,.22,.11)),[.55,.38,.07])) for p in PLANO]
# ---------- lobo sentado (sombra dele na mesa, na cadeira e na parede)
m=json.load(open(MESA+'/out/lobo.json'))['solido'];q=np.fromfile(MESA+'/out/s_pos.bin',np.uint16).reshape(-1,4)[:,:3]/65535.;q=np.array(m['min'])+q*(np.array(m['max'])-np.array(m['min']));qn=np.fromfile(MESA+'/out/s_nor.bin',np.int8).reshape(-1,4);pel=qn[:,3]==10;q=q+np.where(pel,1.15,0)[:,None]*(qn[:,:3]/127.)*(q[:,1:2]>100);q=q*np.array([1,1,1.]);W=q@M[:,:3].T+M[:,3];WF=np.fromfile(MESA+'/out/s_idx.bin',np.uint32).reshape(-1,3).astype(np.int64)
# so as partes que fazem sombra
AV=np.concatenate([V,PV,W]).astype(np.float32);AF=np.concatenate([F,PF,WF+NV+len(PV)]).astype(np.int32);NP=len(PF)
# ---------- luzes
fo=np.array(LUZ['fogo']['c']);fs_=np.array(LUZ['fogo']['s']);ja=np.array(LUZ['janela']['c']);js=np.array(LUZ['janela']['s']);ve=[np.array(v) for v in LUZ['velas']]
iL,iP=1,7
CAN=[('fogo',fo+[-.13,.05,.02],fs_*.8,int(10*Q)),('fogo',fo+[.13,-.04,-.01],fs_*.8,int(10*Q)),('jan',ja,js,int(14*Q)),('vela',ve[iL]+[-.008,.002,.011],np.array([.006,.011,.006]),int(6*Q)),('vela',ve[iL]+[.009,-.003,-.012],np.array([.006,.011,.006]),int(6*Q)),('vela',ve[iP]+[-.008,.002,.011],np.array([.006,.011,.006]),int(6*Q)),('vela',ve[iP]+[.009,-.003,-.012],np.array([.006,.011,.006]),int(6*Q))]
OUT=[i for i in range(11) if i not in(iL,iP)];CAN+=[('vela',ve[i],np.array([.008,.012,.008]),max(3,int(4*Q))) for i in OUT]
CAN=CAN[:16];NC=16
def cena():
    s=rtcs.EmbreeScene();TriangleMesh(s,AV,AF);return s
_s=None
def _ini():
    global _s;_s=cena()
def _dir(a):
    P,Nn,sd=a;r=np.random.default_rng(sd);n=len(P);E=np.zeros((n,NC),np.float32);O=P+Nn*.0022
    for c,(tp,ce,sz,ns) in enumerate(CAN):
        d0=ce-P;r2=(d0**2).sum(1);lim=.0035 if tp=='fogo' else .0035 if tp=='jan' else .012
        cand=np.where(((d0*Nn).sum(1)>-np.linalg.norm(sz)*1.2)&(1/np.maximum(r2,1e-3)>lim))[0]
        if not len(cand): continue
        for k in range(ns):
            L=ce+sz*r.uniform(-1,1,(len(cand),3));d=L-O[cand];q=(d**2).sum(1);l=np.sqrt(q);d=d/l[:,None];co=(d*Nn[cand]).sum(1);g=np.clip(co,0,1)/np.maximum(q,.0009)
            if tp=='jan': g=g*np.clip(-d[:,0],0,1)*1.6
            i=np.where(g>1e-5)[0]
            if not len(i): continue
            h=_s.run(O[cand[i]].astype(np.float32),d[i].astype(np.float32),(l[i]-.004 if tp!='jan' else l[i]-.06).astype(np.float32).clip(.001),query='OCCLUDED');E[cand[i],c]+=np.where(h<0,g[i],0)/ns
    return E
def _ind(a):
    P,Nn,sd,nr=a;r=np.random.default_rng(sd);n=len(P);E=np.zeros((n,NC),np.float32);O=(P+Nn*.003).astype(np.float32);s=np.where(Nn[:,2:3]>=0,1.,-1.);aa=-1/(s+Nn[:,2:3]);b=Nn[:,0:1]*Nn[:,1:2]*aa;X=np.concatenate([1+s*Nn[:,0:1]**2*aa,s*b,-s*Nn[:,0:1]],1);Y=np.concatenate([b,s+Nn[:,1:2]**2*aa,-Nn[:,1:2]],1);ph=r.random(n)
    for k in range(nr):
        u=(k+r.random(n))/nr;t=2*np.pi*((k*.618034+ph)%1);q=np.sqrt(u);d=X*(q*np.cos(t))[:,None]+Y*(q*np.sin(t))[:,None]+Nn*np.sqrt(1-u)[:,None];h=_s.run(O,d.astype(np.float32),output=1);pi=h['primID'];m=(pi>=0)&(pi<NF);i=np.where(m)[0]
        if len(i): f=F[pi[i]];uu=h['u'][i][:,None];vv=h['v'][i][:,None];E[i]+=RAD[f[:,0]]*(1-uu-vv)+RAD[f[:,1]]*uu+RAD[f[:,2]]*vv
        m=(pi>=NF)&(pi<NF+NP);i=np.where(m)[0]
        if len(i): H=P[i]+d[i]*h['tfar'][i][:,None];E[i]+=rad_pl((pi[i]-NF)//2,H)
        i=np.where(pi>=NF+NP)[0]
        if len(i): E[i]+=.02*0
    return E/nr
PLo=np.array([p['o'] for p in PLANO],float);PLu=np.array([p['u'] for p in PLANO],float);PLv=np.array([p['v'] for p in PLANO],float);PLr=np.array([rect(p) for p in PLANO]);PLi=np.array(PR)
def rad_pl(k,H):
    d=H-PLo[k];s=(d*PLu[k]).sum(1)/(PLu[k]**2).sum(1);t=(d*PLv[k]).sum(1)/(PLv[k]**2).sum(1);x=np.clip(PLr[k,0]+PLr[k,2]*np.clip(s,0,1),0,AT-1).astype(int);y=np.clip(PLr[k,1]+PLr[k,3]*np.clip(t,0,1),0,AT-1).astype(int);return ATL[y,x]*PLi[k][:,None]
def roda(f,P,Nn,*ex,B=20000):
    J=[(P[i:i+B],Nn[i:i+B],i+7)+ex for i in range(0,len(P),B)]
    with mp.get_context('fork').Pool(2,_ini) as p: return np.concatenate(p.map(f,J,chunksize=1))
print('pontos',NV,NT,'triangulos',len(AF),flush=True)
Ev=roda(_dir,V,N);print('direta malha',f'{time.time()-t0:.0f}s',flush=True);Et=roda(_dir,TP,TN);print('direta planos',f'{time.time()-t0:.0f}s',flush=True)
Dv,Dt=Ev.copy(),Et.copy()
# indireta: malha inteira e um de cada 3x3 pixels dos planos
sub=((TX[:,0]%3==0)&(TX[:,1]%3==0));sub_i=np.where(sub)[0]
def atlas(E):
    A=np.zeros((AT,AT,NC),np.float32);A[TX[:,1],TX[:,0]]=E;return A
from scipy.spatial import cKDTree
lado=np.zeros(NT,int);k=0
TNk=np.round(TN).astype(int);chave=(TNk[:,0]+1)*9+(TNk[:,1]+1)*3+TNk[:,2]+1
for b in range(2):
    CL=.0 ;lim=np.array([40.]*3+[60.]*13,np.float32);RAD=np.minimum(Ev,lim)*rho[:,None];ATL=atlas(np.minimum(Et,lim));nr=int((28 if b==0 else 44)*Q)
    Iv=roda(_ind,V,N,nr,B=12000);Is=roda(_ind,TP[sub_i],TN[sub_i],int(nr*1.5),B=12000)
    It=np.zeros_like(Et)
    for c in np.unique(chave):
        a=np.where(chave==c)[0];s=sub_i[chave[sub_i]==c];d,ix=cKDTree(TP[s]).query(TP[a],k=8);w=np.exp(-(d/np.maximum(d[:,7:8],1e-6))**2*2.5);w/=w.sum(1,keepdims=True);It[a]=(Is[ix]*w[...,None]).sum(1)
    Ev=Dv+Iv;Et=Dt+It;print('rebatida',b+1,f'{time.time()-t0:.0f}s',flush=True)
# suaviza de leve o ruido da malha (vizinhos com mesma normal)
e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);w=np.clip((N[e[:,0]]*N[e[:,1]]).sum(1),0,1)**4*.6;S=Ev.copy();sw=np.ones(NV,np.float32)
for a,b in((0,1),(1,0)): np.add.at(S,e[:,a],Ev[e[:,b]]*w[:,None].astype(np.float32));np.add.at(sw,e[:,a],w)
Ev=S/sw[:,None]
np.savez(MESA+'/build/luz.npz',Ev=Ev.astype(np.float32),Et=Et.astype(np.float32),TX=TX.astype(np.int32));json.dump(dict(can=[dict(t=c[0],p=np.array(c[1]).tolist()) for c in CAN],lm=[p['lm'] for p in PLANO],iL=iL,iP=iP,outras=OUT[:9]),open(MESA+'/build/luz.json','w'))
# ---------- o que o lobo enxerga: panorama pro reflexo e luz ambiente (por canal)
_ini();RAD=np.minimum(Ev,80);ATL=atlas(np.minimum(Et,80));H_,W_=128,256;y,x=np.mgrid[0:H_,0:W_];
def pano(ce,na=10):
    L=np.zeros((H_*W_,NC,3),np.float32);r=np.random.default_rng(1);bri=np.zeros(H_*W_,np.float32)
    for _ in range(na):
        th=(y.ravel()+r.random(H_*W_))/H_*np.pi;ph=((x.ravel()+r.random(H_*W_))/W_-.5)*2*np.pi;d=np.stack([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)],1).astype(np.float32);O=np.tile(np.array(ce,np.float32),(len(d),1));h=_s.run(O,d,output=1);pi=h['primID'];i=np.where((pi>=0)&(pi<NF))[0];f=F[pi[i]];uu=h['u'][i][:,None];vv=h['v'][i][:,None];E=RAD[f[:,0]]*(1-uu-vv)+RAD[f[:,1]]*uu+RAD[f[:,2]]*vv;L[i]+=E[:,:,None]*C[f[:,0]][:,None,:]
        i=np.where((pi>=NF)&(pi<NF+NP))[0];k=(pi[i]-NF)//2;P=O[i]+d[i]*h['tfar'][i][:,None];cc=np.array([p.get('cor',(.40,.25,.12)) for p in PLANO])[k];L[i]+=(rad_pl(k,P)/PLi[k][:,None])[:,:,None]*cc[:,None,:]
    return (L/na/math.pi).reshape(H_,W_,NC,3)
ce=np.array([-.60,1.27,-.80]);np.save(MESA+'/build/pano.npy',pano(ce).astype(np.float32));print('tudo',f'{time.time()-t0:.0f}s')
