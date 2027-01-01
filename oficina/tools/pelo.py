# Pelo do lobo: raizes, penteado, tufos, cor. Unidade cm.
import sys
from caminhos import MESA,REPO
import numpy as np, math, time
from scipy.spatial import cKDTree
import lobo_cabeca as L
from sdf import *
def s2l(c): 
    c=np.asarray(c,float)/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
CREME=s2l((222,208,184));BRANCO=s2l((236,228,214));TAN=s2l((168,134,98));FERRUGEM=s2l((140,98,64));CINZAC=s2l((158,152,144));CINZA=s2l((112,107,102));CINZAE=s2l((66,62,60));PRETO=s2l((30,27,26))
# posicao, direcao, comprimento, levantamento(graus), cor base, cor ponta, quanto a ponta escurece (0..1)
G=[
((0,.6,14.0),(0,.15,-1),.42,14,CINZAE*.9,PRETO,.6),
((0,1.0,11),(0,.16,-1),.55,13,TAN*.45+CINZAE*.35,PRETO,.6),
((0,1.5,8),(0,.24,-1),.72,13,TAN*.6+CINZAE*.2,PRETO,.6),
((0,2.4,5),(0,.4,-1),1.0,15,TAN*.62+CINZAE*.2,PRETO,.65),
((2.1,.4,11.5),(.25,.0,-1),.50,13,TAN*.9,CINZAE,.4),
((3.0,-1.2,12),(.3,-.25,-1),.50,13,CREME,CINZAC,.2),
((2.9,-1.3,9),(.3,-.25,-1),.65,14,CREME,CINZAC,.2),
((3.6,-.6,6),(.4,-.28,-1),.85,15,CREME*.92,TAN,.25),
((2.5,-3.5,12),(.25,-.6,-.9),.50,16,BRANCO,CREME,.1),
((2.9,-3.3,8),(.3,-.55,-.9),.62,16,BRANCO,CREME,.1),
((1.2,-4.0,14.2),(.3,-.8,-.5),.40,15,BRANCO,CREME,.1),
((0,-5.9,13),(0,-.5,-1),.75,18,BRANCO,CREME,.1),
((0,-6.6,9),(0,-.3,-1),1.1,18,BRANCO,CREME,.1),
((2.3,-5.2,8),(.35,-.5,-1),.9,18,BRANCO,CREME,.1),
((3.2,-5.3,4),(.5,-.55,-.9),1.5,20,BRANCO,CREME,.1),
((0,3.3,3.0),(0,.85,-.6),1.2,18,TAN*.5+CINZAE*.3,PRETO,.75),
((1.9,3.9,3.2),(.3,.9,-.35),1.0,20,CREME*.8,CINZAE,.45),
((3.3,4.2,2.5),(.5,.75,-.6),1.15,22,BRANCO*1.05,CREME,.10),
((5.0,3.6,.8),(.75,.35,-.8),1.2,18,CREME*.9,CINZA,.35),
((0,6.0,0),(0,.5,-1),2.0,22,CINZA*.62,PRETO,.95),
((2.6,6.1,0),(.3,.5,-1),2.0,22,CINZA*.8,PRETO,.9),
((4.6,5.2,-1.5),(.55,.35,-.9),1.9,22,CINZA,PRETO,.8),
((0,6.8,-5),(0,-.02,-1),2.9,25,CINZA*.6,PRETO,.95),
((3.5,6.3,-5.5),(.3,-.05,-1),2.8,25,CINZA*.8,PRETO,.9),
((3.4,-.25,3.9),(.75,-.35,-.7),.75,16,CREME,CINZA,.2),
((1.9,1.3,4.2),(.35,-.3,-.9),.6,13,CINZA*.8,CINZAE,.5),
((5.5,1.2,1.2),(.75,-.02,-1),1.3,19,CINZA*.75,PRETO,.75),
((5.4,-2.2,1.6),(.8,-.5,-.75),1.9,25,BRANCO,CREME,.12),
((6.9,-1.2,-1.5),(.85,-.45,-.75),3.1,31,BRANCO*.92,CINZA,.40),
((7.4,-1.0,-4.5),(.9,-.5,-.65),5.2,37,CINZAC*.85,PRETO,.8),
((6.0,-4.5,-1.5),(.8,-.85,-.45),3.8,34,BRANCO,CINZAC,.2),
((6.6,-4.5,-4.5),(.9,-.95,-.3),5.8,38,BRANCO*.9,CINZAE,.5),
((3.5,-7.0,0),(.45,-1,-.3),2.6,28,BRANCO,CREME,.1),
((0,-7.3,2),(0,-.8,-.65),2.2,24,BRANCO,CREME,.1),
((0,-9,-2.2),(0,-1,.05),5.0,32,BRANCO,CREME,.15),
((4.5,-9,-4),(.45,-1,.02),5.8,35,BRANCO*.92,CINZAC,.3),
((7.2,-6.5,-8),(.7,-1,-.1),6.4,37,CINZAC*.8,PRETO,.75),
((6.8,1.2,-7),(.75,-.55,-.75),4.6,33,CINZA*.8,PRETO,.9),
((4.0,4.6,-10),(.45,-.6,-.8),4.0,27,CINZA,PRETO,.8),
((0,4.5,-11.5),(0,-.6,-.85),4.2,27,CINZA*.9,PRETO,.85),
((0,-2,-15),(0,-1,-.35),5.2,28,CINZA*.9,PRETO,.85),
((7.0,-3,-12.5),(.6,-1,-.3),5.4,31,CINZAC,PRETO,.7),
((0,-12.5,-5.2),(0,-1,.25),5.2,28,BRANCO*.97,CREME,.15),
((7.5,-12.5,-10),(.55,-1,.05),5.6,31,CINZAC,CINZAE,.55),
((0,-10,-20),(0,-1,-.3),5.4,29,CINZA*.9,PRETO,.85),
]
GP=np.array([g[0] for g in G],float);GD=np.array([g[1] for g in G],float);GD/=np.linalg.norm(GD,axis=1,keepdims=True)
GL=np.array([g[2] for g in G]);GA=np.radians([g[3] for g in G]);GB=np.array([g[4] for g in G]);GT=np.array([g[5] for g in G]);GK=np.array([g[6] for g in G])
def campos(P,N):
    """direcao tangente, comprimento, lift, corbase, corponta, k em cada ponto"""
    sx=np.where(P[:,0]>=0,1.,-1.); Q=P.copy();Q[:,0]=np.abs(Q[:,0])
    d2=((Q[:,None,:]-GP[None])**2).sum(-1)
    dm=np.sqrt(d2.min(1))
    sg=np.clip(dm*.9,1.0,2.6)[:,None]
    w=np.exp(-d2/(2*sg*sg))+1e-7/(d2+1.); w/=w.sum(1,keepdims=True)
    D=w@GD
    # perto do plano do meio a componente x some
    D[:,0]*=np.clip(Q[:,0]/1.2,0,1)
    D[:,0]*=sx
    le=w@GL; li=w@GA; cb=w@GB; ct=w@GT; k=w@GK
    return D,le,li,cb,ct,k,Q,sx
