# leva os bichos prontos pro repositorio: malha espremida e duas texturas
import sys,os,subprocess; from PIL import Image
D='/home/claude/salarpg/assets/rpg/';os.makedirs(D,exist_ok=True);B='/home/claude/bichos/build/'
NOME={'lobox':'xama'}
L=sys.argv[1:] or [n for n in os.listdir(B) if os.path.exists(f'{B}{n}/{n}.json')]
for n in sorted(L):
    o=NOME.get(n,n);print(subprocess.run(['node','empacota_bicho.mjs',B+n,n,f'{D}{o}.bin'],cwd='/home/claude/salarpg',capture_output=True,text=True).stdout.strip(),end=' ')
    Image.open(f'{B}{n}/c.png').convert('RGB').save(f'{D}{o}_c.webp',quality=84,method=6);Image.open(f'{B}{n}/n.png').convert('RGB').save(f'{D}{o}_n.webp',quality=82,method=6);print('cor',os.path.getsize(f'{D}{o}_c.webp')//1024,'relevo',os.path.getsize(f'{D}{o}_n.webp')//1024)
