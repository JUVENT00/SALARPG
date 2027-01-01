# Transforma a simulacao em roupa pronta: superficies lisas, punho, colete de couro, tira, fivela, broches, corrente, costura, remendo, fios soltos.
import sys
from caminhos import MESA,REPO
import numpy as np, math
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
import trimesh
import lobo_corpo as C
from sdf import *
from pelo import nrm, normais, fb
rng=np.random.default_rng(11)
R=np.load(MESA+'/build/roupa_raw.npz')
class Pano:
    """superficie cubica sobre a grade simulada; u,v em 0..1"""
    def __init__(s,v,nu,nv,uv,fecha=False,suave=.7):
        g=v.reshape(nv,nu,3).astype(float); U=uv.reshape(nv,nu,2).astype(float)
        s.fecha=fecha
        if fecha:
            k=6; g=np.concatenate([g[:,-k:],g,g[:,:k+1]],1); per=U[:,-1:]+(U[:,-1:]-U[:,-2:-1])-U[:,:1]; per[...,1]=0
            U=np.concatenate([U[:,-k:]-per,U,U[:,:k+1]+per],1); iu=(np.arange(-k,nu+k+1))/nu
        else: iu=np.arange(nu)/(nu-1)
        iv=np.arange(nv)/(nv-1)
        for c in range(3): g[...,c]=gaussian_filter(g[...,c],suave,mode='nearest')
        s.S=[RectBivariateSpline(iv,iu,g[...,c],kx=3,ky=3,s=0) for c in range(3)]
        s.Uv=[RectBivariateSpline(iv,iu,U[...,c],kx=1,ky=1,s=0) for c in range(2)]
    def p(s,u,v): return np.stack([q.ev(v,u) for q in s.S],-1)
    def d(s,u,v): return np.stack([q.ev(v,u,dy=1) for q in s.S],-1),np.stack([q.ev(v,u,dx=1) for q in s.S],-1)
    def n(s,u,v):
        a,b=s.d(u,v); return nrm(np.cross(a,b))
    def uv(s,u,v): return np.stack([q.ev(v,u) for q in s.Uv],-1)
    def malha(s,NU,NV,sinal=1):
        u=np.arange(NU+1)/NU if s.fecha else np.linspace(0,1,NU+1); v=np.linspace(0,1,NV+1)
        A,B=np.meshgrid(u,v); a=A.ravel();b=B.ravel()
        P=s.p(a,b);N=s.n(a,b)*sinal;T=s.uv(a,b)
        i=np.arange(NU);j=np.arange(NV);I,J=np.meshgrid(i,j);o=(J*(NU+1)+I).ravel()
        F=np.concatenate([np.stack([o,o+1,o+NU+2],1),np.stack([o,o+NU+2,o+NU+1],1)])
        if sinal<0: F=F[:,::-1]
        return P,N,T,F,np.stack([a,b],1)
nu,nv=R['capa_n'];capa=Pano(R['capa_v'],nu,nv,R['capa_u'],False,.75)
gu,gv=R['gola_n']
# a barra da gola desce e abre na frente, pra cobrir a emenda com a capa
def _desce_gola():
    q=R['gola_v'].reshape(gv,gu,3).astype(float).copy();a=np.arange(gu)/gu*2*np.pi;v=np.arange(gv)/(gv-1)
    fr=np.clip(((1-np.cos(a))*.5-.30)/.45,0,1);fr=fr*fr*(3-2*fr);t=np.clip((v-.42)/.58,0,1);w=(t*t*(3-2*t))[:,None]*fr[None]
    r=q-np.array([0,0,-3.]);r[...,1]=0;r/=np.linalg.norm(r,axis=-1,keepdims=True)+1e-6
    q+=r*(w*3.7)[...,None];q[...,1]-=w*3.5; return q.reshape(-1,3)
