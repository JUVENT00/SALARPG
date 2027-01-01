# A sala inteira (m). +Y cima. Mesa ao longo de Z, mestre em -Z na frente da lareira.
import sys
from caminhos import MESA,REPO
import numpy as np, math, pickle, trimesh, glob
from PIL import Image
from sdf import *
from pelo import nrm, normais, fb
import fast_simplification as fs
from scipy.ndimage import gaussian_filter, map_coordinates
rng=np.random.default_rng(77)
s2l=lambda c: np.where(np.asarray(c)/255.<=.04045,np.asarray(c)/255./12.92,((np.asarray(c)/255.+.055)/1.055)**2.4)
CARV,CAD,VIG,PIS,REB,PED,CAS,MET,CER,FOL,LIV,PER,JAR,LAT,CST,TIG=range(16)
MX,MZ,MY=.62,2.20,.76           # meia largura, meio comprimento, altura do tampo
SX,SZ0,SZ1,SY=3.0,-4.3,3.7,3.0
ZC=[-1.52,-.76,0.,.76,1.52]; XC=MX+.24
PART=[];PLANO=[]
def add(P,N,U,F,cam,cor=(.25,.25,.25),brasa=0.,grupo='x'):
    P=np.asarray(P,float);k=len(P);PART.append(dict(P=P,N=nrm(np.asarray(N,float)),U=np.asarray(U,float),F=np.asarray(F,int),L=np.full(k,cam),C=np.broadcast_to(np.asarray(cor,float),(k,3)).copy(),B=np.broadcast_to(brasa,(k,)).astype(float).copy(),g=grupo))
def simp(v,f,alvo,agg=5.):
    a,b=v.astype(np.float32),f.astype(np.int32)
    for _ in range(9):
        if len(b)<=alvo*1.04: break
        a,b=fs.simplify(a,b,target_count=int(alvo),agg=agg)
    return a.astype(float),b
def grade(nu,nv,fecha=False):
    I,J=np.meshgrid(np.arange(nu-1),np.arange(nv-1));o=(J*nu+I).ravel();return np.concatenate([np.stack([o,o+1,o+nu+1],1),np.stack([o,o+nu+1,o+nu],1)])
def orienta(P,F,N):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);return F if (fn*N[F[:,0]]).sum()>0 else F[:,::-1]
def caixa_uv(V,F,Nv,esc,veio='y',it=6):
    """projeta cada triangulo no eixo mais de frente; corta nas emendas. veio: eixo do mundo que segue o comprimento da madeira"""
    fn=nrm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]));S=fn.copy()
    for _ in range(it):
        v=np.zeros_like(V)
        for k in range(3): np.add.at(v,F[:,k],S)
        S=nrm(v[F].mean(1))
    ax=np.abs(S).argmax(1);key=F.astype(np.int64)*3+ax[:,None];u,inv=np.unique(key.ravel(),return_inverse=True);vi=u//3;a=u%3;P=V[vi];N=Nv[vi];F2=inv.reshape(-1,3)
    X,Y,Z=P.T;U=np.zeros((len(P),2))
    for k in range(3):
        m=a==k
        if k==0: q=(Z,Y) if veio in 'yx' else (Y,Z)
        elif k==1: q=(X,Z) if veio in 'yz' else (Z,X)
        else: q=(X,Y) if veio in 'yz' else (Y,X)
        U[m]=np.stack([q[0][m],q[1][m]],1)
    return P,N,U/esc+np.array([.13,.37])*a[:,None],F2
