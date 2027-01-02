# Peças de couro, bronze e vidro da interface da partida: moldura de livro, encaixe de item, carta, argola de retrato e barra de vida.
# Tudo é relevo de verdade: desenha a altura, tira a inclinação, e acende com uma vela no alto à esquerda. uso: python3 couro.py
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates, distance_transform_edt as EDT
D='/home/claude/salarpg/assets/ui/'; LE='/home/claude/mesa/tex/brown_leather/'
def ruido(n,b,sem,m=None):
    m=m or n; r=np.random.default_rng(sem).standard_normal((n,m)); f=np.fft.fft2(r); k=np.hypot(np.fft.fftfreq(n)[:,None]*n,np.fft.fftfreq(m)[None]*m)+1e-6; o=np.fft.ifft2(f*np.exp(-(k/b[1])**2)*(1-np.exp(-(k/b[0])**2))).real; return o/o.std()
def le(f,n,rep=1.): im=Image.open(LE+f).convert('RGB').resize((int(n*rep),)*2,Image.LANCZOS); a=np.asarray(im).astype(float)/255; return a
def acende(h,cor,rug,met,esc=1.,amb=.42,L=(-.48,-.66,.58)):
    """h em pixels; cor linear-ish 0..1; devolve cor iluminada"""
    gx=np.gradient(h,axis=1)*esc; gy=np.gradient(h,axis=0)*esc; n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); L=np.array(L)/np.linalg.norm(L); nl=np.clip((n*L).sum(2),0,1); H=L+[0,0,1]; H=H/np.linalg.norm(H); nh=np.clip((n*H).sum(2),0,1); p=2/np.maximum(rug,.05)**2; s=nh**p*(p+2)/8*.16; met=np.asarray(met,float)
    oc=np.clip(1-(G(h,5)-h)*.10*esc,.35,1.25); dif=(amb+nl*1.05)*oc; r=cor*dif[...,None]*(1-met*.45)[...,None]+(cor*met[...,None]+(1-met)[...,None]*.5)*s[...,None]*np.array([1.,.86,.62])
    # metal reflete a sala: claro em cima, escuro no meio, brasa embaixo
    ry=n[...,1]; am=np.where(ry<0,.34+.9*np.clip(-ry,0,1),.18+.45*np.clip(ry,0,1)**2); return r+cor*(met*am*.9)[...,None]*np.array([1.,.82,.55])
