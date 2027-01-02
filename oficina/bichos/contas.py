# O colar da tartaruga: cada bola lisa do modelo vira uma conta de madeira torneada, com gomos, anéis, furo e veio de árvore.
# conta = a peça detalhada (só pra assar textura e relevo). contaB = a casca leve que vai pro jogo
import numpy as np
from comp import *
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def ruido(P,f,sem):
    """ruido de valor em 3D"""
    q=P*f;i=np.floor(q).astype(int);u=q-i;u=u*u*(3-2*u);h=lambda a,b,c:((np.sin(a*127.1+b*311.7+c*74.7+sem*19.19)*43758.5453)%1.0);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h(i[:,0]+a,i[:,1]+b,i[:,2]+c)*np.where(a,u[:,0],1-u[:,0])*np.where(b,u[:,1],1-u[:,1])*np.where(c,u[:,2],1-u[:,2])
    return r*2-1
def tira(m,guarda,n=264):
    cp,k=pecas(m['V'],m['F']);fc=cp[m['F'][:,0]];nt=np.bincount(fc,minlength=k);q=np.where(nt==n)[0];ce=np.array([m['V'][cp==i].mean(0) for i in q]);r=np.array([np.linalg.norm(m['V'][cp==i]-m['V'][cp==i].mean(0),axis=1).mean() for i in q])
    m=guarda(m,~np.isin(fc,q));d=np.linalg.norm(ce[:,None]-ce[None],axis=-1)+np.eye(len(ce))*9;viz=np.argsort(d,1)[:,:2];ax=nrm(ce[viz[:,0]]-ce[viz[:,1]]);meio=ce.mean(0);ax*=np.sign(np.cross(ce-meio,ax)[:,1:2]+1e-9);print('  contas:',len(q),'raio',r.round(4).min(),r.round(4).max());return m,(ce,r*1.03,ax)
def base(ax,g): a=nrm(np.cross(ax,[0.,1,.01]));b=np.cross(ax,a);c,s=np.cos(g),np.sin(g);return np.stack([a*c+b*s,b*c-a*s,ax],1)
def ico(f):
    """bola de triangulos iguais"""
    import trimesh;t=trimesh.creation.icosphere(subdivisions=f);return np.asarray(t.vertices),np.asarray(t.faces)
def conta(sem,nt=110,nf=220):
    rg=np.random.default_rng(sem);t=np.linspace(0,np.pi,nt+1);f=np.linspace(0,2*np.pi,nf,endpoint=False);T,Fi=np.meshgrid(t,f,indexing='ij');D=np.stack([np.sin(T)*np.cos(Fi),np.sin(T)*np.sin(Fi),np.cos(T)],-1).reshape(-1,3);T=T.ravel();Fi=Fi.ravel();g=np.degrees(T);esp=np.minimum(g,180-g)
    sul=lambda c,l:np.exp(-((esp-c)/l)**2);gomo=ss(33,46,esp)*(1-ss(76,81,esp));on=(.5-.5*np.cos(12*Fi+sem))**1.6;R=np.ones(len(T));R-=.050*gomo*on;R-=.046*sul(30,2.0)+.030*sul(24,1.6)+.040*sul(80,1.7);R+=.012*ss(82,86,esp);R-=.30*(1-ss(3,12,esp));R+=.006*ruido(D,3.1,sem)+.0025*ruido(D,11.,sem+5)
    lasca=ss(.62,.80,ruido(D,2.3,sem+9))*ss(.1,.5,ruido(D,7.,sem+11));R-=.014*lasca;P=D*R[:,None]*[1,1,.95]
    X=[];q=lambda i,j:i*nf+j%nf
    i,j=np.meshgrid(np.arange(nt),np.arange(nf),indexing='ij');i=i.ravel();j=j.ravel();F=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1);F=F[ar>1e-9]
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P);[np.add.at(N,F[:,k],n) for k in range(3)];g_=solda(P,1e-6);Ng=np.zeros((g_.max()+1,3));np.add.at(Ng,g_,N);N=nrm(Ng[g_]);N*=np.sign((N*D).sum(1,keepdims=True)+1e-9)
    # veio: aneis de uma tora imaginaria que passa torta pela conta
    e=nrm(rg.normal(size=3));o=nrm(np.cross(e,rg.normal(size=3)))*rg.uniform(1.2,2.2);Q=P-o;s=np.linalg.norm(Q-(Q@e)[:,None]*e,axis=1);s=s+.045*ruido(P,2.2,sem+3)+.012*ruido(P*np.array([6,6,6]),1.,sem+4);an=(s*8.5)%1.;an=ss(.0,.75,an)*(1-ss(.86,1.,an));fib=ruido(P@np.stack([e*2.5,nrm(np.cross(e,[.3,.5,.8]))*34,nrm(np.cross(e,nrm(np.cross(e,[.3,.5,.8]))))*34],1),1.,sem+6)
    claro=np.array([.43,.155,.062])*rg.uniform(.86,1.12);esc=np.array([.165,.046,.018]);c=claro*(1-.62*an)[:,None]+esc*(.62*an)[:,None];c*=(1+.16*fib)[:,None];suj=np.clip(1-(R-.93)/.07,0,1)**1.4*ss(8,16,esp);c*=(1-.72*np.clip(.050*gomo*on/.05*.45+sul(30,2.4)+.8*sul(24,2.)+sul(80,2.1),0,1))[:,None];c=c*(1-.5*lasca)[:,None]+np.array([.50,.27,.12])*(.5*lasca)[:,None];c*=(.06+.94*ss(5,13,esp))[:,None];return P,N,F,np.clip(c,0,1)
def poe(m,info):
    ce,r,ax=info;ka=len(m['mats']);mt=lambda n:dict(nome=n,cor=None,f=np.ones(4),alfa='OPAQUE',corte=.5,nr=None,em=None,fe=np.zeros(3),set=0);m['mats']=list(m['mats'])+[mt('conta'),mt('contaB')];L={k:[m[k]] for k in 'VNUCFKP'};o=len(m['V']);bv,bf=ico(2)
    for i in range(len(ce)):
        B=base(ax[i],i*1.7);P,N,F,c=conta(i+1)
        for (p,n,f,co,k) in ((P,N,F,c,ka),(bv*[1,1,.95]*.992,nrm(bv/[1,1,.95]),bf,np.ones_like(bv),ka+1)):
            L['V'].append(p@B.T*r[i]+ce[i]);L['N'].append(n@B.T);L['U'].append(np.zeros((len(p),2)));L['C'].append(co);L['F'].append(f+o);L['K'].append(np.full(len(f),k));L['P'].append(np.zeros(len(f),int));o+=len(p)
    for k in L: m[k]=np.concatenate(L[k]).astype(m[k].dtype)
    return m