# ---------------- peças que se repetem
def viga(p0,p1,w,h,cam=VIG,cor=(.25,.22,.20),esc=2.0,up=(0,1,0),seed=0,nv=None,tosco=.012,grupo='viga'):
    p0,p1=np.array(p0,float),np.array(p1,float);L=np.linalg.norm(p1-p0);t=(p1-p0)/L;up=np.array(up,float);b=nrm(np.cross(t,up));u=np.cross(b,t);nv=nv or max(4,int(L/.19));nu=15
    a=np.linspace(0,2*np.pi,nu);e=.30;cx=np.sign(np.cos(a))*np.abs(np.cos(a))**e;cy=np.sign(np.sin(a))*np.abs(np.sin(a))**e
    s=np.linspace(0,1,nv);P=p0+t*(s*L)[:,None,None].repeat(nu,1).reshape(nv,nu,1)+b*(cx*w/2)[None,:,None]+u*(cy*h/2)[None,:,None]
    Q=P.reshape(-1,3);r=nrm(np.repeat(0,len(Q))[:,None]+(b*(cx)[None,:,None]+u*(cy)[None,:,None]).repeat(nv,0).reshape(-1,3))
    d=tosco*(fb(Q*2.2+seed,40)*1.4+fb(Q*7.+seed,41)*.5)-.004*np.abs(np.sin(s.repeat(nu)*L*17+fb(Q*3,42)*4));Q=Q+r*d[:,None];F=grade(nu,nv);N=normais(Q,F);N=N.reshape(nv,nu,3);N[:,0]=N[:,-1]=nrm(N[:,0]+N[:,-1]);N=N.reshape(-1,3);F=orienta(Q,F,r)
    if (N*r).sum()<0: N=-N
    per=np.r_[0,np.cumsum(np.hypot(np.diff(cx)*w/2,np.diff(cy)*h/2))];U=np.stack([np.tile(per,nv)/esc+seed*.173,np.repeat(s*L,nu)/esc+seed*.31],1)
    c=np.array(cor)*(1+.5*fb(Q*1.3+seed,43))[:,None];add(Q,N,U,F,cam,np.clip(c,0,1),grupo=grupo)
    for q,sg in ((0,-1),(nv-1,1)):   # topos
        ring=Q[q*nu:(q+1)*nu-1];c_=ring.mean(0);V=np.concatenate([[c_+t*sg*.004],ring]);n=len(ring);Ft=np.array([(0,1+i,1+(i+1)%n) for i in range(n)]);Nn=np.tile(t*sg,(n+1,1));add(V,Nn,np.stack([(V-c_)@b,(V-c_)@u],1)/esc*.3+.2,orienta(V,Ft,Nn),cam,np.array(cor)*.8,grupo=grupo)
def pedra(c,ex,R=None,seed=0,cor=(.20,.17,.145),esc=1.8,n=9,g='lareira'):
    """pedra solta: cubo arredondado com ruido"""
    k=np.linspace(-1,1,n);A,B=np.meshgrid(k,k);f=grade(n,n);V=[];F=[];o=0
    for ax in range(3):
        for s in (1,-1):
            q=np.zeros((n*n,3));q[:,ax]=s;q[:,(ax+1)%3]=A.ravel();q[:,(ax+2)%3]=B.ravel();V.append(q);F.append(f+o);o+=n*n
    V=np.concatenate(V);F=np.concatenate(F);u,i=np.unique(np.round(V,5),axis=0,return_inverse=True);V=u;F=i.reshape(-1)[F]
    r=(np.abs(V)**6).sum(1)**(1/6);d=V/r[:,None];P=d*np.array(ex);P=P*(1+.10*fb(d*1.6+seed*3.1,50)+.05*fb(d*4+seed,51))[:,None]
    if R is not None: P=P@np.array(R).T
    nn=nrm(d/np.array(ex));nn=nn if R is None else nn@np.array(R).T;F=orienta(P,F,nn);N=normais(P,F);P=P+np.array(c);a,b,U,F2=caixa_uv(P,F,N,esc);co=np.array(cor)*rng.uniform(.75,1.25)*(1+.5*fb(a*6,52))[:,None];add(a,b,U+seed*.37,F2,PED,np.clip(co,0,1),grupo=g)
def giro(perfil,c,cam,cor,seg=24,esc=1.,g='obj',R=None,uvn=None,ruido=0.):
    """torneado"""
    p=np.array(perfil,float);a=np.linspace(0,2*np.pi,seg+1);V=np.stack([p[:,0:1]*np.cos(a),np.repeat(p[:,1:2],seg+1,1),p[:,0:1]*np.sin(a)],-1).reshape(-1,3)
    if ruido: V[:,[0,2]]*=(1+ruido*fb(V*40+np.array(c)*9,60))[:,None]
    F=grade(seg+1,len(p));N=normais(V,F);N=N.reshape(len(p),seg+1,3);N[:,0]=N[:,-1]=nrm(N[:,0]+N[:,-1]);N=N.reshape(-1,3);r=V*[1,0,1]
    if (N*r).sum()<0: F=F[:,::-1];N=-N
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];U=np.stack([np.tile(a/6.2832*p[:,0].max()*6.28,len(p)),np.repeat(l,seg+1)],1)/esc
    if R is not None: V=V@np.array(R).T;N=N@np.array(R).T
    add(V+np.array(c),N,U,F,cam,cor,grupo=g)
