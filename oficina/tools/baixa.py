from caminhos import MESA,REPO
import urllib.request,json,os,sys,concurrent.futures as cf
H={'User-Agent':'SalaRPG-build/1.0'}
def j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40))
def tex(a,res='2k',maps=('Diffuse','nor_gl','arm','Displacement')):
    d=MESA+f'/tex/{a}';os.makedirs(d,exist_ok=True)
    f=j('https://api.polyhaven.com/files/'+a);r=[]
    for m in maps:
        if m not in f: r.append(m+'?');continue
        k=f[m][res]['jpg'] if 'jpg' in f[m][res] else f[m][res]['png']
        p=f'{d}/{m}.{"jpg" if "jpg" in f[m][res] else "png"}'
        if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(k['url'],headers=H),timeout=120).read())
        r.append(m)
    return a,r
def modelo(a,res='2k'):
    d=MESA+f'/tex/modelos/{a}';os.makedirs(d,exist_ok=True)
    f=j('https://api.polyhaven.com/files/'+a)['gltf'][res]['gltf']
    L=[(f['url'],os.path.basename(f['url']))]+[(v['url'],k) for k,v in f['include'].items()]
    for u,k in L:
        p=os.path.join(d,k);os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read())
    return a
if __name__=='__main__':
    T=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else []
    Mo=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else []
    with cf.ThreadPoolExecutor(5) as ex:
        for x in [ex.submit(tex,a) for a in T]+[ex.submit(modelo,a) for a in Mo]:
            try: print(x.result(),flush=True)
            except Exception as e: print('ERRO',e,flush=True)
