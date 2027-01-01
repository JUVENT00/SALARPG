# Esqueleto na mão + peso por distância andando por dentro do corpo + pose sentada com a mão na mesa
import sys; sys.path.insert(0,'/home/claude/bichos')
import numpy as np, math
from limpa import *
from scipy.ndimage import binary_fill_holes, binary_dilation, binary_closing
from scipy.sparse import coo_matrix, diags; from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
OS=['quadril','peito','cabeca','bracoE','anteE','maoE','bracoD','anteD','maoD','coxaE','canelaE','peE','coxaD','canelaD','peD','rabo'];IO={n:i for i,n in enumerate(OS)}
nz=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def segs(J):
    q,p,n,c=[np.array(J[k],float) for k in('quadril','peito','pescoco','cabeca')];S={'quadril':[q,p],'peito':[p,n],'cabeca':[n,c]}
    for s,l in((1,'E'),(-1,'D')):
        g=lambda k:np.array(J.get(k+l,np.array(J[k],float)*[s,1,1]),float)
        o,co,pu,ma=g('ombro'),g('cotovelo'),g('punho'),g('mao');S['braco'+l]=[o,co];S['ante'+l]=[co,pu];S['mao'+l]=[pu,ma]
        if 'coxa' in J: a,b,t,d=g('coxa'),g('joelho'),g('tornozelo'),g('pe');S['coxa'+l]=[a,b];S['canela'+l]=[b,t];S['pe'+l]=[t,d]
    if 'rabo' in J: S['rabo']=[np.array(x,float) for x in J['rabo']]
    return S