def gltf(pasta,nomes=None):
    s=trimesh.load(glob.glob(MESA+f'/tex/modelos/{pasta}/*.gltf')[0],process=False);return {k:m for k,m in s.geometry.items() if nomes is None or any(k==n or k.startswith(n) for n in nomes)}
_cache={}
def _reduz(V,F,U,alvo,plano=None):
    import bpy
    me=bpy.data.meshes.new('p');me.from_pydata(V.tolist(),[],F.tolist());l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',U[F].astype(np.float32).ravel());ob=bpy.data.objects.new('p',me);bpy.context.scene.collection.objects.link(ob)
    w=ob.modifiers.new('w','WELD');w.merge_threshold=1e-5
    if plano: d=ob.modifiers.new('d','DECIMATE');d.decimate_type='DISSOLVE';d.angle_limit=math.radians(plano);d.delimit={'UV'}
    t=ob.modifiers.new('t','TRIANGULATE');dg=bpy.context.evaluated_depsgraph_get();n=len(ob.evaluated_get(dg).to_mesh().polygons);ob.evaluated_get(dg).to_mesh_clear()
    if n>alvo: d=ob.modifiers.new('c','DECIMATE');d.ratio=alvo/n;d.use_collapse_triangulate=True
    t=ob.modifiers.new('t2','TRIANGULATE');dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);q=e.to_mesh();q.calc_loop_triangles();nv=len(q.vertices);P=np.empty(nv*3,np.float32);q.vertices.foreach_get('co',P);P=P.reshape(-1,3).astype(float);nt=len(q.loop_triangles);T=np.empty(nt*3,np.int32);q.loop_triangles.foreach_get('loops',T);VI=np.empty(len(q.loops),np.int32);q.loops.foreach_get('vertex_index',VI);uv=np.empty(len(q.loops)*2,np.float32);q.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2).astype(float);e.to_mesh_clear();bpy.data.objects.remove(ob);bpy.data.meshes.remove(me)
    return P,VI[T].reshape(-1,3),uv[T].reshape(-1,3,2)
def peca(m,M,cam,alvo,cor=(.25,.25,.25),g='obj',quad=None,plano=None,vinco=38):
    k_=(id(m),alvo,plano)
    if k_ not in _cache:
        V=np.asarray(m.vertices,float);F=np.asarray(m.faces);U=np.asarray(m.visual.uv,float);P,F2,uv=_reduz(V,F,U,alvo,plano)
        # normal por canto: junta faces vizinhas ate o angulo do vinco
        fn=np.cross(P[F2[:,1]]-P[F2[:,0]],P[F2[:,2]]-P[F2[:,0]]);ar=np.linalg.norm(fn,axis=1,keepdims=True);fu=fn/np.maximum(ar,1e-15);viz=[[] for _ in range(len(P))]
        for i,t in enumerate(F2):
            for v in t: viz[v].append(i)
        cn=np.empty((len(F2),3,3));lim=math.cos(math.radians(vinco))
        for i,t in enumerate(F2):
            for j,v in enumerate(t): q=np.array(viz[v]);q=q[(fu[q]@fu[i])>lim];cn[i,j]=fn[q].sum(0)
        cn=nrm(cn);X=np.c_[P[F2].reshape(-1,3),cn.reshape(-1,3),uv.reshape(-1,2)];key=np.round(X*np.r_[1e5,1e5,1e5,60,60,60,4000,4000]).astype(np.int64);_,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);_cache[k_]=(X[i,:3],X[i,3:6],X[i,6:],inv.reshape(-1,3))
    V,N,U,F=_cache[k_];M=np.array(M,float);P=V@M[:3,:3].T+M[:3,3];Nn=nrm(N@np.linalg.inv(M[:3,:3]));W=np.stack([U[:,0],1-U[:,1]],1);W=W if quad is None else np.clip(W,.004,.996)*.5+np.array(quad);add(P,Nn,W,F,cam,cor,grupo=g)
