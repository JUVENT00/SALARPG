# índice de tudo que é CC BY ou CC0 no Objaverse, pra procurar por palavra sem abrir os 160 arquivos de novo
import gzip,json,glob,pickle
R=[]
for f in sorted(glob.glob('/tmp/caca/meta/*.gz')):
    for u,x in json.load(gzip.open(f)).items():
        if x.get('license') not in('by','cc0') or x.get('isAgeRestricted'): continue
        fc=x.get('faceCount') or 0; li=x.get('likeCount') or 0
        if not 60<fc<900000 or li<2: continue
        th=[(i['url'],i['width']) for i in (x.get('thumbnails') or {}).get('images',[])]
        R.append((u,x.get('name') or '',' '.join(t['name'] for t in x.get('tags') or []).lower(),x['license'],fc,li,x.get('animationCount') or 0,(x.get('user') or {}).get('displayName') or '',(x.get('user') or {}).get('profileUrl') or '',x.get('viewerUrl') or '',th,(x.get('description') or '')[:200]))
pickle.dump(R,open('/home/claude/arte/indice.pkl','wb')); print(len(R))
