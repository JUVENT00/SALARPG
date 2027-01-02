# junta quem fez cada modelo usado nos itens, monstros e cenas: assets/creditos.json e a parte do CREDITOS.md
import json,re,sys
sys.path.insert(0,'/home/claude/arte')
from minis_cfg import *
import minis_cfg, cenas
R='/home/claude/salarpg/'; E=json.load(open('/home/claude/arte/escolhidos.json'))
I=json.load(open('/home/claude/arte/litens.json')); P=json.load(open('/home/claude/arte/lm.json'))
NO=json.load(open('/home/claude/arte/nomes.json'))
M=next(v for k,v in vars(minis_cfg).items() if isinstance(v,dict) and 'goblin' in v and isinstance(v['goblin'],dict))
nome_item=lambda i:NO['i'].get(i,i)
nome_mon=lambda i:NO['m'].get(i,i)
uso={}
def usa(m,q):
    uso.setdefault(m,[]); 
    if q and q not in uso[m]: uso[m].append(q)
for x in I: usa(x['m'],nome_item(x['n']))
for k,x in M.items(): usa(x['m'],nome_mon(k))
for c in cenas.C:
    for f in c.get('figs',[]): usa(f['m'],'' if f['m'] in uso and uso[f['m']] else 'cena pintada')
for x in (P if isinstance(P,list) else []):
    if x.get('m'): usa(x['m'],'')
falta=[m for m in uso if m not in E]; assert not falta,falta
ruins=[(m,E[m]['lic']) for m in uso if E[m]['lic'] not in('by','cc0')]; assert not ruins,ruins
L=[]
for m,q in uso.items():
    e=E[m]; L.append(dict(o=', '.join(q) or 'cena pintada',t=e['nome'],a=e['autor'],p=e['perfil'],u=e['url'],l=e['lic']))
# mesmo modelo usado com dois nomes vira uma linha só
J={}
for x in L:
    k=x['u']
    if k in J: J[k]['o']=', '.join(dict.fromkeys((J[k]['o']+', '+x['o']).split(', ')))
    else: J[k]=x
L=sorted(J.values(),key=lambda x:x['o'].lower())
bg=sorted({c['bg'] for c in cenas.C if c.get('bg')})
json.dump(dict(modelos=L,fundos=bg),open(R+'assets/creditos.json','w'),ensure_ascii=False,separators=(',',':'))
esc=lambda t:t.replace('|','\\|').replace('[','(').replace(']',')')
t=f"""## Itens, monstros e cenas pintadas

{len(L)} modelos do [Sketchfab](https://sketchfab.com/), na licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br) (os marcados com CC0 são de uso livre). **Todos foram modificados:** viraram ícone, carta, retrato, miniatura reduzida ou figura dentro de uma cena pintada.

| No jogo | Modelo | Autor |
| --- | --- | --- |
"""+'\n'.join(f"| {esc(x['o'])} | [{esc(x['t'])}]({x['u']}){' (CC0)' if x['l']=='cc0' else ''} | [{esc(x['a'])}]({x['p']}) |" for x in L)+f"""

Os lugares das cenas vêm de panoramas do [Poly Haven](https://polyhaven.com/) (CC0): {', '.join(f'[{b}](https://polyhaven.com/a/{b})' for b in bg)}.

"""
s=open(R+'CREDITOS.md').read(); a='<!-- itens -->\n'; b='<!-- /itens -->\n'
if a in s: s=s[:s.index(a)]+a+t+b+s[s.index(b)+len(b):]
else: s=s.replace('## A sala\n',a+t+b+'\n## A sala\n',1)
open(R+'CREDITOS.md','w').write(s); print(len(L),'modelos',len(bg),'fundos'); print(t[:1500])
