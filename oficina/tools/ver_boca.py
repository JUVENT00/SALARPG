# Retrato rapido da cabeca (sem Blender): raio por raio, luz simples. uso: python3 ver_boca.py saida.png [fechada]
import sys
from caminhos import MESA,REPO
import numpy as np, math
import lobo_cabeca as L
from pelo import normais,nrm
from embreex import rtcore_scene as rt
from embreex.mesh_construction import TriangleMesh as TM
from PIL import Image
D=np.load(MESA+'/build/cabeca_raw.npz');fech=len(sys.argv)>2
def junta():
    P=[];F=[];C=[];N=[];o=0;ba=L.boca_aux(D['v']);w=ba[:,0]
    def fe(v):
        y,z=np.array([L.fecha(a,b) for a,b in v[:,1:]]).T;return np.stack([v[:,0],y,z],1)
    for k,(v,f,c) in {'cab':(D['v'],D['f'],None),'nar':(D['nv'],D['nf'],(.03,.025,.025)),'dc':(D['dv'],D['df'],(.72,.64,.46)),'db':(D['bv'],D['bf'],(.72,.64,.46)),'li':(D['lv'],D['lf'],(.42,.13,.12))}.items():
        if c is None:
            dn=ba[:,1:2];g=np.minimum(ba[:,4],ba[:,5])[:,None];cc=np.array([[.42,.36,.30]])*(1-dn)+dn*(np.array([[.20,.065,.06]])*(1-np.exp(-(np.clip(g,0,9)/.25)**2))+np.array([[.10,.035,.035]])*np.exp(-(np.clip(g,0,9)/.25)**2))
            lip=L.head_aux(v)[:,1:2];cc=cc*(1-np.clip(lip*1.5-.2,0,1)*(1-dn))+np.array([[.02,.017,.017]])*np.clip(lip*1.5-.2,0,1)*(1-dn)
            if fech: v=v*(1-w[:,None])+fe(v)*w[:,None]
        else:
            cc=np.tile(c,(len(v),1))
            if fech and k in('db','li'): v=fe(v)
        P.append(v);F.append(f+o);C.append(cc);N.append(normais(v,f));o+=len(v)
    return np.concatenate(P),np.concatenate(F),np.concatenate(C),np.concatenate(N)
P,F,C,N=junta();S=rt.EmbreeScene();TM(S,P.astype(np.float32),F.astype(np.int32))
def foto(olho,alvo,fov,W,H):
    olho=np.array(olho,float);alvo=np.array(alvo,float);f=nrm(alvo-olho);r=nrm(np.cross(f,[0,1,0]));u=np.cross(r,f);t=math.tan(math.radians(fov)/2)
    x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);d=nrm(f+x[...,None]*t*W/H*r+y[...,None]*t*u).reshape(-1,3);o=np.broadcast_to(olho,d.shape)
    h=S.run(o.astype(np.float32).copy(),d.astype(np.float32),output=1);i=h['primID'];ok=i>=0;im=np.full((len(d),3),.05);p=o[ok]+d[ok]*h['tfar'][ok][:,None];tr=F[i[ok]];uv=np.stack([1-h['u'][ok]-h['v'][ok],h['u'][ok],h['v'][ok]],1)[:,:,None];n=nrm((N[tr]*uv).sum(1));c=(C[tr]*uv).sum(1);n=np.where((n*d[ok]).sum(1,keepdims=True)>0,-n,n)
    L_=np.zeros((len(p),3))
    for ld,lc in (((-.5,.5,.9),(1.5,1.3,1.05)),((.9,.2,.5),(.55,.6,.75)),((0,-.5,.8),(.25,.22,.2))):
        ld=nrm(np.array(ld,float));s=S.run((p+n*.03).astype(np.float32),np.broadcast_to(ld,p.shape).astype(np.float32).copy(),query='OCCLUDED')<0;nl=np.clip(n@ld,0,1);hv=nrm(ld-d[ok]);L_+=(nl*s)[:,None]*np.array(lc)*(c+.06*np.clip((n*hv).sum(1),0,1)[:,None]**40*6)
    im[ok]=L_+c*.16;return np.clip(im,0,1)**(1/2.2)
W,H=760,620;V=[((3,-4,44),(0,-2.6,8),27),((30,-3,26),(0,-3,7),27),((9,-1.5,30),(0,-3.6,9),22),((0,4,34),(0,-5.5,8),22)]
I=[foto(a,b,c,W,H).reshape(H,W,3) for a,b,c in V];o=np.concatenate([np.concatenate(I[:2],1),np.concatenate(I[2:],1)],0);Image.fromarray((o*255).astype(np.uint8)).save(sys.argv[1])