rr=lambda x,y,cx,cy,w,h,r: np.minimum(np.maximum(np.abs(x-cx)-w+r,np.abs(y-cy)-h+r),0)+np.hypot(np.maximum(np.abs(x-cx)-w+r,0),np.maximum(np.abs(y-cy)-h+r,0))-r
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grava(rgb,a,nome,tam,q=84): im=Image.fromarray(np.dstack([np.clip(rgb,0,1)*255,np.clip(a,0,1)*255]).round().astype(np.uint8),'RGBA').resize(tam,Image.LANCZOS); im.save(D+nome,quality=q,method=6,alpha_quality=90); return im
BRONZE=np.array([.62,.40,.17])
def sujeira(h,cor,sem,f=1.): n=ruido(h.shape[0],(3,40),sem,h.shape[1]); fundo=np.clip((G(h,3)-h)*.9,0,1); return cor*(1-.62*fundo*f)[...,None]*(1+.07*n)[...,None]+np.array([.05,.10,.07])*(np.clip(fundo*1.2+n*.06-.12,0,1)*.30*f)[...,None]
# ---------------- moldura de couro com costura e cantoneira
def couro():
    T=448;C=224;S=T+2*C;y,x=np.mgrid[0:S,0:S].astype(float);yi=((y-C)%T).astype(int);xi=((x-C)%T).astype(int);P=lambda a:a[yi,xi]
    lt=P(le('Diffuse.jpg',T));lh=P(le('Displacement.jpg',T)[...,0]);m=16;d=-rr(x,y,S/2-.5,S/2-.5,S/2-m,S/2-m,46);d+=1.3*P(ruido(T,(2,14),3))+.5*P(ruido(T,(20,90),4))
    h=ss(0,26,d)*13+lh*9-ss(50,58,d)*2.2*(1-ss(58,66,d));a=np.clip(d/2+.5,0,1);tom=np.array([.25,.125,.060]);cor=tom*(.55+1.05*lt/lt.mean((0,1)));vel=ss(34,0,d);cor=cor*(1+.30*vel[...,None])+np.array([.10,.05,.02])*vel[...,None]*.5;rug=np.full((S,S),.48)
    # costura: ponto inclinado, com o couro afundando em volta
    passo=T/16.;r0=39.;lado=np.minimum.reduce([y,S-1-y,x,S-1-x]);hor=np.minimum(y,S-1-y)<np.minimum(x,S-1-x);s=np.where(hor,x,y);q=((s-C)%passo)-passo/2;perp=d-r0;comp=np.abs(q+perp*.28);pt=np.clip(1-np.maximum(comp/9.2,np.abs(perp)/3.9)**2.2,0,1);va=np.exp(-((perp/7.)**2))*(.5+.5*np.exp(-((comp-10)/3.5)**2)*1.6);livre=1-((np.maximum(np.abs(x-S/2),0)>S/2-C+30)&(np.maximum(np.abs(y-S/2),0)>S/2-C+30));h=h-va*3.0*livre+np.sqrt(pt)*6.2*livre;fio=pt*livre>.06;trama=.84+.16*np.sin((q*1.2+perp*2.6)*1.15);cor=np.where(fio[...,None],np.array([.78,.62,.38])*trama[...,None],cor);rug=np.where(fio,.7,rug);met=np.zeros((S,S))
    # cantoneira de bronze: folha de três pontas com rebite
    for sx in (0,1):
        for sy in (0,1):
            u=(x if not sx else S-1-x)-m;v=(y if not sy else S-1-y)-m;th=np.arctan2(v,u);r=np.hypot(u,v);bor=150+26*np.cos((th-np.pi/4)*6)+10*np.cos((th-np.pi/4)*12);f=np.minimum(bor-r,np.minimum(d-3,np.minimum(u,v)+40));k=ss(0,8,f);hh=h*.15+k*12+ss(10,15,f)*-3.2+ss(15,21,f)*3.2;vo=np.zeros_like(h)
            for ang,rc,ra in ((np.pi/4,92,20),(np.pi/12*1.15,118,12),(np.pi/2-np.pi/12*1.15,118,12)):
                du=u-np.cos(ang)*rc;dv=v-np.sin(ang)*rc;e=np.hypot(du,dv);vo+=np.clip(1-(e/ra)**2,0,1)**.5*ra*.42-np.exp(-((e-ra-2)/2.4)**2)*2.4
            tr=np.abs(np.sin(r*.115+np.cos((th-np.pi/4)*6)*1.1));vo+=(ss(.0,.35,tr)-1)*2.2*ss(22,30,f)*(r>40);hh=hh+vo*ss(14,24,f);mk=f>0;h=np.where(mk,np.maximum(hh,h*0),h-np.exp(-np.clip(-f,0,99)/6)*3.);cor=np.where(mk[...,None],BRONZE,cor*(1-.45*np.exp(-np.clip(-f,0,99)/9))[...,None]);met=np.where(mk,1,met);rug=np.where(mk,.34,rug)
    cor=np.where(met[...,None]>.5,sujeira(h,cor,8),cor);h=G(h,.7);c=acende(h,cor,rug,met,.62,amb=.40);so=G(np.roll(a,8,0),12)*.66*(1-a);al=a+so;c=np.clip(c,0,1)**.92*a[...,None]/np.maximum(al,1e-4)[...,None]+np.array([.02,.01,.0])*(1-a/np.maximum(al,1e-4))[...,None];grava(c,al,'couro.webp',(S//2,S//2),80)
    lc=le('Diffuse.jpg',512);lh=le('Displacement.jpg',512)[...,0];cc=acende(np.tile(lh,(1,1))*10,tom*.72*(.55+1.05*lc/lc.mean((0,1))),np.full((512,512),.5),np.zeros((512,512)),.62,amb=.44);Image.fromarray((np.clip(cc,0,1)*255).astype(np.uint8)).resize((256,256),Image.LANCZOS).save(D+'couro_fundo.webp',quality=80,method=6)
# ---------------- encaixe do item: couro afundado com beirada batida
def slot():
    S=288;y,x=np.mgrid[0:S,0:S].astype(float);d=-rr(x,y,S/2-.5,S/2-.5,S/2-8,S/2-8,30);d+=.7*ruido(S,(2,16),5);lh=le('Displacement.jpg',S)[...,0];lt=le('Diffuse.jpg',S);h=ss(0,9,d)*6-ss(13,34,d)*15+lh*6;a=np.clip(d/2+.5,0,1);cor=np.array([.20,.105,.055])*(.5+1.0*lt/lt.mean((0,1)))*(1-.42*ss(16,60,d))[...,None];cor=cor*(1+.9*ss(14,4,d)[...,None]);c=acende(G(h,.8),cor,np.full((S,S),.5),np.zeros((S,S)),.7,amb=.42);so=ss(70,16,d)*ss(10,20,d);c*=(1-.42*so*(1-(x+y)/(2*S)))[...,None];grava(c,a,'slot.webp',(144,144),80)
# ---------------- argola de bronze pro retrato
def argola():
    S=384;y,x=np.mgrid[0:S,0:S].astype(float);u=x-S/2+.5;v=y-S/2+.5;r=np.hypot(u,v);th=np.arctan2(v,u);R=164.;e=np.abs(r-R);k=np.clip(1-(e/22)**2,0,1);h=np.sqrt(k)*17;h+=np.where(e<13,np.sin(th*34+(r-R)*.20)*1.9*(1-(e/13)**2),0);h-=np.exp(-((e-15)/1.8)**2)*2.2;cor=np.tile(BRONZE,(S,S,1)).astype(float);a=np.clip((22-e)/2+.3,0,1)
    for i in range(4):
        an=np.pi/4+i*np.pi/2;q=np.hypot(u-np.cos(an)*R,v-np.sin(an)*R);b=np.clip(1-(q/21)**2,0,1);h=np.where(q<21,np.maximum(h*.3+np.sqrt(b)*21,0),h-np.exp(-((q-23)/2.5)**2)*3);a=np.maximum(a,np.clip((21-q)/2+.3,0,1))
    cor=sujeira(h,cor,9);c=acende(G(h,.8),cor,np.full((S,S),.30),np.ones((S,S)),.62,amb=.34);de=np.clip((R-16-r)/20,0,1);so=np.exp(-np.clip(R-20-r,0,99)/13)*(r<R-10)*.72;al=np.maximum(a,so);al=np.maximum(al,G(np.roll(a,5,0),6)*.6);c=c*a[...,None]/np.maximum(al,1e-4)[...,None];grava(np.clip(c,0,1)**.9,al,'argola.webp',(192,192),82)
# ---------------- barra: canaleta de bronze e o líquido
def barra():
    W,H=640,96;y,x=np.mgrid[0:H,0:W].astype(float);d=-rr(x,y,W/2-.5,H/2-.5,W/2-5,H/2-5,40);h=ss(0,8,d)*9-ss(13,20,d)*13;h+=np.where((d>2)&(d<14),np.sin(x*.19+y*.19)*1.0,0);a=np.clip(d/2+.5,0,1)
    for cx in (30,W-31): q=np.hypot(x-cx,y-H/2+.5);b=np.clip(1-(q/25)**2,0,1);h=np.where(q<25,np.sqrt(b)*20+4-np.exp(-((q-12)/2.)**2)*3,h)
    cor=sujeira(h,np.tile(BRONZE,(H,W,1)).astype(float),10);fundo=ss(15,21,d)*(np.hypot(x-30,y-H/2)>25)*(np.hypot(x-W+31,y-H/2)>25);cor=cor*(1-fundo)[...,None]+np.array([.045,.03,.025])*fundo[...,None];c=acende(G(h,.8),cor,np.full((H,W),.32),1-fundo,.62,amb=.34);c*=(1-.5*fundo*ss(52,20,y))[...,None];grava(np.clip(c,0,1)**.92,a*(1-fundo*.16),'barra.webp',(320,48),84)
    W,H=512,64;y,x=np.mgrid[0:H,0:W].astype(float);n=ruido(H*8,(1,10),12)[:H,:W];n=ruido(W,(1,12),12)[:H];n2=ruido(W,(8,46),13)[:H]
    for nome,b,t in (('sangue.webp',(.56,.035,.03),(1.,.30,.16)),('mana.webp',(.05,.14,.50),(.30,.66,1.))):
        b,t=np.array(b),np.array(t);v=y/H;k=np.clip(.47+.12*n+.04*n2+.30*(.5-np.abs(v-.42))*1.4,0,1);c=b*(.55+.75*k)[...,None]+t*(np.clip(k-.62,0,1)*1.1)[...,None]
        for cx,cy,rr_ in np.random.default_rng(3).random((34,3))*[W,H*.6,4.2]+[0,H*.25,1.4]: q=np.hypot(((x-cx+W/2)%W)-W/2,y-cy);c+=t*(np.exp(-((q-rr_)/.9)**2)*.30+np.exp(-((q)/rr_)**2)*.06)[...,None]
        c+=np.array([1,.95,.85])*(np.exp(-((v-.20)/.075)**2)*.42*(.75+.25*n))[...,None];c*=(1-.55*ss(.62,1.,v))[...,None];Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((256,32),Image.LANCZOS).save(D+nome,quality=84,method=6)
# ---------------- carta de item, uma por raridade
def cartas():
    W,H=576,800;y,x=np.mgrid[0:H,0:W].astype(float);d=-rr(x,y,W/2-.5,H/2-.5,W/2-10,H/2-10,44);pap=np.asarray(Image.open('/home/claude/mesa/ui/papel.png').convert('RGB')).astype(float)/255;p=pap[120:600,120:600];p=np.asarray(Image.fromarray((p*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(float)/255;lh=np.tile(le('Displacement.jpg',576)[...,0],(2,1))[:H,:W];lt=np.tile(le('Diffuse.jpg',576),(2,1,1))[:H,:W]
    for i,(c0,bri) in enumerate((((.46,.33,.20),0),((.10,.30,.56),.8),((.38,.13,.55),1.),((.78,.45,.06),1.25)),1):
        c0=np.array(c0);a=np.clip(d/2+.5,0,1);jan=-rr(x,y,W/2-.5,282,W/2-66,200,30);pla=-rr(x,y,W/2-.5,548,W/2-50,46,22);txt=-rr(x,y,W/2-.5,678,W/2-62,78,16);h=ss(0,12,d)*12+lh*6;cor=np.array([.25,.135,.07])*(.5+1.05*lt/lt.mean((0,1)));met=np.zeros((H,W));rug=np.full((H,W),.48)
        fi=np.exp(-((d-27)/3.4)**2);h+=fi*5;met=np.maximum(met,(fi>.35)*1.);cor=np.where((fi>.35)[...,None],BRONZE if i!=4 else np.array([.86,.60,.20]),cor)
        for D_,pr_ in ((jan,20),(pla,15),(txt,12)): # molduras de metal em volta de cada janela
            an=np.clip(1-(np.abs(D_+pr_*.5)/(pr_*.62))**2,0,1);mk=an>0;h=np.where(mk,h*.4+np.sqrt(an)*pr_*.75+np.where(np.abs(D_+pr_*.5)<pr_*.34,np.sin((x+y)*.22)*.8,0),h);cor=np.where(mk[...,None],BRONZE if i!=4 else np.array([.90,.64,.22]),cor);met=np.where(mk,1,met);rug=np.where(mk,.30,rug);h=np.where(D_>0,h*.2-4,h)
        cor=np.where(met[...,None]>.5,sujeira(h,cor,20+i),cor)
        for cx,cy,rd in ((W/2-.5,76,24),(66,484,14),(W-67,484,14)): # pedra da raridade
            q=np.hypot(x-cx,(y-cy)*(1. if rd<20 else .92));an=np.clip(1-((q-rd-4)/6.)**2,0,1);h=np.where(q<rd+10,6+np.sqrt(an)*8,h);cor=np.where((q<rd+10)[...,None],BRONZE,cor);met=np.where(q<rd+10,1,met);g=q<rd;h=np.where(g,8+np.sqrt(np.clip(1-(q/rd)**2,0,1))*rd*.72,h);cor=np.where(g[...,None],c0*1.15,cor);met=np.where(g,.18,met);rug=np.where(g,.12,rug)
        c=acende(G(h,.9),cor,rug,met,.60,amb=.38);f=np.hypot((x-W/2)/250,(y-282)/210);fd=c0*(.16+.95*np.exp(-(f*1.25)**2)*(1+.3*bri))[...,None]*(1+.10*ruido(H,(1.5,14),30+i)[:H,:W])[...,None]
        if bri: th=np.arctan2(y-292,x-W/2);ra=np.clip(np.sin(th*11+ruido(H,(1,5),40)[:H,:W]*.5),0,1)**3*np.exp(-(f*1.15)**2)*.34*bri;fd+=(c0*1.6+.12)*ra[...,None]
        m=ss(-1,2,jan)[...,None];som=(1-.62*np.exp(-np.clip(jan,0,99)/11))[...,None];c=c*(1-m)+fd*som*m
        for D_ in (pla,txt): m=ss(-1,2,D_)[...,None];c=c*(1-m)+p*(1.02-.42*np.exp(-np.clip(D_,0,99)/9))[...,None]*m
        for cx,cy,rd in ((W/2-.5,76,24),(66,484,14),(W-67,484,14)): q=np.hypot(x-cx+rd*.28,y-cy+rd*.34);c+=np.exp(-(q/(rd*.24))**2)[...,None]*.75;q=np.hypot(x-cx,y-cy);c+=c0*(np.exp(-(q/(rd*2.1))**2)*.35*bri)[...,None]
        grava(np.clip(c,0,1)**.94,a,f'carta{i}.webp',(W//2,H//2),80)
if __name__=='__main__':
    couro();slot();argola();barra();cartas();print({f:os.path.getsize(D+f)//1024 for f in sorted(os.listdir(D))})