def olho_cima(P):
    """0 a 1: quanto o ponto esta na beirada de cima do olho. Ali a beirada preta e a da palpebra, que se mexe"""
    X=np.abs(P[:,0])-L.EYE[0];Y=P[:,1]-L.EYE[1];Z=P[:,2]-L.EYE[2];c,s=math.cos(L.EYAW),math.sin(L.EYAW);X,Z=c*X-s*Z,s*X+c*Z;c,s=math.cos(L.EPIT),math.sin(L.EPIT);Y,Z=c*Y+s*Z,-s*Y+c*Z;c,s=math.cos(L.EROLL),math.sin(L.EROLL);X,Y=c*X+s*Y,-s*X+c*Y
    r=np.sqrt(X*X+Y*Y+Z*Z)+1e-6;x,y=X/r,Y/r;t=np.clip((y-.10)/.28,0,1);b=np.clip((1.05-np.abs(x))/.30,0,1);return t*t*(3-2*t)*b*b*(3-2*b)
def raizes(v,f,N,rng,dens=None):
    a=v[f[:,0]];b=v[f[:,1]];c=v[f[:,2]]
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    if dens is not None: ar=ar*dens
    M=int(N*2.6); t=rng.choice(len(f),M,p=ar/ar.sum())
    r1=np.sqrt(rng.random(M));r2=rng.random(M)
    B=np.stack([1-r1,r1*(1-r2),r1*r2],1)
    P=B[:,:1]*a[t]+B[:,1:2]*b[t]+B[:,2:]*c[t]
    return P,t,B