gola=Pano(_desce_gola(),gu,gv,R['gola_u'],True,.95)
mang=[Pano(R['manga%d_v'%m],56,74,R['manga%d_u'%m],True,.75) for m in range(2)]
def sinal_fora(p,centro):
    u=rng.random(400);v=rng.random(400)*.8+.1; P=p.p(u,v);N=p.n(u,v); return 1 if ((P-centro(P))*N).sum(1).mean()>0 else -1
eixo=lambda P: np.stack([P[:,0]*0,P[:,1]-6,P[:,2]*0-4],1)
sc=sinal_fora(capa,eixo);sg=sinal_fora(gola,eixo)
def eixo_braco(m):
    def f(P):
        a=C.OMBRO*[1 if m==0 else -1,1,1];b=C.COT[m];c=C.PUN[m]
        def pj(P,a,b): t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]; return a+(b-a)*t
        q1=pj(P,a,b);q2=pj(P,b,c); d1=np.linalg.norm(P-q1,axis=1);d2=np.linalg.norm(P-q2,axis=1); return np.where((d1<d2)[:,None],q1,q2)
    return f
sm=[sinal_fora(mang[m],eixo_braco(m)) for m in range(2)]
PART={}
def add(nome,P,N,T,F,mat,extra=None):
    PART.setdefault(nome,[]).append((np.asarray(P,float),np.asarray(N,float),np.asarray(T,float),np.asarray(F,int),mat,extra))
# ---------- pontos de costura: fio de verdade entrando e saindo do pano
def ponto(p0,p1,n0,n1,r=.055,alto=.10,seg=4,lad=4,uvk=0.):
    t=np.linspace(0,1,seg); h=np.sin(np.pi*t)**.55
    c=p0[None]*(1-t)[:,None]+p1[None]*t[:,None]; n=nrm(n0[None]*(1-t)[:,None]+n1[None]*t[:,None])
    c=c+n*(h*alto-.045)[:,None]
    d=nrm(np.gradient(c,axis=0)); b=nrm(np.cross(d,n)); nn=np.cross(b,d)
    a=np.linspace(0,2*np.pi,lad,endpoint=False); rr=r*(.75+.35*np.sin(np.pi*t))
    V=c[:,None]+ (np.cos(a)[None,:,None]*b[:,None]+np.sin(a)[None,:,None]*nn[:,None])*rr[:,None,None]
    N=np.cos(a)[None,:,None]*b[:,None]+np.sin(a)[None,:,None]*nn[:,None]
    N=np.broadcast_to(N,V.shape)
    F=[]
    for i in range(seg-1):
        for j in range(lad):
            A=i*lad+j;B=i*lad+(j+1)%lad;F+=[(A,B,B+lad),(A,B+lad,A+lad)]
    U=np.stack(np.broadcast_arrays(a[None]/6.28*.3,t[:,None]),-1)
    return V.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),np.array(F)
def junta(L):
    V=[];N=[];U=[];F=[];o=0
    for v,n,u,f in L: V.append(v);N.append(n);U.append(u);F.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(N),np.concatenate(U),np.concatenate(F)
def linha(pano,pts,passo,comp,sinal,off=.05,torto=.06,**k):
    """costura seguindo um caminho (u,v) na superficie"""
    pts=np.array(pts,float); uu=np.interp(np.linspace(0,1,900),np.linspace(0,1,len(pts)),pts[:,0]);vv=np.interp(np.linspace(0,1,900),np.linspace(0,1,len(pts)),pts[:,1])
    P=pano.p(uu,vv);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    L=[];x=passo*.5
    while x<s[-1]-comp:
        x0=x+rng.normal(0,.04);x1=x0+comp*(1+rng.normal(0,.10))
        a=np.interp([x0,x1],s,uu);b=np.interp([x0,x1],s,vv)
        p=pano.p(a,b);n=pano.n(a,b)*sinal
        lat=nrm(np.cross(p[1]-p[0],n[0])); j=rng.normal(0,torto,2)
        L.append(ponto(p[0]+n[0]*off+lat*j[0],p[1]+n[1]*off+lat*j[1],n[0],n[1],**k)); x+=passo
    return L
