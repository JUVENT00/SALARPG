# fotografa o bicho sentado na cadeira, com a mesa na frente (raio a raio, luz de vela)
import sys; sys.path.insert(0,'/home/claude/bichos')
from ve import *
K=np.load('/home/claude/mesa/build/cadeiras.npz');import fast_simplification as fs
_cv,_cf=fs.simplify(K['v0'].astype(np.float32),K['f0'].astype(np.int32),target_count=9000,agg=5);_cv=_cv*.01
_tv,_tf=fs.simplify(K['vm'].astype(np.float32),K['fm'].astype(np.int32),target_count=12000,agg=5);_tv=_tv*.01
def caixa(a,b): a,b=np.array(a,float),np.array(b,float);V=np.array([[x,y,z] for x in(0,1) for y in(0,1) for z in(0,1)])*(b-a)+a;return V,np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
MT=caixa([-.62,.688,.24],[.62,.76,1.48])
def luzes(P,n,L,rt,ao):
    c=np.zeros((len(P),3))
    for p,cor,f in L:
        d=p-P;r=np.linalg.norm(d,axis=1,keepdims=True);d/=r;g=np.clip((n*d).sum(1)*.9+.1,0,1);i=np.where(g>0)[0];oc=np.zeros(len(P),bool);oc[i]=rt.intersects_any(P[i]+n[i]*.004,d[i]);c+=(g*np.where(oc,.0,1))[:,None]*np.array(cor)*f/np.maximum(r,.15)**2
    return c
def foto(m,cam,alvo,fov=34,W=430,H=430,cad=True,mesa=True,trono=False,luz=None,grade=False):
    Vs=[m['V']];Fs=[m['F']];o=len(m['V']);nb=len(m['F']);ex=[]
    if cad: v,f=(_tv,_tf) if trono else (_cv,_cf);Vs.append(v);Fs.append(f+o);o+=len(v);ex.append((len(f),[.16,.085,.042]))
    if mesa: v,f=MT;Vs.append(v);Fs.append(f+o);o+=len(v);ex.append((len(f),[.30,.18,.085]))
    V=np.concatenate(Vs);F=np.concatenate(Fs);rt=RayMeshIntersector(trimesh.Trimesh(V,F,process=False));cam,alvo=np.array(cam,float),np.array(alvo,float);fz=(alvo-cam);fz/=np.linalg.norm(fz);r=np.cross(fz,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,fz);t=np.tan(np.radians(fov)/2);X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);d=(fz+X.ravel()[:,None]*t*W/H*r+Y.ravel()[:,None]*t*u);d/=np.linalg.norm(d,axis=1,keepdims=True);O=np.tile(cam,(len(d),1));img=np.full((W*H,3),.018);viv=np.arange(W*H)
    cf=np.concatenate([np.zeros((nb,3))]+[np.tile(c,(n,1)) for n,c in ex])
    for _ in range(5):
        tr,ry=rt.intersects_id(O[viv],d[viv],multiple_hits=False,return_locations=False)[:2]
        if len(tr)==0: break
        idx=viv[ry];P=V[F[tr]];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);q=((P[:,0]-O[idx])*n).sum(1)/np.where(abs((d[idx]*n).sum(1))<1e-9,1e-9,(d[idx]*n).sum(1));h=O[idx]+d[idx]*q[:,None];b=np.clip(np.nan_to_num(trimesh.triangles.points_to_barycentric(P,h),nan=.33),0,1);bi=tr<nb;cor=cf[tr].copy();em=np.zeros((len(tr),3));ok=np.ones(len(tr),bool)
        if bi.any():
            c,e=amostra(m,tr[bi],b[bi,1],b[bi,2]);cor[bi]=c[:,:3];em[bi]=e;ok[bi]=(c[:,3]>.4)|np.array([m['mats'][k]['alfa']=='OPAQUE' for k in m['K'][tr[bi]]]);ns=(m['N'][F[tr[bi]]]*b[bi][...,None]).sum(1);ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-9);ns*=np.sign((ns*n[bi]).sum(1,keepdims=True)+1e-9);n[bi]=ns
        n*=-np.sign((n*d[idx]).sum(1,keepdims=True)+1e-12);L=luz or [(np.array([.43,1.07,.62]),[1,.66,.34],.30),(np.array([-.9,1.5,1.0]),[1,.60,.32],.55),(np.array([.9,1.9,.9]),[.55,.68,1.],.30)];l=luzes(h[ok],n[ok],L,rt,0)+.10+.07*n[ok][:,1:2];img[idx[ok]]=l2s(np.clip(1-np.exp(-(cor[ok]*l*2.1+em[ok]*.8)*1.25),0,1));O[idx[~ok]]=h[~ok]+d[idx[~ok]]*1e-4;viv=idx[~ok]
        if len(viv)==0: break
    return Image.fromarray((img.reshape(H,W,3)*255).astype(np.uint8))
VS=dict(frente=([0,1.22,1.72],[0,.98,0],36),lado=([1.9,1.05,.05],[0,.78,.05],36),quina=([1.15,1.35,1.25],[0,.95,0],38),cima=([0,2.5,.25],[0,.8,.13],36))
def prancha(ms,arq,vistas=('frente','quina','lado'),W=430,**k):
    S=Image.new('RGB',(W*len(vistas),W*len(ms)))
    for j,(n,m) in enumerate(ms):
        for i,v in enumerate(vistas): c,a,f=VS[v];S.paste(foto(m,c,a,f,W,W,trono=(n=='mestre'),**k),(i*W,j*W));ImageDraw.Draw(S).text((5,j*W+4),n,fill='yellow')
    S.save(arq,quality=88)
