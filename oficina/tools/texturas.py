# Azulejos de textura do personagem: 11 camadas, cor (neutra, tingida no jogo) + normal/rugosidade
from caminhos import MESA,REPO
import numpy as np, sys
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
T=MESA+'/tex/';O=REPO+'/assets/'
rng=np.random.default_rng(3)
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def ruido(n,beta,an=(1,1),lo=1,hi=1e9):
    f=np.fft.fftfreq(n)*n;X,Y=np.meshgrid(f,f);r=np.hypot(X*an[0],Y*an[1]);r[0,0]=1;A=r**(-beta)*(np.hypot(X,Y)>=lo)*(np.hypot(X,Y)<=hi);A[0,0]=0
    z=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*A).real;return z/z.std()
def nrm(h,forca):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*forca;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*forca
    n=np.stack([-gx,gy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def salva(i,cor,n,rug,tam):
    # cor: linear; normaliza media .25 por canal
    m=cor.reshape(-1,3).mean(0);c=np.clip(cor/m*.25,0,1)
    a=Image.fromarray((srgb(c)*255+.5).astype(np.uint8)).resize((tam,tam),Image.LANCZOS);a.save(f'{O}c{i}.webp',quality=84,method=6)
    b=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,rug],-1);b=Image.fromarray((np.clip(b,0,1)*255+.5).astype(np.uint8)).resize((tam,tam),Image.LANCZOS);b.save(f'{O}n{i}.webp',quality=90,method=6)
def foto(i,pasta,tam,rmul=1.,rmin=0.,nf=1.,ao=.6):
    d=lin(np.asarray(Image.open(T+pasta+'/Diffuse.jpg').convert('RGB').resize((tam,tam),Image.LANCZOS),float)/255)
    n=np.asarray(Image.open(T+pasta+'/nor_gl.jpg').convert('RGB').resize((tam,tam),Image.LANCZOS),float)/255*2-1;n[...,:2]*=nf
    a=np.asarray(Image.open(T+pasta+'/arm.jpg').convert('RGB').resize((tam,tam),Image.LANCZOS),float)/255
    d=d*(1-ao+ao*a[...,:1]);salva(i,d,n,np.clip(a[...,1]*rmul,rmin,1),tam)
if __name__=='__main__':
  pass
if __name__!='__main__': foto=lambda *a,**k:None; salva=lambda *a,**k:None
foto(0,'poly_wool_herringbone',512,nf=1.5,ao=1);foto(1,'knitted_fleece',512,nf=1.5,ao=1);foto(2,'rough_linen',512,nf=1.3,ao=1)
foto(3,'fabric_leather_02',1024,nf=1.25,ao=1);foto(4,'brown_leather',1024,nf=1.2,ao=1);foto(5,'wool_boucle',512,nf=1.2,ao=1)
S=512;y,x=np.mgrid[0:S,0:S]/S
# 6 linha torcida
h=np.abs(np.sin(np.pi*(x*2+y*5)))**.6*3+ruido(S,.6,(1,1),20)*.25;c=np.stack([.5+.12*h/3]*3,-1);salva(6,c,nrm(h,16),np.full((S,S),.85),S)
# 7 metal batido, riscado
am=ruido(S,2.2,lo=3,hi=18);ri=ruido(S,.35,(.06,1.6),6)*.5+ruido(S,.35,(1.6,.06),6)*.35;h=am*3+ri*.16;suj=np.clip(ruido(S,1.6,lo=2)*.5+.5,0,1)
salva(7,np.stack([.55-.25*suj,.52-.25*suj,.48-.25*suj],-1)+.03*ri[...,None],nrm(h,.9),.28+.30*suj+.05*np.abs(ri),S)
# 8 unha: estria no comprimento (v), sujeira
es=ruido(S,.9,(1.,14.),3);h=es*1.2+ruido(S,1.4,lo=8)*.2;c=.5+.16*es;su=np.clip(ruido(S,1.5,lo=3)-.3,0,1)
salva(8,np.stack([c*(1-.5*su),c*(1-.56*su)*.97,c*(1-.62*su)*.93],-1),nrm(h,2.),.30+.25*su+.05*np.abs(es),S)
# 9 nariz: couro em gominhos
pts=rng.random((1900,2));q=np.concatenate([pts+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);tr=cKDTree(q);G=np.stack([x.ravel(),y.ravel()],1);w=ruido(S,1.6,lo=3)*.008;G=G+np.stack([w.ravel(),np.roll(w,90,0).ravel()],1)
d,_=tr.query(G,k=2);e=(d[:,1]-d[:,0]).reshape(S,S);r=d[:,0].reshape(S,S);h=np.clip(e/.010,0,1)**.5*2.6-(r/.02)**2*.8+ruido(S,1.,lo=40)*.06;h=gaussian_filter(h,.8,mode='wrap')
c=.35+.15*np.clip(e/.012,0,1);salva(9,np.stack([c]*3,-1),nrm(h,1.5),.30+.20*(1-np.clip(e/.012,0,1))+.04*ruido(S,1.,lo=10),S)
# 10 pele: ruga fina
h=ruido(S,1.1,lo=14)*.5+np.abs(ruido(S,1.3,lo=6,hi=70))*-1.0;c=.5+.05*ruido(S,1.2,lo=4);salva(10,np.stack([c,c*.97,c*.95],-1),nrm(h,1.6),np.clip(.52+.08*ruido(S,1.,lo=8),0,1),S)
import os
print({f:os.path.getsize(O+f)//1024 for f in sorted(os.listdir(O))})
