import sys,os,subprocess; from PIL import Image
B='/home/claude/arte/minis/';D='/home/claude/salarpg/assets/rpg/monstros/';os.makedirs(D,exist_ok=True)
for n in sorted(sys.argv[1:] or [n for n in os.listdir(B) if os.path.exists(f'{B}{n}/{n}.json')]):
    print(subprocess.run(['node','empacota_mini.mjs',B+n,n,f'{D}{n}.bin'],cwd='/home/claude/salarpg',capture_output=True,text=True).stdout.strip(),end=' ')
    im=Image.open(f'{B}{n}/c.png');im.save(f'{D}{n}_c.webp',quality=84,method=6,exact=True);Image.open(f'{B}{n}/n.png').convert('RGB').save(f'{D}{n}_n.webp',quality=80,method=6);print('cor',os.path.getsize(f'{D}{n}_c.webp')//1024,'relevo',os.path.getsize(f'{D}{n}_n.webp')//1024)
