# Texturas da sala: azulejos (16 camadas) e o tampo da mesa, unico, com veio, riscos, marcas de caneca, cera e tinta
import sys
from caminhos import MESA,REPO
import numpy as np, math, glob, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom
from texturas import lin, srgb, nrm, ruido, T
O=REPO+'/assets/';rng=np.random.default_rng(21)
def le(p,t=None,m='RGB'):
    im=Image.open(p).convert(m);im=im if t is None else im.resize(t,Image.LANCZOS);return np.asarray(im,float)/255
def grava(i,cor,n,rug,q=(80,86)):
    Image.fromarray((srgb(np.clip(cor,0,1))*255+.5).astype(np.uint8)).save(f'{O}s{i}.webp',quality=q[0],method=6);b=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,rug],-1);Image.fromarray((np.clip(b,0,1)*255+.5).astype(np.uint8)).save(f'{O}m{i}.webp',quality=q[1],method=6)
def foto(i,pasta,tam,rmul=1.,nf=1.,ao=1.,contr=1.):
    t=(tam,tam);d=lin(le(T+pasta+'/Diffuse.jpg',t));n=le(T+pasta+'/nor_gl.jpg',t)*2-1;n[...,:2]*=nf;a=le(T+pasta+'/arm.jpg',t);d=d*(1-ao+ao*a[...,:1]);m=d.reshape(-1,3).mean(0);d=d/m;d=np.maximum(d,1e-4)**contr;d/=d.reshape(-1,3).mean(0);grava(i,d*.25,n,np.clip(a[...,1]*rmul,0,1))
def objeto(i,pasta,base,tam,rm=1.,cinza=False):
    d_=MESA+'/tex/modelos/'+pasta+'/textures/';fs=os.listdir(d_);ach=lambda *k: next((d_+f for f in fs if f.startswith(base) and any(q in f for q in k)),None);t=(tam,tam);d=lin(le(ach('diff','Diffuse'),t));q_=ach('nor_gl') or ach('nor');n=(le(q_,t)*2-1) if q_ else np.dstack([np.zeros((tam,tam))]*2+[np.ones((tam,tam))]);g_=d.mean(-1,keepdims=True);d=(g_*.80+d*.20)/d.reshape(-1,3).mean(0)*.25*(d.mean()/g_.mean()) if cinza else d;r=ach('arm');a=le(r,t)[...,1] if r else le(ach('rough'),t)[...,0];grava(i,d,n,np.clip(a*rm,0,1))
def tacas():
    d_=MESA+'/tex/modelos/brass_goblets/textures/';A=[np.zeros((1024,1024,3)) for _ in range(3)]
    for k,(a,b) in enumerate(((0,0),(0,512),(512,0))):
        for q,m in enumerate(('diff','nor_gl','arm')): A[q][a:a+512,b:b+512]=le(f'{d_}brass_goblet_0{k+1}_{m}_2k.jpg',(512,512))
    grava(13,lin(A[0]),A[1]*2-1,np.clip(A[2][...,1],0,1))