def chuleado(pano,pts,passo,larg,sinal,off=.05,**k):
    """ponto de chuleio: atravessa a borda"""
    pts=np.array(pts,float); uu=np.interp(np.linspace(0,1,1200),np.linspace(0,1,len(pts)),pts[:,0]);vv=np.interp(np.linspace(0,1,1200),np.linspace(0,1,len(pts)),pts[:,1])
    P=pano.p(uu,vv);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    L=[];x=passo*.5
    while x<s[-1]-passo*.5:
        x0=x+rng.normal(0,.05);a=np.interp([x0-.01,x0+.01],s,uu);b=np.interp([x0-.01,x0+.01],s,vv)
        p=pano.p(a,b);n=(pano.n(a,b)*sinal)[0];t=nrm(p[1]-p[0]);l=np.cross(t,n);c=p.mean(0)+n*off
        w=larg*(1+rng.normal(0,.14)); sk=rng.normal(.18,.10)
        L.append(ponto(c-l*w*.5-t*sk,c+l*w*.5+t*sk,n,n,**k)); x+=passo
    return L
fios=[]   # fios soltos: (pontos K,3), largura, cor
def fiapo(p,d,n,comp,larg,cor,K=7,enrola=.5):
    X=[p];q=rng.normal(0,1,3)
    for i in range(1,K):
        d=nrm(d+np.array([0,-1,0])*.16+np.cross(d,q)*enrola*.5+rng.normal(0,.10,3)); X.append(X[-1]+d*comp/(K-1))
    fios.append((np.array(X),larg,cor))