def pesos(m,J,c):
    V,F=m['V'],m['F'];S=segs(J);h=1/110.;lo=V.min(0)-3*h;G=np.ceil((V.max(0)-lo)/h).astype(int)+4
    P=V[F];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);n=np.minimum((ar/(h*h)*3).astype(int)+1,4000);t=np.repeat(np.arange(len(F)),n);r=np.random.default_rng(0).random((len(t),2));k=r.sum(1)>1;r[k]=1-r[k];X=P[t,0]+(P[t,1]-P[t,0])*r[:,:1]+(P[t,2]-P[t,0])*r[:,1:];X=np.concatenate([X,V]);ix=((X-lo)/h).astype(int);A=np.zeros(G,bool);A[tuple(ix.T)]=1
    for ax in range(3): # enche o miolo fatia por fatia
        for i in range(G[ax]): sl=[slice(None)]*3;sl[ax]=i;A[tuple(sl)]|=binary_fill_holes(A[tuple(sl)]) if ax==1 else False
    id_=-np.ones(G,int);on=np.argwhere(A);id_[tuple(on.T)]=np.arange(len(on));I=[];Jj=[];D=[]
    for d in [(a,b,e) for a in(-1,0,1) for b in(-1,0,1) for e in(-1,0,1) if (a,b,e)>(0,0,0)]:
        q=on+d;ok=((q>=0)&(q<G)).all(1);j=np.full(len(on),-1);j[ok]=id_[tuple(q[ok].T)];k=j>=0;I.append(np.where(k)[0]);Jj.append(j[k]);D.append(np.full(k.sum(),h*math.sqrt(sum(x*x for x in d))))
    N=len(on);I=np.concatenate(I);Jj=np.concatenate(Jj);D=np.concatenate(D);Gr=coo_matrix((np.r_[D,D],(np.r_[I,Jj],np.r_[Jj,I])),shape=(N,N)).tocsr();T=cKDTree(on*h+lo+h/2);vv=id_[tuple(((V-lo)/h).astype(int).T)]
    W=np.full((len(V),len(OS)),9.)
    for nome,(a,b) in S.items():
        L=max(2,int(np.linalg.norm(b-a)/h*1.5));p=a+(b-a)*np.linspace(.04,.96,L)[:,None];d,i=T.query(p);d0=dijkstra(Gr,directed=False,indices=np.unique(i),min_only=True);W[:,IO[nome]]=np.minimum(d0[vv],9.)
    sg=c.get('sig',.040);W=np.exp(-((W-W.min(1,keepdims=True))/sg)**2)
    for s,l in((1,'E'),(-1,'D')): # braço só manda de ombro pra fora
        o,co=S['braco'+l];xa=c.get('axila',abs(o[0])-.035);f=ss(xa-.03,xa+.045,V[:,0]*s)
        for k in('braco','ante','mao'): W[:,IO[k+l]]*=f
        g=ss(-.02,.02,V[:,0]*s)
        for k in('coxa','canela','pe'): W[:,IO[k+l]]*=g
        if 'coxa' in J: y=S['coxa'+l][0][1];f=1-ss(y-c.get('virilha',.05),y+.03,V[:,1]);[W.__setitem__((slice(None),IO[k+l]),W[:,IO[k+l]]*f) for k in('coxa','canela','pe')]
    if 'semBraco' in c: q=c['semBraco'](V);[W.__setitem__((q,IO[k+l]),0) for k in('braco','ante','mao') for l in 'ED']
    W[W.sum(1)<1e-6,1]=1;W/=W.sum(1,keepdims=True)
    # alisa na malha (pontos no mesmo lugar contam como um)
    g=solda(V,2e-5);ng=g.max()+1;f=g[F];e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);M=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(ng,ng)).tocsr();M.data[:]=1;M=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M;w=np.zeros((ng,len(OS)));w[g]=W
    for _ in range(c.get('alisa',6)): w=.5*w+.5*(M@w)
    W=w[g]
    # peça pequena anda dura; e as que eu mandei
    cp=m['comp'];nc=cp.max()+1;lo_=np.full((nc,3),9.);hi=-lo_;np.minimum.at(lo_,cp,V);np.maximum.at(hi,cp,V);tam=np.linalg.norm(hi-lo_,axis=1);mat={};fc=cp[F[:,0]];nt=np.bincount(fc,minlength=nc);pri=np.zeros(nc,int);pri[fc[::-1]]=m['K'][::-1];cen=np.stack([np.bincount(cp,V[:,i],nc) for i in range(3)],1)/np.bincount(cp,minlength=nc)[:,None]
    for q in range(nc):
        i=cp==q;b=B(lo_[q,0],hi[q,0],lo_[q,1],hi[q,1],lo_[q,2],hi[q,2],*cen[q],int(nt[q]),m['mats'][pri[q]]['nome']);al=next((a for r,a in c.get('fixo',[]) if r(b)),None)
        if al=='solto': continue
        if al: W[i]=0;W[i,IO[al]]=1
        elif tam[q]<c.get('duro',.13): W[i]=W[i].mean(0)
    W/=W.sum(1,keepdims=True);m['W']=W;m['S']=S;return m
# ---- rotações
def rot(e,g): e=nz(e);g=math.radians(g);K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);return np.eye(3)+math.sin(g)*K+(1-math.cos(g))*K@K
def vira(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b
    if c<-.9999: return rot(np.cross(a,[1,0,0]) if abs(a[0])<.9 else [0,1,0],180)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def base(d,n): d=nz(d);n=nz(np.asarray(n)-d*(np.asarray(n)@d));return np.stack([d,n,np.cross(d,n)],1)
def quat(R):
    w=math.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2;x=math.copysign(math.sqrt(max(0,1+R[0,0]-R[1,1]-R[2,2]))/2,R[2,1]-R[1,2]);y=math.copysign(math.sqrt(max(0,1-R[0,0]+R[1,1]-R[2,2]))/2,R[0,2]-R[2,0]);z=math.copysign(math.sqrt(max(0,1-R[0,0]-R[1,1]+R[2,2]))/2,R[1,0]-R[0,1]);return nz([w,x,y,z])
def qm(a,b): w,x,y,z=np.moveaxis(a,-1,0);W,X,Y,Z=np.moveaxis(b,-1,0);return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def pele(V,N,W,R,t):
    """quatérnio duplo: junta dobrada não murcha"""
    nb=len(R);q=np.array([quat(r) for r in R]);
    for i in range(nb):
        if q[i]@q[0]<0: q[i]*=-1
    dq=.5*qm(np.c_[np.zeros(nb),t],q);ref=q[W.argmax(1)];sg=np.sign(ref@q.T);sg[sg==0]=1;w=W*sg;a=w@q;b=w@dq;l=np.linalg.norm(a,axis=1,keepdims=True);a/=l;b/=l
    u=a[:,1:];s=a[:,:1];gira=lambda x:x+2*np.cross(u,np.cross(u,x)+s*x);tr=2*(s*b[:,1:]-b[:,:1]*u+np.cross(u,b[:,1:]));return gira(V)+tr,gira(N)
def dois(o,alvo,l1,l2,polo):
    d=alvo-o;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.995);e=d/L;a=(l1*l1+L2*L2-l2*l2)/(2*L2);h=math.sqrt(max(0,l1*l1-a*a));p=nz(np.asarray(polo)-e*(np.asarray(polo)@e));co=o+e*a+p*h;return co,o+e*L2