if __name__=='__main__':
    foto(0,'oak_wood_planks',1024,1.,1.9,1.,1.5);foto(1,'wood_cabinet_worn_long',1024,.95,1.15,1.,.85);foto(2,'wood_trunk_wall',768,1.,1.2);foto(3,'weathered_brown_planks',1024,.9,1.2);foto(4,'clay_plaster',512,1.,1.5);foto(5,'rock_wall_10',1024,1.,1.1);foto(6,'bark_willow_02',512,1.,1.2)
    objeto(10,'book_encyclopedia_set_01','book_encyclopedia_set_01_cover',1024,cinza=True);tacas();objeto(14,'wooden_lantern_01','wooden_lantern_01',512);objeto(15,'wooden_bowl_01','wooden_bowl_01',512)
    S=512;y,x=np.mgrid[0:S,0:S]/S
    import shutil;c=lin(le(O+'c7.webp'));grava(7,c,np.dstack([le(O+'n7.webp')[...,:2]*2-1,np.ones((S,S))]),le(O+'n7.webp')[...,2])
    h=ruido(S,1.6,lo=3)*.8+ruido(S,.9,lo=20)*.15;c=.25*(1+.10*ruido(S,1.4,lo=2));grava(8,np.stack([c,c*.985,c*.96],-1),nrm(h,1.3),np.clip(.38+.07*ruido(S,1.3,lo=4),.1,1))
    # folha: nervuras
    ce=np.abs(x-.5);v=np.exp(-(ce/.014)**2)*1.;sd=np.abs(((y*9-ce*5.5)%1)-.5)*2;sec=np.exp(-((1-sd)/.13)**2)*np.clip(1-ce*1.6,0,1);h=v*2.5+sec*1.2+ruido(S,1.1,lo=20)*.25;c=.25*(1+.10*ruido(S,1.3,lo=4)+.55*v+.28*sec-.25*np.clip(ce*2-.72,0,1));grava(9,np.stack([c*1.02,c,c*.9],-1),nrm(h,2.2),np.clip(.42+.06*ruido(S,1.,lo=8),0,1))
    # pergaminho com mapa desenhado a tinta
    P=1024;im=Image.new('L',(P,P),0);d=ImageDraw.Draw(im);r=np.random.default_rng(5)
    def costa(cx,cy,R,s):
        a=np.linspace(0,2*np.pi,420);q=R*(1+.20*np.sin(a*3+s)+.10*np.sin(a*7+s*2)+.05*np.sin(a*17+s)+.03*np.sin(a*31));return [(cx+np.cos(t)*k*1.25,cy+np.sin(t)*k) for t,k in zip(a,q)]
    K=costa(500,520,265,1.3);d.line(K+[K[0]],fill=255,width=5,joint='curve')
    for g,w in ((16,2),(30,1),(44,1)): 
        K2=[((px-500)*(1+g/300)+500,(py-520)*(1+g/300)+520) for px,py in K];d.line(K2+[K2[0]],fill=150,width=w)
    K3=costa(815,255,62,4.);d.line(K3+[K3[0]],fill=230,width=4);K3=costa(190,800,48,2.);d.line(K3+[K3[0]],fill=230,width=4)
    for _ in range(26): # montanhas
        px,py=430+r.normal(0,95),410+r.normal(0,40);s=r.uniform(16,34);d.line([(px-s,py+s*.8),(px,py-s),(px+s,py+s*.8)],fill=240,width=4);d.line([(px+2,py-s+4),(px-s*.1,py-s*.1),(px+s*.25,py+s*.5)],fill=170,width=2)
    for _ in range(60):
        px,py=610+r.normal(0,70),600+r.normal(0,52);s=r.uniform(7,13);d.ellipse([px-s*.6,py-s,px+s*.6,py+s*.3],outline=220,width=2);d.line([(px,py+s*.3),(px,py+s)],fill=220,width=2)
    riv=[(450,430),(470,480),(440,520),(480,570),(470,620),(510,670),(500,760)];d.line(riv,fill=220,width=5,joint='curve')
    tr=np.array([(300,620),(360,590),(430,600),(500,540),(570,520),(640,480),(700,500)],float);tt=np.linspace(0,1,40);tx=np.interp(tt,np.linspace(0,1,7),tr[:,0]);ty=np.interp(tt,np.linspace(0,1,7),tr[:,1])
    for k in range(0,39,2): d.line([(tx[k],ty[k]),(tx[k+1],ty[k+1])],fill=255,width=6)
    d.line([(684,484),(716,516)],fill=255,width=9);d.line([(716,484),(684,516)],fill=255,width=9)
    for px,py in ((300,620),(560,735),(390,700)): d.polygon([(px-16,py),(px-16,py-18),(px,py-34),(px+16,py-18),(px+16,py)],outline=255);d.rectangle([px-5,py-12,px+5,py],fill=230)
    cx,cy=840,800  # rosa dos ventos
    for k in range(16):
        a=k*math.pi/8;R_=(92 if k%4==0 else 62 if k%2==0 else 38);q=.16;d.polygon([(cx,cy),(cx+math.cos(a-q)*R_*.35,cy+math.sin(a-q)*R_*.35),(cx+math.cos(a)*R_,cy+math.sin(a)*R_)],fill=255 if k%2==0 else 150)
    d.ellipse([cx-104,cy-104,cx+104,cy+104],outline=230,width=3);d.ellipse([cx-22,cy-22,cx+22,cy+22],outline=255,width=3)
    # serpente do mar
    sx=np.linspace(120,330,90);d.line([(a,230+28*math.sin((a-120)/21)) for a in sx],fill=235,width=8);d.ellipse([322,206,352,232],fill=235)
    for k in range(3): d.line([(70,70+k*9),(954,70+k*9)] if k!=1 else [(70,79),(954,79)],fill=200 if k!=1 else 90,width=3);d.line([(70,954-k*9),(954,954-k*9)],fill=200 if k!=1 else 90,width=3);d.line([(70+k*9,70),(70+k*9,954)],fill=200 if k!=1 else 90,width=3);d.line([(954-k*9,70),(954-k*9,954)],fill=200 if k!=1 else 90,width=3)
    ink=gaussian_filter(np.asarray(im,float)/255,1.0);yy,xx=np.mgrid[0:P,0:P]/P;n=ruido(P,1.8,lo=2);n2=ruido(P,.9,lo=12);ink*=np.clip(.78+.22*ruido(P,1.2,lo=10),.25,1);e=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy));bor=np.exp(-e/.045);b=np.array([.64,.48,.27])[None,None]*(1+.10*n+.05*n2)[...,None];b=b*(1-.60*bor*(1+.3*n))[...,None]
    for _ in range(5): px,py,s=r.random(),r.random(),r.uniform(.05,.12);dd=np.hypot(xx-px,yy-py)+.008*n;b*=(1-.22*np.exp(-((dd-s)/.008)**2)-.06*(dd<s))[...,None]
    dob=np.exp(-((xx-.5)/.004)**2)+np.exp(-((yy-.5)/.004)**2);b*=(1-.22*np.clip(dob,0,1))[...,None];c=b*(1-ink[...,None]*.90)+np.array([.030,.018,.010])*ink[...,None]*.9;h=n2*.35+n*.6-dob*5;grava(11,np.clip(c,0,1),nrm(h,.9),np.clip(.78+.04*n2,0,1),(82,82))
    # ---------- tampo 4096x1152: u=comprimento(4.4m) v=largura(1.24m)
    W,H=4096,1152;esc=W/4.4;src=lin(le(T+'oak_wood_planks/Diffuse.jpg'));sn=le(T+'oak_wood_planks/nor_gl.jpg')*2-1;sr=le(T+'oak_wood_planks/arm.jpg');ds=le(T+'oak_wood_planks/Displacement.jpg',None,'L')[...,None]
    m=src.reshape(-1,3).mean(0);z_=2048/2.0/esc   # pixel da foto por pixel do tampo
    C=np.zeros((H,W,3));Nn=np.zeros((H,W,3));R=np.zeros((H,W));yy,xx=np.mgrid[0:H,0:W];hb=H/5
    emb=[.43,.61,.36,.67,.52]
    for k in range(5):
        y0,y1=int(round(k*hb)),int(round((k+1)*hb));xj=int(emb[k]*W)
        for (a,b,sd) in ((0,xj,k*2),(xj,W,k*2+1)):
            q=np.random.default_rng(300+sd);oy=q.uniform(0,2048);ox=q.uniform(0,2048);fl=q.random()<.5;X=(np.arange(a,b)*z_+ox)*(-1 if fl else 1);Y=(np.arange(y0,y1)*z_+oy);xi=(X%2048).astype(int);yi=(Y%2048).astype(int);t=q.uniform(.86,1.14);tn=np.array([1+q.uniform(-.03,.03),1,1+q.uniform(-.06,.06)]);C[y0:y1,a:b]=src[np.ix_(yi,xi)]/m*t*tn;nn=sn[np.ix_(yi,xi)].copy();nn[...,0]*=-1 if fl else 1;Nn[y0:y1,a:b]=nn;R[y0:y1,a:b]=sr[np.ix_(yi,xi)][...,1]
    C=np.maximum(C,1e-4)**1.45;C/=C.reshape(-1,3).mean(0);pac=np.array([.500,.312,.150]);C=C*pac
    h=np.zeros((H,W));mm=esc/1000.   # px por mm
    big=lambda b,lo,s: zoom(np.random.default_rng(s).normal(size=(8,8)),1) if 0 else None
    def ru(beta,lo,hi=1e9,an=(1,1),s=0):
        g=np.random.default_rng(500+s);fx=np.fft.fftfreq(W)*W/4.4;fy=np.fft.fftfreq(H)*H/1.24;X,Y=np.meshgrid(fx,fy);r_=np.hypot(X*an[0],Y*an[1]);r_[0,0]=1;q=np.hypot(X,Y);A=r_**(-beta)*(q>=lo)*(q<=hi);z=np.fft.ifft2(np.fft.fft2(g.normal(size=(H,W)))*A).real;return z/z.std()
    n1=ru(1.9,.6,s=1);n2=ru(1.3,4,s=2);fi=ru(.7,8,an=(.05,1.),s=3)
    C*=np.clip(1+.13*n1+.05*n2+.05*fi,.3,1.8)[...,None]
    rug=np.clip(.36+.16*(R-R.mean())/R.std()*.35+.07*n1+.03*n2,.16,.9)
    # juntas
    for k in range(5):
        x=emb[k]*W;sel=(yy>=k*hb)&(yy<(k+1)*hb);dx=np.abs(xx-x)/mm;j=np.exp(-(dx/.9)**2)*sel;C*=(1-.82*j)[...,None];h-=j*3.;C*=(1-.18*np.exp(-dx/10)*sel)[...,None]
        for sx_ in (-1,1):   # cavilhas
            for ty in (.25,.75): px,py=x+sx_*34*mm,(k+ty)*hb;dd=np.hypot(xx-px,yy-py)/mm;rr=np.exp(-((dd-5.2)/.6)**2);C*=(1-.6*rr-.22*(dd<5.2))[...,None];h-=rr*1.5
    eb=np.abs(((yy/hb)+.5)%1-.5)*hb/mm;C*=(1-.42*np.exp(-eb/3.2)-.12*np.exp(-eb/16))[...,None];rug+=.15*np.exp(-eb/8)
    # gasto claro onde os bracos apoiam
    ZS=[-1.52,-.76,0,.76,1.52];bz=np.zeros((H,W));px2=lambda z: (z+2.2)*esc;py2=lambda x_: (x_+.62)*esc
    for s in(-1,1):
        for z in ZS: bz+=np.exp(-((xx-px2(z))/(.25*esc))**2-((yy-py2(s*.52))/(.13*esc))**2)
    bz=np.clip(bz*(.8+.35*n1+.25*n2),0,1);g=C.mean(-1,keepdims=True);C=C*(1-bz[...,None]*.45)+(g*np.array([1.30,1.08,.80])*1.06+.03)*bz[...,None]*.45;rug=rug-.10*bz
    suj=np.clip(-.15+.55*n1+.35*n2,0,1)*(1-bz*.7);C*=(1-.34*suj)[...,None];rug+=.12*suj
    # argolas de caneca
    for _ in range(26):
        s=rng.choice([-1,1]);z=rng.choice(ZS)+rng.normal(0,.17);x_=s*rng.uniform(.16,.50);rr=rng.uniform(31,41);dd=np.hypot(xx-px2(z),yy-py2(x_))/mm;an=np.arctan2(yy-py2(x_),xx-px2(z));f=np.clip(.55+.6*np.sin(an*rng.integers(1,3)+rng.uniform(0,6))+.25*n2,0,1)*rng.uniform(.18,.5);C*=(1-f*np.exp(-((dd-rr)/1.5)**2)-.06*f*(dd<rr))[...,None]
    # riscos de faca
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for _ in range(520):
        s=rng.choice([-1,1]);z=rng.choice(ZS)+rng.normal(0,.20);x_=s*np.clip(rng.normal(.40,.12),0,.6);a=rng.normal(.5,.9);l=rng.uniform(8,85)*mm;px,py=px2(z),py2(x_);c_=rng.normal(0,.12);p=[(px+math.cos(a+c_*t)*l*t,py+math.sin(a+c_*t)*l*t) for t in np.linspace(0,1,8)];d.line(p,fill=int(rng.uniform(60,230)),width=1 if rng.random()<.85 else 2)
    ri=gaussian_filter(np.asarray(im,float)/255,.55);C=C*(1-.42*ri[...,None])+np.array([.50,.36,.20])*.16*ri[...,None];h-=ri*2.0
    # marcas entalhadas: contagem, d20, pegada, meia-lua
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    def em(z,x_,ang,f):
        c,s=math.cos(ang),math.sin(ang);return lambda q: [(px2(z)+(a*c-b*s)*f*mm,py2(x_)+(a*s+b*c)*f*mm) for a,b in q]
    q=em(-1.10,-.485,.1,1.)
    for k in range(3):
        for i in range(4): a=k*26+i*4.6+rng.normal(0,.5);d.line(q([(a,0),(a+rng.normal(0,.7),14+rng.normal(0,1))]),fill=230,width=5)
        if k<2: d.line(q([(k*26-3,12),(k*26+18,2)]),fill=230,width=5)
    q=em(.47,.47,.25,1.)
    hx=[(math.cos(t)*19,math.sin(t)*19) for t in np.linspace(-math.pi/2,1.5*math.pi,7)];d.line(q(hx),fill=230,width=5,joint='curve');tri=[(0,-11.5),(10,6),(-10,6),(0,-11.5)];d.line(q(tri),fill=230,width=5)
    for a,b in ((0,1),(1,2),(2,2),(2,3),(1,1),(0,5),(0,0)): d.line(q([tri[a],hx[b]]),fill=200,width=4)
    q=em(-.42,-.53,-.3,.9);
    for cx_,cy_,rr in ((0,4,6.5),(-9,-5,3.2),(-3.4,-9.5,3.4),(3.4,-9.5,3.4),(9,-5,3.2)): a=q([(cx_,cy_)])[0];rr*=mm*.9;d.ellipse([a[0]-rr,a[1]-rr*.9,a[0]+rr,a[1]+rr*.9],fill=225)
    en=gaussian_filter(np.asarray(im,float)/255,1.1);C*=(1-.62*en)[...,None];h-=en*5.;rug+=en*.3
    # queimado e cera perto das velas
    for s in(-1,1):
        for z in ZS:
            cz,cx=px2(z+(.43 if s<0 else .20)),py2(s*.245)
            for _ in range(rng.integers(1,4)): a=rng.uniform(0,6.28);r0=rng.uniform(70,120)*mm;dd=np.hypot(xx-cz-math.cos(a)*r0,yy-cx-math.sin(a)*r0)/mm+n2*1.2;C*=(1-.80*np.exp(-(dd/rng.uniform(4,9))**2))[...,None]
            for _ in range(rng.integers(4,10)):
                a=rng.uniform(0,6.28);r0=rng.uniform(56,125)*mm;rr=rng.uniform(1.6,6.5);dd=np.hypot((xx-cz-math.cos(a)*r0),(yy-cx-math.sin(a)*r0)*rng.uniform(.8,1.3))/mm+n2*.35;mk=np.clip((rr-dd)/.9,0,1);C=C*(1-mk[...,None]*.93)+np.array([.60,.50,.33])*mk[...,None]*.93;h=np.maximum(h,mk*np.sqrt(np.clip(1-(dd/rr)**2,0,1))*3.4*min(1,rr/4));rug=rug*(1-mk)+.30*mk
    # tinta derramada perto do pergaminho
    px,py=px2(-.47),py2(.30);dd=np.hypot(xx-px,(yy-py)*1.2)/mm+n2*5+n1*3;mk=np.clip((24-dd)/5,0,1)
    for _ in range(14): a=rng.uniform(0,6.28);r0=rng.uniform(26,70)*mm;dd=np.hypot(xx-px-math.cos(a)*r0,yy-py-math.sin(a)*r0)/mm;mk=np.maximum(mk,np.clip((rng.uniform(.8,3.6)-dd)/.7,0,1))
    C=C*(1-.88*mk)[...,None]+np.array([.012,.010,.018])*.88*mk[...,None];rug-=.10*mk
    nn=nrm(h+fi*.10+n2*.05,.75);Nn[...,0]=Nn[...,0]*.85+nn[...,0];Nn[...,1]=Nn[...,1]*.85-nn[...,1]*-1.
    Image.fromarray((srgb(np.clip(C,0,1))*255+.5).astype(np.uint8)).save(O+'tampo_c.webp',quality=82,method=6);b=np.stack([Nn[...,0]*.5+.5,Nn[...,1]*.5+.5,np.clip(rug,.12,1)],-1);Image.fromarray((np.clip(b,0,1)*255+.5).astype(np.uint8)).save(O+'tampo_n.webp',quality=84,method=6)
    Image.fromarray((srgb(np.clip(C,0,1))*255).astype(np.uint8)).resize((2048,576)).save(MESA+'/prev/tampo.png')
    print({f:os.path.getsize(O+f)//1024 for f in sorted(os.listdir(O)) if f[0] in 'smt'})
