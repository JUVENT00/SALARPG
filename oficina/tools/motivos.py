# Desenhos entalhados: viram relevo na madeira (0..1)
from caminhos import MESA,REPO
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt
S=900
def nova(): im=Image.new('L',(S,S),0);return im,ImageDraw.Draw(im)
def lin(d,pts,w): 
    pts=[tuple(p) for p in pts];d.line(pts,fill=255,width=int(w),joint='curve')
    for p in (pts[0],pts[-1]): d.ellipse([p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2],fill=255)
def relevo(im,prof=26):
    a=np.asarray(im,float)/255>.5; e=distance_transform_edt(a); h=np.sqrt(np.clip(1-(1-np.clip(e/prof,0,1))**2,0,1)); return gaussian_filter(h,2.2)
def arvore(seed=1):
    im,d=nova();r=np.random.default_rng(seed)
    def galho(x,y,a,l,w,n,s):
        pts=[(x,y)];
        for i in range(8): a+=r.normal(0,.07)+ .03*s*math.sin(i); x+=math.cos(a)*l/8;y+=math.sin(a)*l/8;pts.append((x,y))
        lin(d,pts,max(w,7))
        if n==0:
            for k in range(3):
                b=a+(k-1)*.8;q=(x+math.cos(b)*24,y+math.sin(b)*24);d.ellipse([q[0]-15,q[1]-11,q[0]+15,q[1]+11],fill=255)
            return
        for k in (-1,1): galho(x,y,a+k*r.uniform(.36,.62),l*.74,w*.66,n-1,s)
    galho(450,560,-math.pi/2,165,46,4,1)
    def raiz(x,y,a,l,w,n):
        pts=[(x,y)]
        for i in range(8): a+=r.normal(0,.12); x+=math.cos(a)*l/8;y+=math.sin(a)*l/8;pts.append((x,y))
        lin(d,pts,max(w,7))
        if n:
            for k in(-1,1): raiz(x,y,a+k*r.uniform(.3,.6),l*.66,w*.62,n-1)
    for a in (.35,.95,1.57,2.2,2.8): raiz(450,545,a,120,34,2)
    return relevo(im,20)
def lua():
    im,d=nova();d.ellipse([270,110,630,470],fill=255);d.ellipse([355,85,690,420],fill=0)
    for (x,w,h) in ((230,330,300),(520,420,390),(740,280,250)): d.polygon([(x-w/2,800),(x-w*.12,800-h*.72),(x,800-h),(x+w*.17,800-h*.66),(x+w/2,800)],fill=255)
    for x,w,h in ((230,330,300),(520,420,390)):
        pts=[(x+3,800-h+36),(x-26,800-h*.70),(x+20,800-h*.55),(x-20,800-h*.34),(x+10,800-20)];d.line(pts,fill=0,width=16,joint='curve')
    for x,y,r in ((180,210,20),(740,180,24),(780,330,15),(140,360,14),(655,300,12)):
        p=[];
        for k in range(10): a=-math.pi/2+k*math.pi/5;q=r*(2.0 if k%2==0 else .85);p.append((x+math.cos(a)*q,y+math.sin(a)*q))
        d.polygon(p,fill=255)
    return relevo(im,24)
def no():
    h=np.zeros((S,S));n=3600;t=np.linspace(0,2*np.pi,n,endpoint=False)
    R=250+95*np.cos(3.5*t*2);x=450+R*np.cos(2*t)*1.0;y=450+R*np.sin(2*t)*1.0;z=np.sin(7*t)
    o=np.argsort(z);w=33;Y,X=np.mgrid[0:S,0:S]
    # desenha de baixo pra cima com vinco entre as tiras
    im=Image.new('F',(S,S),0.);d=ImageDraw.Draw(im)
    idx=np.linspace(0,n,140,endpoint=False).astype(int);seg=n//140;oz=np.argsort([z[i+seg//2-0 if i+seg//2<n else 0] for i in idx])
    for k in oz:
        i=idx[k];q=[(x[(i+j)%n],y[(i+j)%n]) for j in range(-2,seg+3)]
        d.line(q,fill=.0,width=w+20,joint='curve')
    for k in oz:
        i=idx[k];q=[(x[(i+j)%n],y[(i+j)%n]) for j in range(-2,seg+3)];zz=.55+.25*(z[i]*.5+.5)
        d.line(q,fill=0.,width=w+18,joint='curve')
        for c,f in ((1.,.55),(.72,.85),(.42,1.)): d.line(q,fill=zz*f,width=int(w*c),joint='curve')
    h=np.asarray(im);g=gaussian_filter(h,3.2);im2,d2=nova();d2.ellipse([370,370,530,530],fill=255);d2.ellipse([415,415,485,485],fill=0);return np.maximum(g/max(g.max(),1e-6),relevo(im2,18)*.8)
def folhas():
    im,d=nova()
    def folha(x,y,a,l,w):
        p=[]
        for s in np.linspace(0,1,24): p.append((x+math.cos(a)*l*s-math.sin(a)*w*math.sin(math.pi*s**.8)*.5,y+math.sin(a)*l*s+math.cos(a)*w*math.sin(math.pi*s**.8)*.5))
        for s in np.linspace(1,0,24): p.append((x+math.cos(a)*l*s+math.sin(a)*w*math.sin(math.pi*s**.8)*.5,y+math.sin(a)*l*s-math.cos(a)*w*math.sin(math.pi*s**.8)*.5))
        d.polygon(p,fill=255);d.line([(x+math.cos(a)*l*.08,y+math.sin(a)*l*.08),(x+math.cos(a)*l*.9,y+math.sin(a)*l*.9)],fill=0,width=9)
    lin(d,[(450,840),(446,600),(455,360),(450,170)],26)
    for i in range(7):
        y=780-i*92;l=(255-i*18);
        for s in (1,-1): folha(450,y,-math.pi/2+s*(1.02-.05*i),l,l*.36)
    folha(450,200,-math.pi/2,165,70);return relevo(im,24)
def olho():
    im,d=nova()
    for k in range(24):
        a=k*math.pi/12;r0,r1=(300,425) if k%2==0 else (300,375);w=.075
        d.polygon([(450+math.cos(a-w)*r0,450+math.sin(a-w)*r0),(450+math.cos(a)*r1,450+math.sin(a)*r1),(450+math.cos(a+w)*r0,450+math.sin(a+w)*r0)],fill=255)
    p=[(450+285*math.cos(t),450-165*math.sin(t)*abs(math.sin(t))**.25) for t in np.linspace(0,2*math.pi,90)];d.polygon(p,fill=255)
    p=[(450+245*math.cos(t),450-128*math.sin(t)*abs(math.sin(t))**.25) for t in np.linspace(0,2*math.pi,90)];d.polygon(p,fill=0)
    d.ellipse([345,345,555,555],fill=255);d.ellipse([385,385,515,515],fill=0);d.ellipse([415,415,485,485],fill=255);return relevo(im,20)
if __name__=='__main__':
    L=[arvore(),lua(),no(),folhas(),olho()];np.savez_compressed(MESA+'/build/motivos.npz',*[a[::-1].astype(np.float32) for a in L])
    Image.fromarray((np.hstack([a for a in L])*255).clip(0,255).astype(np.uint8)).resize((1500,300)).save(MESA+'/prev/motivos.png')