if __name__=='__main__':
    # ---------- capa
    P,N,T,F,UV=capa.malha(122,50,sc); 
    add('capa',P,N,T,F,'la',UV)
    # avesso com espessura
    esp=.34
    Pi=P-N*esp
    # avesso so aparece perto das bordas
    fu=UV[F].mean(1); m_=(fu[:,1]>.80)|(fu[:,0]<.10)|(fu[:,0]>.90)
    add('capa',Pi,-N,T+[.37,.11],F[m_][:,::-1],'la',UV)
    def borda(pts,nome='capa',pano=capa,s=sc,e=esp,mat='la',M=220):
        pts=np.array(pts,float);k=np.linspace(0,1,M);uu=np.interp(k,np.linspace(0,1,len(pts)),pts[:,0]);vv=np.interp(k,np.linspace(0,1,len(pts)),pts[:,1])
        p=pano.p(uu,vv);n=pano.n(uu,vv)*s;t=nrm(np.gradient(p,axis=0));o=nrm(np.cross(t,n))
        # direcao pra fora da peca
        cu=pano.p(np.clip(uu*.96+.02,0,1),np.clip(vv*.96+.02,0,1)); 
        if ((cu-p)*o).sum(1).mean()>0: o=-o
        an=np.linspace(0,np.pi,6);V=[];NN=[]
        for a in an:
            V.append(p-n*e*.5+n*math.cos(a)*e*.5+o*math.sin(a)*e*.55);NN.append(n*math.cos(a)+o*math.sin(a))
        V=np.stack(V,1);NN=np.stack(NN,1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]*.01
        U=np.stack(np.broadcast_arrays(L[:,None],an[None]*.003),-1);F=[]
        m=len(an)
        for i in range(M-1):
            for j in range(m-1):
                A=i*m+j;F+=[(A,A+1,A+m+1),(A,A+m+1,A+m)]
        F=np.array(F);V=V.reshape(-1,3);NN=NN.reshape(-1,3)
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
        if (fn*NN[F[:,0]]).sum()<0: F=F[:,::-1]
        add(nome,V,NN,U.reshape(-1,2),F,mat,np.stack([np.repeat(uu,m),np.repeat(vv,m)],1))
    borda([(0,1),(1,1)],M=420);borda([(0,0),(0,1)],M=130);borda([(1,0),(1,1)],M=130)
    # chuleado de linha clara na barra e nas frentes
    L=chuleado(capa,[(0.004,.972),(.996,.972)],1.55,1.25,sc,r=.062,alto=.13)
    L+=chuleado(capa,[(.0125,.06),(.0125,.97)],1.35,1.1,sc,r=.06,alto=.12)+chuleado(capa,[(.9875,.06),(.9875,.97)],1.35,1.1,sc,r=.06,alto=.12)
    # costura dos ombros
    L2=linha(capa,[(.30,.05),(.295,.97)],.95,.62,sc,r=.05,alto=.08)+linha(capa,[(.70,.05),(.705,.97)],.95,.62,sc,r=.05,alto=.08)
    add('linha',*junta(L+L2),'linha')
    # remendo na frente esquerda dele, com pontos grandes e tortos
    for (u0,u1,v0,v1,ma) in ((.845,.925,.50,.80,'remendo'),(.115,.165,.60,.80,'couro')):
        n=22;a=np.linspace(0,1,n);A,B=np.meshgrid(a,a)
        j1=.05*np.sin(B*5+1)+.03*np.sin(B*11);j2=.05*np.sin(A*6+2);uu=u0+(u1-u0)*(A+(A-.5)*j1);vv=v0+(v1-v0)*(B+(B-.5)*j2)
        p=capa.p(uu.ravel(),vv.ravel());nn=capa.n(uu.ravel(),vv.ravel())*sc
        edge=np.minimum(np.minimum(A,1-A),np.minimum(B,1-B)).ravel()
        p=p+nn*(.05+.16*np.clip(edge/.05,0,1)**.5+.05*fb(p*.5,4))[:,None]
        I,J=np.meshgrid(np.arange(n-1),np.arange(n-1));o=(J*n+I).ravel();F=np.concatenate([np.stack([o,o+1,o+n+1],1),np.stack([o,o+n+1,o+n],1)])
        if sc<0: F=F[:,::-1]
        w=np.linalg.norm(capa.p(np.array([u1]),np.array([v0]))-capa.p(np.array([u0]),np.array([v0])))*.01;h=np.linalg.norm(capa.p(np.array([u0]),np.array([v1]))-capa.p(np.array([u0]),np.array([v0])))*.01
        add('remendo' if ma=='remendo' else 'couro',p,nn,np.stack([A.ravel()*w,B.ravel()*h],1)+.13,F,ma)
        m=.07
        q=[(u0+(u1-u0)*m,v0+(v1-v0)*m),(u1-(u1-u0)*m,v0+(v1-v0)*m),(u1-(u1-u0)*m,v1-(v1-v0)*m),(u0+(u1-u0)*m,v1-(v1-v0)*m),(u0+(u1-u0)*m,v0+(v1-v0)*m)]
        L=[]
        for i in range(4): L+=chuleado(capa,[q[i],q[i+1]],1.05,1.15,sc,off=.24,r=.075,alto=.10)
        add('linha',*junta(L),'linha')
    # fios soltos na barra
    la=np.array([.055,.075,.050]);
    for i in range(260):
        u=rng.random();v=.995; p=capa.p(np.array([u]),np.array([v]))[0];a,b=capa.d(np.array([u]),np.array([v]));n=capa.n(np.array([u]),np.array([v]))[0]*sc
        fiapo(p-n*.17,nrm(b[0]+rng.normal(0,.5,3)*np.linalg.norm(b[0])),n,rng.uniform(.5,2.2)*(1.8 if rng.random()<.12 else 1),.045,la*rng.uniform(.7,1.7))
    # ---------- gola
    P,N,T,F,UV=gola.malha(132,40,sg);add('gola',P,N,T,F,'malha',UV);fu=UV[F].mean(1);m_=(fu[:,1]>.84)|(fu[:,1]<.16);add('gola',P-N*.25,-N,T+[.2,.3],F[m_][:,::-1],'malha',UV)
    for i in range(160):
        u=rng.random();v=.0 if rng.random()<.5 else 1.; p=gola.p(np.array([u]),np.array([v]))[0];n=gola.n(np.array([u]),np.array([v]))[0]*sg;a,b=gola.d(np.array([u]),np.array([v]))
        fiapo(p,nrm((b[0] if v>.5 else -b[0])+rng.normal(0,.4,3)*np.linalg.norm(b[0])),n,rng.uniform(.4,1.6),.04,np.array([.11,.085,.06])*rng.uniform(.7,1.5))
    # ---------- mangas e punhos dobrados
    for m in range(2):
        pn=mang[m];P,N,T,F,UV=pn.malha(72,76,sm[m]);F=F[UV[F].mean(1)[:,1]>.40];add('camisa',P,N,T,F,'linho',UV)
        # punho: a manga dobrada duas vezes pra fora
        M=84;uu=np.arange(M+1)/M;ve=np.full(M+1,.985);p=pn.p(uu,ve);n=pn.n(uu,ve)*sm[m];a,b=pn.d(uu,ve);t=nrm(b)
        c0=eixo_braco(m)(p); rad=nrm(p-c0-((p-c0)*t).sum(1,keepdims=True)*t)
        wob=.22*np.sin(uu*2*np.pi*3+m)+.14*np.sin(uu*2*np.pi*7+1)
        prof=[(0,-.05),(.25,.35),(.1,.75),(-.6,.95),(-1.8,1.05),(-3.1,1.12),(-3.75,1.02),(-3.95,.72),(-3.6,.50),(-2.8,.42)]
        from scipy.interpolate import CubicSpline
        q=np.array(prof);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];K=22;cs=CubicSpline(s/s[-1],q);pr=cs(np.linspace(0,1,K))
        V=np.stack([p+t*(pr[k,0]*(1+.10*np.sin(uu*2*np.pi*2+2)))[:,None]*1.0+rad*(pr[k,1]*(1+wob*.35)+.10*fb(p*.6+k*.15,3+m))[:,None] for k in range(K)],0)
        V=V.reshape(-1,3);V[:,1]=np.where(V[:,2]>23.,np.maximum(V[:,1],C.TAMPO+.12),V[:,1]);I,J=np.meshgrid(np.arange(M),np.arange(K-1));o=(J*(M+1)+I).ravel();F=np.concatenate([np.stack([o,o+1,o+M+2],1),np.stack([o,o+M+2,o+M+1],1)])
        Nn=normais(V,F)
        # solda a emenda
        Nn=Nn.reshape(K,M+1,3);Nn[:,0]=Nn[:,-1]=nrm(Nn[:,0]+Nn[:,-1]);Nn=Nn.reshape(-1,3)
        rr=np.tile(rad,(K,1))
        if (Nn*rr).sum(1)[(K//3)*(M+1):(K//2)*(M+1)].mean()<0: F=F[:,::-1];Nn=-Nn
        per=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()*.01
        TT=np.stack([np.tile(uu*per,K),np.repeat(np.linspace(0,1,K)*s[-1]*.01,M+1)],1)
        add('camisa',V,Nn,TT,F,'linho')
        # pesponto do punho
        L=[]
        kk=5;ring=V.reshape(K,M+1,3);nr=Nn.reshape(K,M+1,3)
        ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring[kk],axis=0),axis=1))];x=.2
        while x<ln[-1]-.5:
            f=lambda arr,x: np.array([np.interp(x,ln,arr[:,c]) for c in range(3)])
            L.append(ponto(f(ring[kk],x)+f(nr[kk],x)*.03,f(ring[kk],x+.42)+f(nr[kk],x+.42)*.03,f(nr[kk],x),f(nr[kk],x+.42),r=.035,alto=.05,seg=4,lad=4));x+=.68
        add('linha',*junta(L),'linha')
    np.save(MESA+'/build/fiapos.npy',np.array([(a,b,c) for a,b,c in fios],dtype=object),allow_pickle=True)
    import pickle;pickle.dump(PART,open(MESA+'/build/pano.pkl','wb'))
    for k,l in PART.items(): print(k,sum(len(x[0]) for x in l),'v',sum(len(x[3]) for x in l),'t')
    print('fiapos',len(fios))