def afina(P,N,R,rng):
    """eliminacao gulosa aproximada: espalha por igual respeitando raio local R"""
    tr=cKDTree(P);o=rng.permutation(len(P));viv=np.ones(len(P),bool);keep=[]
    nb=tr.query_ball_point(P,R*1.0,workers=2)
    for i in o:
        if viv[i]:
            keep.append(i)
            viv[nb[i]]=False
    return np.array(keep)
def normais(v,f):
    n=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],fn)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def grad(P,field,e=.06):
    g=np.zeros_like(P)
    for i in range(3):
        d=np.zeros(3);d[i]=e; g[:,i]=field(P+d)-field(P-d)
    return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def cresce(P,Nn,FD,le,li,cb,ct,k,campo,rng,K=7,pmax=.05,fl=.05,tufo=((.42,.62),(.16,.35)),gv=1.):
    n=len(P)
    T=nrm(FD-(FD*Nn).sum(1,keepdims=True)*Nn)
    # ruido no penteado
    nz=np.stack([fb(P*.35,s) for s in (1,2,3)],1); T=nrm(T+nz*.35); T=nrm(T-(T*Nn).sum(1,keepdims=True)*Nn)
    T=nrm(T+rng.normal(0,.10,(n,3)))
    lon=rng.random(n); le=le*(.72+.5*lon**1.5)*(1+.18*fb(P*.5,9))
    fora=rng.random(n)<fl; le=np.where(fora,le*1.35,le)
    li=li*(.75+.5*rng.random(n))+np.where(fora,.16,0)
    d=nrm(T*np.cos(li)[:,None]+Nn*np.sin(li)[:,None])
    X=np.zeros((n,K,3));X[:,0]=P-Nn*.02
    seg=(le/(K-1))[:,None]; grav=np.array([0,-1,0])
    cur=rng.normal(0,1,(n,3)); cur-= (cur*T).sum(1,keepdims=True)*T; cur=nrm(cur)
    amp=(.05+.10*rng.random(n))[:,None]
    for i in range(1,K):
        s=i/(K-1)
        d=nrm(d+(T-Nn*.10)*.16+grav*.045*gv*np.clip(le,0,4)[:,None]*.5+cur*amp*math.cos(s*4.2))
        q=X[:,i-1]+d*seg
        sd=campo(q); mn=(.02+.05*s*np.minimum(le,3))
        bad=sd<mn
        if bad.any():
            g=grad(q[bad],campo); q[bad]+=g*(mn[bad]-sd[bad])[:,None]
            d[bad]=nrm(q[bad]-X[bad,i-1])
        X[:,i]=q
    # ---- tufos: fios vizinhos se juntam na ponta
    for esc,forca in tufo:
        rc=np.clip(le*esc,.07,1.3)
        o=rng.permutation(n); tr=cKDTree(P); viv=np.ones(n,bool);c=[]
        nb=tr.query_ball_point(P,rc*.8,workers=2)
        for i in o:
            if viv[i]: c.append(i); viv[nb[i]]=False
        c=np.array(c); _,a=cKDTree(P[c]).query(P); a=c[a]
        ds=np.linalg.norm(P-P[a],axis=1); fo=forca*np.exp(-(ds/(rc*1.4))**2)*(~fora)*(.6+.4*rng.random(n))
        for i in range(1,K):
            s=i/(K-1); w=(fo*s**1.4)[:,None]
            alvo=P[a]+ (X[a,i]-X[a,0])
            X[:,i]=X[:,i]*(1-w)+alvo*w
    # ---- cor por fio
    var=rng.normal(0,.12,n)[:,None]; cb=np.clip(cb*(1+var),0,1); ct=np.clip(ct*(1+var*.6),0,1)
    q=rng.random(n); pr=(q<.10*k*1.6)[:,None]; br=(q>.93)[:,None]
    cb=np.where(pr,cb*.25,cb); ct=np.where(br&(k[:,None]>.3),cb*1.15,ct)
    # quanto da ponta e escura
    tipo=np.clip(k*(.55+.9*rng.random(n)),0,1)
    larg=np.clip(.030+.011*le,.028,.085)*(.75+.5*rng.random(n))
    return X,cb,ct,tipo,larg,fora
