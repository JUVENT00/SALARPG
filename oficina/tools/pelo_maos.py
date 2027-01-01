# Pelo das maos, antebracos e tufo do peito
import sys
from caminhos import MESA,REPO
import numpy as np, math, time
from pelo import *
import lobo_corpo as C
def gera_maos(N=26000,K=5,seed=8):
    rng=np.random.default_rng(seed);D=np.load(MESA+'/build/corpo_raw.npz');v=D['v'];f=D['f'];vn=normais(v,f)
    cen=v[f].mean(1)
    P,t,B=raizes(v,f,N,rng,None);Nn=nrm((B[:,:,None]*vn[f[t]]).sum(1))
    m=(P[:,0]<4).astype(int);c=np.cos(C.MDIR)[m];s=np.sin(C.MDIR)[m];px=P[:,0]-C.PUN[m,0];pz=P[:,2]-C.PUN[m,2]
    a=px*s+pz*c;l=px*c-pz*s;b=np.where(m==0,-l,l);h=P[:,1]-C.TAMPO
    # distancia ao dedo mais perto, parametro ao longo do dedo
    bd=np.full(len(P),1e9);tt=np.zeros(len(P));dirL=np.zeros((len(P),3));qual=np.zeros(len(P),int)
    L=np.stack([a,b,h],1)
    for k in range(5):
        for j in range(3):
            p=C.DED[k,j];q=C.DED[k,j+1];d=q-p;u=np.clip(((L-p)@d)/(d@d),0,1);dd=np.linalg.norm(L-p-d*u[:,None],axis=1)
            w=dd<bd;bd[w]=dd[w];tt[w]=(j+u[w])/3;dirL[w]=nrm(d);qual[w]=k
    dedo=np.clip((a-7.0)/3.0,0,1)*(bd<2.2); dedo=np.where(qual==4,np.clip((tt-.12)/.25,0,1)*(bd<2.3),dedo)
    # direcoes em mundo
    def mundo(La,Lb,Lh): 
        ll=np.where(m==0,-Lb,Lb); return np.stack([La*s+ll*c,Lh,La*c-ll*s],1)
    fd=mundo(dirL[:,0],dirL[:,1],dirL[:,2]); ax=nrm(C.PUN-C.COT)[m]
    fr=mundo(np.ones(len(P)),b*.05,np.zeros(len(P)))
    w=np.clip((a+2)/4,0,1)[:,None]; FD=ax*(1-w)+fr*w; FD=FD*(1-dedo[:,None])+fd*dedo[:,None]
    FD=FD+np.stack([np.zeros(len(P)),-.18*np.ones(len(P)),np.zeros(len(P))],1)
    le=np.where(a<0,1.5+1.1*np.clip(-a/12,0,1),1.5-.5*np.clip(a/9,0,1)); le=le*(1-dedo)+dedo*(.95-.55*tt)
    cima=np.clip((Nn[:,1]+.35)/.5,0,1)   # palma quase sem pelo
    vis=((cima>.15)|(a<1))&(h>.35)&~((dedo>.5)&(tt>.965))&(cima*.9+.1>rng.random(len(P)))
    le=le*(.45+.55*cima)
    pos=(P,Nn,FD,le,a,b,h,dedo,tt,cima)
    P,Nn,FD,le,a,b,h,dedo,tt,cima=[q[vis] for q in pos]
    Rr=np.clip(.030*np.maximum(le,.4)**.42,.018,.075)*math.sqrt(60000/(N*2.1))*1.05;kp=afina(P,N,Rr,rng)
    P,Nn,FD,le,a,b,h,dedo,tt,cima=[q[kp] for q in (P,Nn,FD,le,a,b,h,dedo,tt,cima)];n=len(P)
    g=fb(P*.25,12)[:,None]
    esc=np.clip(.55+.45*np.clip(-a/14,0,1)+g[:,0]*.5,0,1)[:,None]
    cb=CREME*.80*(1-esc)+CINZA*.85*esc; ct=CINZAC*(1-esc)+PRETO*1.2*esc
    dd=dedo[:,None]; cb=cb*(1-dd)+(CREME*.72*(1-tt[:,None]*.55)+CINZAE*tt[:,None]*.45)*dd; ct=ct*(1-dd)+(CINZA*(1-tt[:,None]*.6))*dd
    k=np.clip(.35+.5*esc[:,0]*(1-dedo)+.25*dedo*tt,0,1)
    li=np.radians(np.where(dedo>.5,15,21)*np.ones(n))
    X,cb,ct,tipo,larg,fora=cresce(P,Nn,FD,le,li,cb,ct,k,C.campo_maos,rng,K,fl=.035)
    # nada entra no tampo
    X[...,1]=np.maximum(X[...,1],C.TAMPO+.03)
    print('maos',n,'fios');return dict(X=X,N=Nn,cb=cb,ct=ct,k=tipo,larg=larg*1.05,le=le,fora=fora,a=a)
def gera_peito(N=5200,K=7,seed=4):
    rng=np.random.default_rng(seed);D=np.load(MESA+'/build/corpo_raw.npz');v=D['bv'];f=D['bf'];vn=normais(v,f)
    cen=v[f].mean(1);dens=((np.abs(cen[:,0])<7.5*np.clip((cen[:,1]-92)/16,0.12,1))&(cen[:,1]>94.5)&(cen[:,1]<114)&(cen[:,2]>0)).astype(float)
    P,t,B=raizes(v,f,N,rng,dens);P=P;Nn=nrm((B[:,:,None]*vn[f[t]]).sum(1))
    le=2.6+2.4*np.clip((P[:,1]-95)/12,0,1);Rr=np.full(len(P),.095);kp=afina(P,N,Rr,rng);P,Nn,le=P[kp],Nn[kp],le[kp];n=len(P)
    FD=np.stack([P[:,0]*.10,-np.ones(n),.25*np.ones(n)],1)
    cb=np.tile(BRANCO*.95,(n,1));ct=np.tile(CREME,(n,1));k=np.full(n,.15);li=np.radians(np.full(n,38.))
    X,cb,ct,tipo,larg,fora=cresce(P,Nn,FD,le,li,cb,ct,k,C.campo_corpo,rng,K,fl=.06,gv=.7)
    print('peito',n,'fios');return dict(X=X,N=Nn,cb=cb,ct=ct,k=tipo,larg=larg,le=le,fora=fora)
if __name__=='__main__':
    m=gera_maos();np.savez(MESA+'/build/pelo_maos.npz',**m)
    p=gera_peito();np.savez(MESA+'/build/pelo_peito.npz',**p)
