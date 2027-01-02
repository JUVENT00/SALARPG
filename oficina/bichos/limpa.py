import sys; sys.path.insert(0,'/home/claude/bichos')
from ve import *; from comp import *; from elenco import *
def esfera(n): i=np.arange(n)+.5;f=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;return np.stack([np.cos(t)*np.sin(f),np.cos(f),np.sin(t)*np.sin(f)],1)
def visivel(V,F,nd=72,extra=None,lim=1):
    """quais faces alguém consegue ver de fora"""
    Vv,Ff=V,F
    if extra: Vv=np.concatenate([V,extra[0]]);Ff=np.concatenate([F,extra[1]+len(V)])
    rt=RayMeshIntersector(trimesh.Trimesh(Vv,Ff,process=False));P=V[F];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15);esc=np.ptp(V,0).max();c=np.zeros(len(F),int);D=esfera(nd)
    for b in ((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
        q=(P*np.array(b)[None,:,None]).sum(1)
        for d in D: s=np.sign(n@d);s[s==0]=1;c+=~rt.intersects_any(q+n*s[:,None]*esc*2e-4,np.tile(d,(len(q),1)))
    return c>=lim
def limpo(n):
    c=E[n];gl=Glb(f"/home/claude/bichos/fonte/{c['id']}.glb");m=normal(gl.junta(),c.get('giro',0.));m["glb"]=gl;cp,k=pecas(m['V'],m['F']);fc=cp[m['F'][:,0]];lo=np.full((k,3),9.);hi=np.full((k,3),-9.);np.minimum.at(lo,cp,m['V']);np.maximum.at(hi,cp,m['V']);ce=np.stack([np.bincount(cp,m['V'][:,i],k) for i in range(3)],1)/np.bincount(cp,minlength=k)[:,None];nt=np.bincount(fc,minlength=k);pri=np.full(k,-1);pri[fc[::-1]]=m['K'][::-1];sai=np.zeros(k,bool)
    for q in range(k): sai[q]=bool(c['fora'](B(lo[q,0],hi[q,0],lo[q,1],hi[q,1],lo[q,2],hi[q,2],*ce[q],int(nt[q]),m['mats'][pri[q]]['nome'] if pri[q]>=0 else '')))
    def guarda(m,f):
        u,inv=np.unique(m['F'][f],return_inverse=True);m['F']=inv.reshape(-1,3);m['K']=m['K'][f];m['P']=m['P'][f]
        for a in 'VNUC': m[a]=m[a][u]
        return m
    gl=m["glb"];m=normal(guarda(m,~sai[fc]));m["glb"]=gl
    info=None
    if 'contas' in c: import contas;m,info=contas.tira(m,guarda)
    if 'corta' in c: m=guarda(m,~c['corta'](m['V'])[m['F']].any(1))
    if c.get('pele',True): v=visivel(m['V'],m['F'],48,lim=c.get('lim',2));m=guarda(m,v)
    if info is not None: m=contas.poe(m,info)
    m['comp']=pecas(m['V'],m['F'])[0];return m
if __name__=='__main__':
    for n in sys.argv[1:]: m=limpo(n);print(n,len(m['V']),len(m['F']),m['V'].min(0).round(3),m['V'].max(0).round(3));dupla(m,f'/home/claude/bichos/prev/{n}.jpg')
