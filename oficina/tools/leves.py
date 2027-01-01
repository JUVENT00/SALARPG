# Texturas de 512 pra qualidade média e baixa: quem tem celular simples não precisa baixar as de 1024.
from caminhos import MESA,REPO
import os,glob; from PIL import Image
A=REPO+'/assets/';os.makedirs(A+'p',exist_ok=True);t=0
for f in sorted(glob.glob(A+'[cnsm][0-9]*.webp')):
    im=Image.open(f);im=im.resize((512,512),Image.LANCZOS) if im.width>512 else im;o=A+'p/'+os.path.basename(f);im.save(o,quality=80,method=6);t+=os.path.getsize(o)
for f in('tampo_c','tampo_n'):
    im=Image.open(A+f+'.webp');im.resize((im.width//2,im.height//2),Image.LANCZOS).save(A+'p/'+f+'.webp',quality=82,method=6);t+=os.path.getsize(A+'p/'+f+'.webp');print(f,im.size)
print('leves',t//1024,'KB')
