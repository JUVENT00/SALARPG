# Folha de pergaminho rasgada à mão, com borda que emenda nela mesma (vira moldura de qualquer tamanho). uso: python3 papel.py
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
rng=np.random.default_rng(11); T=512; C=96; S=T+2*C
def ruido(b,an=1.0,sem=0,n=T):
    r=np.random.default_rng(sem).standard_normal((n,n)); f=np.fft.fft2(r); ky=np.fft.fftfreq(n)[:,None]*n; kx=np.fft.fftfreq(n)[None]*n; k=np.sqrt((kx*an)**2+(ky/an)**2)+1e-6; g=np.exp(-(k/b[1])**2)*(1-np.exp(-(k/b[0])**2)); o=np.fft.ifft2(f*g).real; return o/o.std()
def linha(b,sem,n=T):
    r=np.random.default_rng(sem).standard_normal(n); f=np.fft.fft(r); k=np.abs(np.fft.fftfreq(n)*n)+1e-6; g=np.exp(-(k/b[1])**2)*(1-np.exp(-(k/b[0])**2)); o=np.fft.ifft(f*g).real; return o/o.std()
y,x=np.mgrid[0:S,0:S].astype(float); xi=((x-C)%T).astype(int); yi=((y-C)%T).astype(int); P=lambda a:a[yi,xi]
# bordas: ondulação larga, mordidas e fiapo
def borda(s): return 2.6*linha((.5,5),s)+1.7*linha((6,22),s+1)+1.0*linha((24,90),s+2)-np.clip(linha((2,9),s+3)-1.5,0,9)*3.4*-1
m=30; bt,bb,be,bd=[borda(k) for k in (100,200,300,400)]
d1=y-(m+np.abs(bt)[xi]*.9); d2=(S-1-y)-(m+np.abs(bb)[xi]*.9); d3=x-(m+np.abs(be)[yi]*.9); d4=(S-1-x)-(m+np.abs(bd)[yi]*.9)
def minimo(*d,k=9.0): D=np.stack(d); return -k*np.log(np.exp(-np.clip(D,-60,200)/k).sum(0))
d=minimo(minimo(d1,d2,k=3),minimo(d3,d4,k=3),k=11)+5; d=d+.9*gaussian_filter(rng.standard_normal((S,S)),1.0)*2
a=np.clip(d/1.6+.5,0,1)
# fibra, mancha, dobra
fib=P(ruido((18,120),2.6,1))*.5+P(ruido((18,120),.38,2))*.5; gra=P(ruido((90,250),1,3)); man=P(ruido((.6,4),1,4)); ma2=P(ruido((3,14),1,5)); alt=fib*.55+gra*.35+ma2*.35
gx=np.gradient(gaussian_filter(alt,.8),axis=1); gy=np.gradient(gaussian_filter(alt,.8),axis=0); luz=(-gx*.6-gy*.8)
base=np.array([214,183,130.])[None,None]; c=np.repeat(np.repeat(base,S,0),S,1)
c*=(1+.040*man+.022*ma2+.016*gra+.020*fib+.085*luz)[...,None]
c=c*(1-np.clip(man-.7,0,2)[...,None]*np.array([.05,.085,.14]))
# borda queimada de velha, e a fibra clara do rasgo
e1=np.exp(-np.clip(d,0,999)/26); e2=np.exp(-np.clip(d,0,999)/7.5); c*=1-e1[...,None]*np.array([.20,.30,.44])*(1+.25*ma2[...,None]); c*=1-e2[...,None]*np.array([.10,.16,.22]); rasgo=np.exp(-((d-1.7)/1.5)**2); c=c*(1-.55*rasgo[...,None])+np.array([236,212,168.])*.55*rasgo[...,None]
# sombra
so=gaussian_filter(np.roll(a,7,0),9)*.62*(1-a); so=np.maximum(so,gaussian_filter(np.roll(a,2,0),2.2)*.55*(1-a)); al=a+so; rgb=c*a[...,None]/np.maximum(al,1e-4)[...,None]+np.array([6,3,1.])*(1-a/np.maximum(al,1e-4))[...,None]
im=Image.fromarray(np.dstack([np.clip(rgb,0,255),np.clip(al,0,1)*255]).round().astype(np.uint8),'RGBA'); im.save('/home/claude/mesa/ui/papel.png')
import os; os.makedirs('/home/claude/salarpg/assets/ui',exist_ok=True); im.save('/home/claude/salarpg/assets/ui/papel.webp',quality=82,method=6,alpha_quality=90)
im.resize((S//2,S//2),Image.LANCZOS).save('/home/claude/salarpg/assets/ui/tira.webp',quality=86,method=6,alpha_quality=90); print({f:os.path.getsize('/home/claude/salarpg/assets/ui/'+f) for f in os.listdir('/home/claude/salarpg/assets/ui')})
fundo=Image.new('RGB',(S,S),(38,24,15)); fundo.paste(im,(0,0),im); fundo.save('/tmp/caca/papel.png')