MESA,ASSENTO=.7605,.445
def senta(m,c):
    """devolve tudo em metro, no lugar da cadeira: +z pra mesa, chão no zero"""
    J=c['J'];S=m['S'];e=c['esc'];sz=c.get('sz',1.);sx=c.get('sx',1.);E_=np.array([e*sx,e,e*sz]);V=m['V'].copy()
    if 'molda' in c: V=c['molda'](V.copy(),m)
    if 'costas' in c: z0,f=c['costas'];V[:,2]=np.where(V[:,2]<z0,z0+(V[:,2]-z0)*f,V[:,2])
    if 'perna' in c:
        for l in 'ED':
            w=(m['W'][:,IO['coxa'+l]]+m['W'][:,IO['canela'+l]]+m['W'][:,IO['pe'+l]])[:,None];a=S['coxa'+l][0];V=V+w*(a+(V-a)*c['perna']-V)
            S=dict(S);S.update({k+l:[a+(x-a)*c['perna'] for x in S[k+l]] for k in('coxa','canela','pe')})
    q0=S['quadril'][0];V=(V-q0)*E_;Sg={k:[(a-q0)*E_,(b-q0)*E_] for k,(a,b) in S.items()};N=m['N']/E_;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);W=m['W']
    H=np.array([0,ASSENTO+.10,c.get('z',-.10)]);po=c.get('pose',{});X=np.array([1.,0,0]);mao=[np.array(po.get('maoE',po.get('mao',[.17,MESA+.04,.35])),float),np.array(po.get('maoD',np.array(po.get('mao',[.17,MESA+.04,.35]))*[-1,1,1]),float)]
    def monta():
        R=[np.eye(3)]*len(OS);t=[np.zeros(3)]*len(OS)
        def poe(n,r,junta,lugar): i=IO[n];R[i]=r;t[i]=lugar-r@junta
        rq=rot(X,po.get('quadril',0));poe('quadril',rq,np.zeros(3),H);at=lambda n,p:R[IO[n]]@p+t[IO[n]]
        rp=rot(X,po.get('peito',0))@rq;pj=Sg['peito'][0];poe('peito',rp,pj,at('quadril',pj));nj=Sg['cabeca'][0];rc=rot([0,1,0],po.get('vira',0))@rot(X,po.get('cabeca',0));poe('cabeca',rc,nj+np.array(po.get('recua',[0,0,0]))*0,at('peito',nj)+np.array(po.get('recua',[0,0,0])))
        for s,l,al in((1,'E',mao[0]),(-1,'D',mao[1])):
            o,co=Sg['braco'+l];pu,ma=Sg['mao'+l];O=at('peito',o)+np.array(po.get('ombro',[0,0,0]))*[s,1,1];l1,l2=np.linalg.norm(co-o),np.linalg.norm(pu-co);C,Pn=dois(O,al,l1,l2,np.array(po.get('polo',[.75,-.55,-.35]))*[s,1,1])
            pal=np.array(c.get('palma',[0,-1,0]))*[s,1,1];dm=np.array(po.get('dedo',[-.32,-.10,1.]))*[s,1,1];rm=base(dm,po.get('palmaAlvo',[0,-1,0]))@base(ma-pu,pal).T
            # torção da mão dividida com o antebraço
            r1=vira(co-o,C-O);r1=vira(rp@(co-o),C-O)@rp;r2=vira(r1@(pu-co),Pn-C)@r1;ax=nz(Pn-C);rel=rm@r2.T;v=np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]]);tw=2*math.atan2((quat(rel)[1:]@ax),quat(rel)[0]);tw=(tw+math.pi)%(2*math.pi)-math.pi;r2=rot(ax,math.degrees(tw)*.55)@r2
            poe('braco'+l,r1,o,O);poe('ante'+l,r2,co,C);poe('mao'+l,rm,pu,Pn)
        if 'coxa' in J:
            for s,l in((1,'E'),(-1,'D')):
                a,b=Sg['coxa'+l];tn,pe=Sg['pe'+l];A=at('quadril',a);dc=nz(np.array(po.get('coxa',[.22,-.06,1.]))*[s,1,1]);dk=nz(np.array(po.get('canela',[.02,-1,-.10]))*[s,1,1]);rc_=vira(b-a,dc);poe('coxa'+l,rc_,a,A);K=A+rc_@(b-a);rk=vira(rc_@(tn-b),dk)@rc_;poe('canela'+l,rk,b,K);T_=K+rk@(tn-b);rt=vira(rk@(pe-tn),nz(np.array(po.get('pe',[.12,-.25,1]))*[s,1,1]))@rk;poe('pe'+l,rt,tn,T_)
        if 'rabo' in J: a,b=Sg['rabo'];r=vira(b-a,po.get('rabo',[1,.6,.3]));r=rot(po.get('rabo',[1,.6,.3]),po.get('rabogira',0))@r;poe('rabo',r,a,at('quadril',a)+np.array(po.get('rabopos',[0,0,0])))
        return np.array(R),np.array(t)
    for it in range(6):
        R,t=monta();P,Nn=pele(V,N,W,R,t)
        b=((W[:,IO['coxaE']]+W[:,IO['coxaD']]>.5) if 'coxa' in J else (W[:,IO['quadril']]>.5))&(np.abs(P[:,0])<.21)&(P[:,2]<.24)
        if b.sum()>20: H[1]+=(ASSENTO+c.get('alto',0)-np.percentile(P[b,1],c.get('pct',6.)))
        for k,l in((0,'E'),(1,'D')):
            i=(W[:,IO['mao'+l]]>.5)&(P[:,2]>.235)
            if i.sum()>4: mao[k][1]+=np.clip(MESA+.0015-np.percentile(P[i,1],.6),-.06,.06)
    m2=dict(m);m2['V']=P;m2['N']=Nn;m2['R'],m2['t']=R,t;m2['Sg']=Sg;m2['junta']={k:R[IO[k]]@Sg[k][0]+t[IO[k]] for k in Sg};m2['ponta']={k:R[IO[k]]@Sg[k][1]+t[IO[k]] for k in Sg};return m2
def confere(m):
    V,W=m['V'],m['W'];dentro=(V[:,1]<MESA-.004)&(V[:,1]>.69)&(V[:,2]>.245);tr=(V[:,2]<-.285)&(V[:,1]>.57)&(V[:,1]<1.2)&(np.abs(V[:,0])<.25);return dict(mesa=int(dentro.sum()),encosto=int(tr.sum()),x=V[:,0][V[:,1]>.5].round(2).min().tolist(),X=V[:,0][V[:,1]>.5].max().round(2).tolist(),topo=V[:,1].max().round(2).tolist(),z=V[:,2].min().round(2).tolist(),Z=V[:,2].max().round(2).tolist(),quadril=m['junta']['quadril'].round(2).tolist(),ombro=m['junta']['bracoE'].round(2).tolist(),mao=m['junta']['maoE'].round(2).tolist())
