# baixa os escolhidos: prefixo do id + pedaço do nome (pra não pegar outro com o mesmo começo)
import pickle,gzip,json,sys,os; sys.path.insert(0,'/tmp/caca'); from baixa import baixa
from concurrent.futures import ThreadPoolExecutor
ITENS='''adaga e1b75 thief
espada_velha 00e52 rusty
espada_velha2 da574 medieval
machado 5038f axe
arco e8c42 bow
arco2 2bc34 bow
cajado be964 stylized wood
cajado2 8d0cb staff
maca 70f78 medieval
alaude ca489 lute
cimitarra 8335d turkish
espada_real 9e393 fantasy
machado_anao 27f3f dwarven
espada_sol 43239 golden
lanca f6107 medieval
couro 2ec72 tunic
peitoral bac83 breastplate
escudo b98b8 medieval
escudo2 2cfd0 viking
escudo_dragao c3c30 dragon
elmo 1603f simple
capa b4fa9 spartan
botas fac9f kirza
anel e21a9 magic
anel2 b2a62 decorated
amuleto f29a9 power
coroa a71f4 old crown
coroa2 a0150 crown
cura 9f6da potion
cura_grande 80eb4 potion
mana ac91e potion
antidoto f9b2d small
elixir 78d41 stylized
fenix 2363d mermaid
veneno 91f70 poison
pao daf48 game
caneca c324d beer
perg_fogo 7450e scroll
perg_luz 73e93 old
perg_raio afc17 treasure
mapa c8f05 old map
chave_ferro a4aca key
chave_rei 99ee9 key
chave_prata d846b old key
sino 897bc bell
cristal cb97c glowing
cristal2 d85fe crystal
cristal3 f20b3 magic
diario 7d941 leather
grimorio 628b8 magic
livro_sol 6269d book
mascara 4b40c venetian
mascara2 1baaa venetian
osso d51e7 horse
cogumelo d6c38 fly
queijo dcfbc cheese
lanterna f0b0e lantern
lanterna2 685ae old lantern
corda 84a8f rope
corda2 cfe6e hempen
moeda d41fe coin
bomba 2148b round
gema 2a214 low
gema2 216c3 gemstone
chifre 01f6a viking
bolsa 2fc8e leather
pena 67771 quill
ovo 2bfee fantasy
ovo2 95f90 dragon
bau 037b0 medieval
cadeado f25f8 free
tocha a3b80 torch'''
MONS='''m_gosma 35fb6 green
m_gosma2 8b44e slime
m_goblin 66dd7 goblin
m_goblin2 a2bca goblin
m_aranha 88f51 pc
m_aranha2 138fb spider
m_aranha3 7dd18 spider
m_esqueleto bd1de skeleton
m_rei a3f7b skeleton lord
m_cogumelo 2ab43 mushroom
m_cogumelo2 74f53 mushroom
m_cogumelo3 d6645 monster
m_sombra a0f01 ghost
m_fantasma 4262d 3december
m_mimico 4e96e mimic
m_mimico2 c6bce mimic
m_armadura 1334b medieval
m_armadura2 0453f undead
m_ente aa60f treant
m_ente2 b3bc6 tree
m_cultista 4ed6f cultist
m_praga 41f7a plague
m_dragao 17c80 cute
m_morcego 8c900 medieval
m_planta 929cf monster
m_troll 86218 troll
m_troll2 bceb1 troll
m_espantalho 451f6 smart
m_gargula cb318 gargoyle
m_verme 8054a death
m_verme2 a3c6b worm
m_bicho 2f91d cute
m_guardiao af832 stylized'''
R=pickle.load(open('/home/claude/arte/indice.pkl','rb')); P=json.load(gzip.open('/tmp/caca/paths.json.gz')); E={}
for l in (ITENS+'\n'+MONS).split('\n'):
    n,i,*q=l.split(' '); q=' '.join(q); c=[r for r in R if r[0].startswith(i) and q in r[1].lower()]
    if len(c)!=1: print('??',l,[(r[0],r[1]) for r in c]); continue
    E[n]=c[0]
json.dump({n:dict(u=r[0],nome=r[1],lic=r[3],f=r[4],an=r[6],autor=r[7],perfil=r[8],url=r[9]) for n,r in E.items()},open('/home/claude/arte/escolhidos.json','w'),indent=0,ensure_ascii=False)
def b(n):
    r=E[n]; d=f'/home/claude/arte/glb/{n}.glb'; ok=baixa('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+P[r[0]],d); print(n,'ok' if ok else 'FALHOU',f"{os.path.getsize(d)/1e6:.1f}MB" if ok else '',r[3],r[4],r[1],'|',r[7],flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(b,E))
print('fim',len(E))
