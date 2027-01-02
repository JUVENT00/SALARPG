# baixa com calma: um por vez, e quando o site pede pra esperar, espera
import urllib.request, urllib.error, time, sys, os
def baixa(url, destino, tenta=12):
    if os.path.exists(destino) and os.path.getsize(destino)>1000: return True
    for i in range(tenta):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'salarpg/1.0'}),timeout=120) as r, open(destino+'.p','wb') as f:
                while (b:=r.read(1<<20)): f.write(b)
            os.replace(destino+'.p',destino); return True
        except urllib.error.HTTPError as e:
            if e.code==404: return False
            t=int(e.headers.get('retry-after') or 20)+2 if e.code in(429,503) else 5; time.sleep(min(t,310))
        except Exception as e: time.sleep(5)
    return False
if __name__=='__main__':
    import json
    ok=0
    for i in range(160):
        n=f'000-{i:03d}'; ok+=baixa(f'https://huggingface.co/datasets/allenai/objaverse/resolve/main/metadata/{n}.json.gz',f'/tmp/caca/meta/{n}.json.gz')
        if i%20==0: print(i,ok,flush=True)
    baixa('https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz','/tmp/caca/paths.json.gz'); print('fim',ok)