def TRS(t,ry=0.,s=1.,rx=0.,rz=0.):
    c,k=math.cos(ry),math.sin(ry);A=np.array([[c,0,k],[0,1,0],[-k,0,c]]);c,k=math.cos(rx),math.sin(rx);B=np.array([[1,0,0],[0,c,-k],[0,k,c]]);c,k=math.cos(rz),math.sin(rz);C=np.array([[c,-k,0],[k,c,0],[0,0,1]]);M=np.eye(4);M[:3,:3]=A@B@C*s;M[:3,3]=t;return M
def tubo(p,r,lad,cam,cor,esc=.8,g='broto',brasa=0.):
    p=np.asarray(p,float);r=np.broadcast_to(np.asarray(r,float),(len(p),));t=nrm(np.gradient(p,axis=0));n=np.cross(t[0],[0,0,1.] if abs(t[0][2])<.9 else [1.,0,0]);n/=np.linalg.norm(n);Ns=[n]
    for i in range(1,len(p)): n=Ns[-1]-t[i]*(Ns[-1]@t[i]);Ns.append(n/np.linalg.norm(n))
    Ns=np.array(Ns);B=np.cross(t,Ns);a=np.linspace(0,2*np.pi,lad+1);N=(np.cos(a)[None,:,None]*Ns[:,None]+np.sin(a)[None,:,None]*B[:,None]).reshape(-1,3);V=(p[:,None]+N.reshape(len(p),lad+1,3)*r[:,None,None]).reshape(-1,3)
    F=orienta(V,grade(lad+1,len(p)),N);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];U=np.stack([np.tile(a/6.28*max(r)*6.28,len(p)),np.repeat(L,lad+1)],1)/esc;add(V,N,U,F,cam,cor,brasa,grupo=g)
def folha(p,d,n,l,w,cor,g='folha'):
    """folha de verdade: curva, com nervura dobrada"""
    d=nrm(np.array(d));n=nrm(np.array(n)-d*(np.array(n)@d));b=np.cross(d,n);k=7;s=np.linspace(0,1,k);wd=np.sin(np.pi*np.clip(s*.97+.015,0,1)**.78)*w*.5;V=[];U=[]
    for i in range(k):
        c=p+d*l*s[i]-n*l*.28*s[i]**2
        for q in (-1,0,1): V.append(c+b*q*wd[i]+n*(abs(q)*wd[i]*.38));U.append((q*.5+.5,s[i]))
    V=np.array(V);F=grade(3,k);N=normais(V,F);
    if (N@n).mean()<0: F=F[:,::-1];N=-N
    add(V,N,np.array(U),F,FOL,cor,grupo=g)
def broto(p,d,tam=1.,nf=7,seed=0,g='broto'):
    r=np.random.default_rng(seed);d=nrm(np.array(d,float));P=[np.array(p,float)];K=9;L=.13*tam;e=nrm(r.normal(size=3))
    for i in range(1,K): d=nrm(d+e*.10+np.array([0,.10,0])+r.normal(0,.07,3));P.append(P[-1]+d*L/(K-1))
    P=np.array(P);tubo(P,np.linspace(.0042,.0014,K)*tam**.5,6,CAS,(.13,.12,.075),esc=.25,g=g)
    for i in range(nf):
        t=(i+1.2)/(nf+.4);q=np.array([np.interp(t,np.linspace(0,1,K),P[:,k]) for k in range(3)]);td=nrm(P[min(K-1,int(t*(K-1))+1)]-P[int(t*(K-1))]);a=i*2.4+r.uniform(-.4,.4);x=nrm(np.cross(td,[.3,.2,1.]));y=np.cross(td,x);o=x*math.cos(a)+y*math.sin(a);dd=nrm(o*.85+td*.75+[0,.12,0]);l=tam*r.uniform(.030,.050)*(1.15-.35*t)
        v=r.uniform(.8,1.25);c=np.array([.105,.205,.040])*v if r.random()>.25 else np.array([.20,.26,.055])*v
        folha(q,dd,np.array([0,1.,0])+o*-.25,l,l*.52,c,g=g)