def gera(N=60000,K=7,seed=3):
    rng=np.random.default_rng(seed);t0=time.time()
    D=np.load(MESA+'/build/cabeca_raw.npz');v=D['v'];f=D['f']
    vn=normais(v,f)
    # densidade: mais no rosto (fio curto), menos no pescoco
    cen=v[f].mean(1); _,le,*_=campos(cen,None)
    dens=1.0/np.clip(le,.45,5.)**.62
    dens*= (cen[:,1]>-15.5)
    P,t,B=raizes(v,f,N,rng,dens)
    Nn=nrm((B[:,:,None]*vn[f[t]]).sum(1))
    aux=L.head_aux(P)
    op,lip,ew,ev,eu,dn,re,de=aux.T
    ear=(ev>0.06)&(de<0.45)
    # o pelo dentro da orelha x costas
    bo=L.boca_aux(P)   # a mandibula foi esculpida aberta: o penteado e decidido na posicao fechada e depois gira junto
    vis=(dn>0.10)&(op>0.15)&~((re<L.ER+0.14)&(op<0.2))&(lip<0.62)&(P[:,1]>-15.5)&(bo[:,1]<.12)&~((bo[:,4]<.25)&(P[:,1]<-3.0)&(bo[:,1]>.02))
    def _sg(a,b): q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1);a=np.array(a);b=np.array(b);t=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None];return np.linalg.norm(q-a-(b-a)*t,axis=1)
    vis&=(_sg((.66,-.62,15.4),(.58,-.66,12.6))>.62)&(_sg((.82,-.74,15.5),(1.66,-.94,14.0))>.42)   # nada de fio aparecendo por dentro da narina
    P=P[vis];Nn=Nn[vis];aux=aux[vis];ear=ear[vis];bo=bo[vis];op,lip,ew,ev,eu,dn,re,de=aux.T
    Pf=np.stack([P[:,0],bo[:,2],bo[:,3]],1)
    FD,le,li,cb,ct,k,Q,sx=campos(Pf,Nn);ang=L.ABRE*bo[:,0];_c,_s=np.cos(ang),np.sin(ang);FD=np.stack([FD[:,0],_c*FD[:,1]-_s*FD[:,2],_s*FD[:,1]+_c*FD[:,2]],1)
    # raio local pra espalhar
    R=np.clip(.030*np.maximum(le,.4)**.42,.018,.075)*math.sqrt(60000/N)
    kp=afina(P,N,R,rng)
    P,Nn,FD,le,li,cb,ct,k,Q,sx,ear=[a[kp] for a in (P,Nn,FD,le,li,cb,ct,k,Q,sx,ear)];aux=aux[kp];op,lip,ew,ev,eu,dn,re,de=aux.T
    n=len(P)
    # ---- orelha
    vx=nrm((L.ET-L.EB)[None])[0]
    ve=np.stack([sx*vx[0],np.full(n,vx[1]),np.full(n,vx[2])],1)
    yaw=math.radians(30); nf=np.array([math.sin(yaw),.02,math.cos(yaw)]);nf-=nf@vx*vx;nf/=np.linalg.norm(nf)
    ux=np.cross(vx,nf)
    ue=np.stack([sx*ux[0],np.full(n,ux[1]),np.full(n,ux[2])],1); ne=np.stack([sx*nf[0],np.full(n,nf[1]),np.full(n,nf[2])],1)
    front=ear&((Nn*ne).sum(1)>0.15); back=ear&~front
    eb=np.clip((ev-.06)/.25,0,1)[:,None]
    dear=ve*1.0+ue*(eu*.35)[:,None]
    FD=np.where(back[:,None],FD*(1-eb)+dear*eb,FD)
    # de dentro: vem da borda interna pra fora e pra cima
    FD=np.where(front[:,None],ve*.75+ue*.75*np.sign(-ux[0]+1e-9)*-1*0+ue*(-np.sign(eu)*.55)[:,None]+ne*.25,FD)
    edge=np.clip((np.abs(eu)-.62)/.38,0,1)
    le=np.where(back,le*(1-eb[:,0])+eb[:,0]*(.75+.25*edge),le)
    le=np.where(front,(.55+1.9*np.exp(-((np.abs(eu)-.72)/.28)**2)*np.clip(1.05-ev,0,1)),le)
    li=np.where(back,math.radians(14),np.where(front,math.radians(34),li))
    rim=np.clip((ev-.55)/.45,0,1)*.6+edge*.55
    cbk=FERRUGEM*.75+CINZA*.35
    e1=eb
    cb=np.where(back[:,None],cb*(1-e1)+e1*(cbk*(1-rim[:,None]*.6)+PRETO*rim[:,None]*.6),cb)
    ct=np.where(back[:,None],ct*(1-e1)+e1*(CINZAE*(1-rim[:,None]*.7)+PRETO*rim[:,None]*.7),ct)
    cb=np.where(front[:,None],CREME*.85*(1-.5*edge[:,None]*np.clip(ev*1.6-.6,0,1)[:,None]),cb);ct=np.where(front[:,None],CREME*.8,ct);k=np.where(front,.2,k)
    # ---- rosto: fio mais curto perto do olho, nariz, boca
    le=le*np.clip(.35+(op-.15)/.9*.65,.35,1.)*np.clip(.35+(dn-.1)/1.2*.65,.35,1.)*np.clip(1.-lip*.7,.3,1.)
    # marcas: risco escuro do canto do olho, contorno preto do olho e labio
    an=(np.exp(-((op-.15)/.28)**2)*(1-.48*olho_cima(P)))[:,None]
    cb=cb*(1-an*.85)+PRETO*an*.85; ct=ct*(1-an*.85)+PRETO*an*.85
    bl=np.clip(lip*1.6-.15,0,1)[:,None]; cb=cb*(1-bl)+PRETO*1.3*bl; ct=ct*(1-bl)+PRETO*1.3*bl
    X,cb,ct,tipo,larg,fora=cresce(P,Nn,FD,le,li,cb,ct,k,L.head_field,rng,K)
    print(f'fios {n} em {time.time()-t0:.1f}s',flush=True)
    return dict(X=X,N=Nn,cb=cb,ct=ct,k=tipo,larg=larg,le=le,fora=fora,ear=ear,front=front)
from numba import njit,prange
@njit(parallel=True,cache=True)
def _fb(P,s):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]): o[i]=fbm(P[i,0]+31.7*s,P[i,1],P[i,2],3,s)
    return o
def fb(P,s): return _fb(np.ascontiguousarray(P),s)
if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 60000
    h=gera(N); np.savez(MESA+'/build/pelo_cabeca.npz',**h)
