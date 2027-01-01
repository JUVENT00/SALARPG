# Tira o retrato de cada bicho e junta numa tira só. uso: python3 caras.py
import subprocess,os
from PIL import Image
N={'lobo':(-.15,25,0),'raposa':(.0,24,0),'corvo':(-.03,22,0),'sapo':(-.02,23,0),'panda':(-.04,22,0),'coelho':(-.04,25,0),'rato':(-.03,23,0),'tartaruga':(-.05,19,0),'lagarto':(-.05,21,.02),'gato':(-.07,25,0),'javali':(-.16,27,0),'touro':(-.03,24,0),'xama':(-.06,25,0),'mestre':(.0,19,0)}
pares='|'.join(f'/tmp/caca/cara_{n}.png' for n in N); urls='|'.join(f'teste.html?foto=cara{10 if n=="mestre" else 2}&so=2:{"lobo" if n=="mestre" else n}&q=alta&t=3&hud=0&dy={a}&fov={f}&dx={x}{"" if n=="mestre" else "&mestre=0"}' for n,(a,f,x) in N.items())
r=subprocess.run(['node','testes/foto.mjs',pares,urls,'384','384'],cwd='/home/claude/salarpg',env={**os.environ,'SEP':'|','ESPERA':'200000'},capture_output=True,text=True,timeout=500); print(len([l for l in r.stdout.splitlines() if l.startswith('/tmp')]),'retratos',r.stderr[-300:])
L=128; S=Image.new('RGB',(L*len(N),L))
for i,n in enumerate(N): S.paste(Image.open(f'/tmp/caca/cara_{n}.png').convert('RGB').resize((L,L),Image.LANCZOS),(i*L,0))
S.save('/home/claude/salarpg/assets/ui/caras.webp',quality=86,method=6); print(os.path.getsize('/home/claude/salarpg/assets/ui/caras.webp'))
V=Image.new('RGB',(7*260,520))
for i,n in enumerate(N): V.paste(Image.open(f'/tmp/caca/cara_{n}.png').convert('RGB').resize((260,260)),(i%7*260,i//7*260))
V.save('/tmp/caca/caras.jpg',quality=90)
