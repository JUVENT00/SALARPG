from caminhos import MESA,REPO
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
rng=np.random.default_rng(7);S=1024
y,x=np.mgrid[0:S,0:S];x=(x+.5)/S*2-1;y=(y+.5)/S*2-1;r=np.hypot(x,y);a=np.arctan2(y,x)
# ruido em coordenada polar (periodico no angulo)
NA,NR=2048,512
def polar(ba,br,se):
    z=np.random.default_rng(se).normal(size=(NR,NA));z=gaussian_filter1d(z,ba,axis=1,mode='wrap');z=gaussian_filter1d(z,br,axis=0,mode='nearest');return z/z.std()
fib=polar(2.2,46,1)*.55+polar(5,70,2)*.5+polar(1.1,26,3)*.35;on=polar(60,40,4);cri=polar(14,16,5);man=polar(40,30,6)
def am(t,ao=0.):
    i=np.clip(r/1.03*(NR-1),0,NR-1.001);j=((a+ao)/(2*np.pi)%1)*NA;i0=i.astype(int);j0=j.astype(int)%NA;fi=i-i0;fj=j-np.floor(j);j1=(j0+1)%NA;i1=np.minimum(i0+1,NR-1)
    return (t[i0,j0]*(1-fj)+t[i0,j1]*fj)*(1-fi)+(t[i1,j0]*(1-fj)+t[i1,j1]*fj)*fi
w=am(on)*.05;f=am(fib,w);c=am(cri);m=am(man)
ss=lambda a,b,t: (lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
col=.47+.035*am(on)          # colarete
L=.60+.20*f*ss(.28,.42,r)+.05*c
inn=np.array([.62,.34,.085]);mid=np.array([.93,.60,.13]);out=np.array([.66,.33,.055]);esc=np.array([.20,.085,.022])
t1=ss(.30,col,r)[...,None];t2=ss(.58,.84,r+.03*f)[...,None];t3=ss(.84,1.0,r+.02*f)[...,None]
C=inn*(1-t1)+mid*t1;C=C*(1-t2)+out*t2;C=C*(1-t3)+esc*t3
# anel do colarete mais claro e criptas escuras
C=C*(1+.30*np.exp(-((r-col)/.028)**2))[...,None]
cr=np.clip(c-1.05,0,1)*ss(.40,.50,r)*ss(.86,.72,r);C=C*(1-.60*np.clip(cr*1.6,0,1))[...,None]
C=C*np.clip(L/.60,.35,1.7)[...,None];C=C*(1+.10*m)[...,None]
# sardas
for _ in range(16):
    q=rng.uniform(.5,.85);t=rng.uniform(0,6.28);px,py=q*np.cos(t),q*np.sin(t);s=rng.uniform(.010,.026);C=C*(1-.55*np.exp(-((x-px)**2+(y-py)**2)/s**2))[...,None]
C=np.clip(C,0,1)
A=np.clip(.5+.16*f+.1*am(on),0.02,1)
im=np.dstack([np.sqrt(C),A]);im=(np.clip(im,0,1)*255+.5).astype(np.uint8)
Image.fromarray(im,'RGBA').resize((640,640),Image.LANCZOS).save(REPO+'/assets/iris.webp',quality=88,method=6)
Image.fromarray(im[...,:3]).resize((400,400)).save(MESA+'/prev/iris.png')
import os;print(os.path.getsize(REPO+'/assets/iris.webp')//1024,'KB')
