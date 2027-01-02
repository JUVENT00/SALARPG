# folha de contato por assunto: cada linha é uma busca. uso: busca.py saida.jpg colunas "titulo=regex do nome!regex proibido" ...
import pickle,re,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
R=pickle.load(open('/home/claude/arte/indice.pkl','rb'))
def mini(r):
    for u,_ in sorted(r[10],key=lambda t:abs(t[1]-256))[:2]:
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=12).read())).convert('RGB')
        except Exception: pass
def acha(q,n,fmax=260000,pular=0):
    a,_,b=q.partition('!'); a=re.compile(a,re.I); b=re.compile(b or r'$^',re.I); S=[]
    for r in R:
        if r[4]<=fmax and a.search(r[1]) and not b.search(r[1]+' '+r[2]): S.append(r)
    S.sort(key=lambda r:-r[5]); return S[pular:pular+n]
if __name__=='__main__':
    out,c=sys.argv[1],int(sys.argv[2]); L=[]
    for q in sys.argv[3:]:
        t,_,x=q.partition('='); p=0
        if t[-2:-1]=='+': p=int(t[-1])*c; t=t[:-2]
        L.append((t,acha(x,c,pular=p)))
    F=[r for _,S in L for r in S]
    with ThreadPoolExecutor(16) as ex: im=dict(zip([r[0] for r in F],ex.map(mini,F)))
    w,h=168,112; O=Image.new('RGB',(w*c,(h+13)*len(L)),(18,18,18)); d=ImageDraw.Draw(O)
    for j,(t,S) in enumerate(L):
        for i,r in enumerate(S):
            m=im.get(r[0]); x,y=i*w,j*(h+13)
            if m: m.thumbnail((w,h)); O.paste(m,(x+(w-m.width)//2,y))
            d.text((x+2,y+h),f"{r[0][:5]} {r[3]} {r[4]//1000}k {r[1][:15]}",fill=(255,220,120))
        d.text((3,j*(h+13)+2),t,fill=(120,255,160))
    O.save(out,quality=86); print(O.size,[(t,len(S)) for t,S in L])
