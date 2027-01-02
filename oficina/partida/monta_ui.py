import os,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
N='gosma goblin chefe aranha fantasma ente guardiao planta esqueleto mimico armadura gargula rei praga dragao espantalho troll lama verme'.split(); T=160; C=5; L=4; F=Image.new('RGB',(T*C,T*L),(30,18,10)); Y,X=np.mgrid[0:T,0:T]/T
COR=dict(fantasma=(20,64,74),rei=(70,16,18),praga=(52,26,74),guardiao=(20,62,52),ente=(70,58,20),planta=(44,22,64),dragao=(84,46,16),gosma=(24,60,30),gargula=(26,38,70),armadura=(40,40,66),esqueleto=(36,34,58))
for i,n in enumerate(N):
    c=np.array(COR.get(n,(74,46,22)),float)/255; d=np.hypot(X-.5,Y-.42); bg=c*(1.5*np.exp(-(d/.42)**2)+.22)[...,None]; g=gaussian_filter(np.random.default_rng(i).random((T,T)),2.2); g=(g-g.mean())/g.std(); bg=bg*(1+.10*g[...,None])
    b=np.asarray(Image.open(f'fotos/caras/{n}.png').convert('RGBA').resize((T,T),Image.LANCZOS)).astype(float)/255; A=b[...,3:]; so=gaussian_filter(b[...,3],5)[...,None]; im=bg*(1-.55*so); im=im*(1-A)+b[...,:3]*A; v=1-np.clip((np.hypot(X-.5,Y-.5)-.36)/.30,0,1)**1.5*.6; im=im*v[...,None]
    F.paste(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)),(i%C*T,i//C*T))
F.save('/home/claude/salarpg/assets/ui/monstros.webp',quality=84,method=6); D='/home/claude/salarpg/assets/cenas/'; os.makedirs(D,exist_ok=True); s=0
import sys; sys.path.insert(0,'/home/claude/arte'); from cenas import C as CE
for c in CE: im=Image.open(f"cenas/{c['n']}.png").convert('RGB'); im.save(f"{D}{c['n']}.webp",quality=78,method=6); s+=os.path.getsize(f"{D}{c['n']}.webp")
print('monstros',os.path.getsize('/home/claude/salarpg/assets/ui/monstros.webp')//1024,'KB; cenas',s//1024,'KB em',len(CE))
