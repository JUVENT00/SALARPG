# junta os desenhos dos itens numa folha só: recorta, centra, contorna com tinta escura e deixa a luz mais viva
import json,numpy as np; from PIL import Image,ImageFilter,ImageEnhance
from scipy.ndimage import gaussian_filter,maximum_filter
O=json.load(open('/home/claude/arte/ordem.json')); T=168; C=8; L=-(-len(O)//C); F=Image.new('RGBA',(T*C,T*L))
for k,n in enumerate(O):
    im=Image.open(f'/home/claude/arte/fotos/itens/{n}.png').convert('RGBA'); a=np.asarray(im).astype(float)/255; A=a[...,3]; ys,xs=np.where(A>.06); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; im=im.crop((x0,y0,x1,y1)); w,h=im.size; s=(T-22)/max(w,h); s=min(s,(T-22)/max(w,h)); im=im.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
    c=Image.new('RGBA',(T,T)); c.paste(im,((T-im.width)//2,(T-im.height)//2)); b=np.asarray(c).astype(float)/255; A=b[...,3]; rgb=b[...,:3]
    # detalhe um pouco mais marcado, cor um pouco mais viva
    lo=np.stack([gaussian_filter(rgb[...,i]*A,1.3) for i in range(3)],-1)/np.maximum(gaussian_filter(A,1.3),1e-3)[...,None]; rgb=np.clip(rgb+(rgb-lo)*.55,0,1); g=rgb@[.3,.59,.11]; rgb=np.clip(g[...,None]+(rgb-g[...,None])*1.12,0,1)
    ct=np.clip(gaussian_filter(maximum_filter(A,3),.9)*1.05,0,1); so=np.roll(np.roll(gaussian_filter(A,4.),4,0),2,1)*.62; fundo=np.clip(np.maximum(ct*.92,so),0,1); al=A+(1-A)*fundo; cor=(rgb*A[...,None]+np.array([.07,.035,.015])*((1-A)*fundo)[...,None])/np.maximum(al,1e-4)[...,None]
    F.paste(Image.fromarray((np.dstack([cor,al])*255).clip(0,255).astype(np.uint8)),(k%C*T,k//C*T))
F.save('/home/claude/salarpg/assets/ui/itens.webp',quality=86,method=6,alpha_quality=88); import os; print(F.size,len(O),os.path.getsize('/home/claude/salarpg/assets/ui/itens.webp')//1024,'KB')
v=Image.new('RGB',F.size,(74,50,30)); v.paste(F,(0,0),F); v.save('/home/claude/arte/fi.jpg',quality=88)
