# abre um GLB e devolve tudo no espaco do mundo: vertices, faces, uv, material por face, figuras
import json,struct,io,numpy as np
from PIL import Image
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def q2m(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Glb:
    def __init__(s,f):
        d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];s.j=json.loads(d[20:20+n]);s.b=d[28+n:] if len(d)>20+n else b'';s.cache={}
        N=s.j.get('nodes',[]);s.pai=[-1]*len(N)
        for i,x in enumerate(N):
            for c in x.get('children',[]): s.pai[c]=i
        s.M=[None]*len(N)
        for i in range(len(N)): s.mundo(i)
    def mundo(s,i):
        if s.M[i] is None:
            x=s.j['nodes'][i]
            if 'matrix' in x: m=np.array(x['matrix'],float).reshape(4,4).T
            else:
                m=np.eye(4);m[:3,:3]=q2m(x.get('rotation',[0,0,0,1]))*np.array(x.get('scale',[1,1,1]),float);m[:3,3]=x.get('translation',[0,0,0])
            s.M[i]=m if s.pai[i]<0 else s.mundo(s.pai[i])@m
        return s.M[i]
    def ac(s,i):
        if i in s.cache: return s.cache[i]
        a=s.j['accessors'][i];t=CT[a['componentType']];c=NC[a['type']];v=s.j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0);sz=np.dtype(t).itemsize*c;n=a['count']
        if st and st!=sz: r=np.frombuffer(s.b,np.uint8,count=(n-1)*st+sz,offset=o);r=np.lib.stride_tricks.as_strided(r,(n,sz),(st,1)).copy().view(t).reshape(n,c)
        else: r=np.frombuffer(s.b,t,count=n*c,offset=o).reshape(n,c)
        if a.get('normalized') and t!=np.float32: r=r.astype(float)/np.iinfo(t).max
        s.cache[i]=r;return r
    def fig(s,ti):
        if ti is None: return None
        t=s.j['textures'][ti];im=s.j['images'][t['source']];k=('im',t['source'])
        if k not in s.cache:
            v=s.j['bufferViews'][im['bufferView']];s.cache[k]=np.asarray(Image.open(io.BytesIO(s.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGBA'))
        return s.cache[k]
    def junta(s,fora=()):
        """tudo num corpo so. fora: pedacos de nome de malha pra deixar de fora"""
        V=[];N=[];U=[];F=[];K=[];P=[];C=[];nomes=[];o=0;mats=[]
        for m in s.j.get('materials',[]):
            p=m.get('pbrMetallicRoughness',{});e=m.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness')
            bt=(e or {}).get('diffuseTexture') if e else p.get('baseColorTexture');f=(e or {}).get('diffuseFactor') if e else p.get('baseColorFactor')
            mats.append(dict(nome=m.get('name',''),cor=s.fig(bt['index']) if bt else None,f=np.array(f or [1,1,1,1],float),alfa=m.get('alphaMode','OPAQUE'),corte=m.get('alphaCutoff',.5),nr=s.fig(m['normalTexture']['index']) if 'normalTexture' in m else None,em=s.fig(m['emissiveTexture']['index']) if 'emissiveTexture' in m else None,fe=np.array(m.get('emissiveFactor',[0,0,0]),float),set=(bt or {}).get('texCoord',0),metal=p.get('metallicFactor',1.)))
        mats.append(dict(nome='?',cor=None,f=np.array([.8,.8,.8,1.]),alfa='OPAQUE',corte=.5,nr=None,em=None,fe=np.zeros(3),set=0,metal=0.))
        for i,x in enumerate(s.j.get('nodes',[])):
            if 'mesh' not in x: continue
            me=s.j['meshes'][x['mesh']];M=s.M[i];sk=s.j['skins'][x['skin']] if 'skin' in x else None
            for k,p in enumerate(me['primitives']):
                if p.get('mode',4)!=4: continue
                a=p['attributes'];v=s.ac(a['POSITION']).astype(float);n=s.ac(a['NORMAL']).astype(float) if 'NORMAL' in a else np.zeros_like(v);mt=p.get('material',len(mats)-1)
                if sk and 'JOINTS_0' in a:
                    I=s.ac(sk['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1);J=np.array([s.M[q] for q in sk['joints']])@I;j=s.ac(a['JOINTS_0']).astype(int);w=s.ac(a['WEIGHTS_0']).astype(float);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);B=np.einsum('nk,nkij->nij',w,J[j])
                else: B=np.repeat(M[None],len(v),0)
                v=np.einsum('nij,nj->ni',B[:,:3],np.c_[v,np.ones(len(v))]);R=B[:,:3,:3];det=np.linalg.det(R[0]);n=np.einsum('nij,nj->ni',R,n);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
                f=(s.ac(p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(v)).reshape(-1,3))
                if det<0: f=f[:,::-1]
                u=s.ac(a.get(f"TEXCOORD_{mats[mt]['set']}",a.get('TEXCOORD_0'))).astype(float) if 'TEXCOORD_0' in a else np.zeros((len(v),2));c=s.ac(a['COLOR_0']).astype(float)[:,:3] if 'COLOR_0' in a else np.ones((len(v),3))
                if c.max()>1.5: c=c/c.max()
                nome=f"{x.get('name','')}|{me.get('name','')}|{mats[mt]['nome']}|{i}.{k}"
                if any(q in nome for q in fora): continue
                V.append(v);N.append(n);U.append(u);C.append(c);F.append(f+o);K.append(np.full(len(f),mt));P.append(np.full(len(f),len(nomes)));nomes.append(nome);o+=len(v)
        return dict(V=np.concatenate(V),N=np.concatenate(N),U=np.concatenate(U),C=np.concatenate(C),F=np.concatenate(F),K=np.concatenate(K),P=np.concatenate(P),nomes=nomes,mats=mats)
def amostra(m,tri,ba,bb):
    """cor (linear, 0..1), alfa e brilho proprio nas faces tri com baricentricas"""
    F=m['F'][tri];w=np.stack([1-ba-bb,ba,bb],1);u=(m['U'][F]*w[...,None]).sum(1);vc=(m['C'][F]*w[...,None]).sum(1);k=m['K'][tri];cor=np.zeros((len(tri),4));em=np.zeros((len(tri),3))
    for i in np.unique(k):
        q=k==i;mt=m['mats'][i];c=np.ones((q.sum(),4))
        if mt['cor'] is not None: c=pega(mt['cor'],u[q]);c[:,:3]=s2l(c[:,:3])
        cor[q]=c*mt['f']
        if mt['em'] is not None: em[q]=s2l(pega(mt['em'],u[q])[:,:3])*mt['fe']
        else: em[q]=mt['fe']
    cor[:,:3]*=vc;return cor,em
def pega(im,u):
    h,w=im.shape[:2];x=(u[:,0]%1)*w-.5;y=(u[:,1]%1)*h-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[:,None];fy=(y-y0)[:,None];g=lambda a,b:im[b%h,a%w].astype(float)/255
    return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
s2l=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
