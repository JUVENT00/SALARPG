# retrato ortografico de frente e de lado, com grade, pra achar as juntas
import sys; sys.path.insert(0,"/home/claude/bichos")
import sys,numpy as np,trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from PIL import Image,ImageDraw
from glb import *
def normal(m,giro=0.):
    """em pe, pe no zero, altura 1, olhando pra +z"""
    V=m['V'];c,s=np.cos(np.radians(giro)),np.sin(np.radians(giro));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);V=V@R.T;m['N']=m['N']@R.T;a,b=V.min(0),V.max(0);m['esc']=1/(b[1]-a[1]);m['V']=(V-[(a[0]+b[0])/2,a[1],(a[2]+b[2])/2])*m['esc'];return m
def retrato(m,eixo=2,sinal=1,H=760,cx=(-.62,.62),cy=(-.04,1.04),passo=.05,ss=1):
    V=m['V'];tm=trimesh.Trimesh(V,m['F'],process=False);rt=RayMeshIntersector(tm);W=int(H*(cx[1]-cx[0])/(cy[1]-cy[0]))
    X,Y=np.meshgrid(np.linspace(cx[0],cx[1],W),np.linspace(cy[1],cy[0],H));o=np.zeros((W*H,3));d=np.zeros((W*H,3))
    if eixo==2: o[:,0]=X.ravel()*sinal;o[:,2]=9*sinal;d[:,2]=-sinal
    else: o[:,2]=-X.ravel()*sinal;o[:,0]=9*sinal;d[:,0]=-sinal       # lado: visto de +x, frente (+z) pra esquerda
    o[:,1]=Y.ravel();img=np.full((W*H,3),.16);viv=np.arange(W*H)
    for _ in range(6):
        t,r=rt.intersects_id(o[viv],d[viv],multiple_hits=False,return_locations=False)[:2]
        if len(t)==0: break
        idx=viv[r];P=V[m['F'][t]];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);q=(( P[:,0]-o[idx])*n).sum(1)/np.where(abs((d[idx]*n).sum(1))<1e-9,1e-9,(d[idx]*n).sum(1));h=o[idx]+d[idx]*q[:,None]
        b=trimesh.triangles.points_to_barycentric(P,h);b=np.clip(np.nan_to_num(b,nan=.33),0,1);c,e=amostra(m,t,b[:,1],b[:,2]);ok=(c[:,3]>.4)|np.array([m['mats'][k]['alfa']=='OPAQUE' for k in m['K'][t]])
        fr=np.abs((n*d[idx]).sum(1));L=np.array([.35,.75,.55*sinal if eixo==2 else .2]);l=.45+.75*np.abs((n*L).sum(1));img[idx[ok]]=l2s(np.clip(c[ok,:3]*l[ok,None]*1.25+e[ok]*.5,0,1));o[idx[~ok]]=h[~ok]+d[idx[~ok]]*1e-4;viv=idx[~ok]
        if len(viv)==0: break
    im=Image.fromarray((img.reshape(H,W,3)*255).astype(np.uint8));D=ImageDraw.Draw(im,'RGBA')
    for v in np.arange(np.ceil(cx[0]/passo)*passo,cx[1],passo):
        x=(v-cx[0])/(cx[1]-cx[0])*W;g=abs(round(v/.1)*.1-v)<1e-6;D.line([(x,0),(x,H)],fill=(255,255,255,70 if g else 26))
        if g: D.text((x+1,H-11),f'{v:.1f}' if eixo==2 else f'{-v:.1f}',fill=(255,255,0,255))
    for v in np.arange(np.ceil(cy[0]/passo)*passo,cy[1],passo):
        y=(cy[1]-v)/(cy[1]-cy[0])*H;g=abs(round(v/.1)*.1-v)<1e-6;D.line([(0,y),(W,y)],fill=(255,255,255,70 if g else 26))
        if g: D.text((2,y-11),f'{v:.1f}',fill=(255,255,0,255))
    return im
def dupla(m,arq,**k):
    a=retrato(m,2,**k);b=retrato(m,0,**k);S=Image.new('RGB',(a.width+b.width+6,a.height));S.paste(a,(0,0));S.paste(b,(a.width+6,0));S.save(arq,quality=90)
if __name__=='__main__':
    for i in sys.argv[1:]:
        m=normal(Glb(f'fonte/{i}.glb').junta());print(i,len(m['V']),len(m['F']),[(n,int((m['P']==k).sum())) for k,n in enumerate(m['nomes'])][:40]);dupla(m,f'prev/{i}.jpg')
