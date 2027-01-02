import urllib.request,json,os,sys; from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'SalaRPG-build/1.0'}
def j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40))
def g(a):
    d=f'/home/claude/arte/hdr/{a}.hdr'
    if os.path.exists(d): return a
    for k in range(4):
        try:
            f=j('https://api.polyhaven.com/files/'+a)['hdri']['4k']['hdr'];b=urllib.request.urlopen(urllib.request.Request(f['url'],headers=H),timeout=300).read();open(d,'wb').write(b);print(a,len(b)//1000000,flush=True);return a
        except Exception as e: print(a,e,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(g,sys.argv[1:]))
