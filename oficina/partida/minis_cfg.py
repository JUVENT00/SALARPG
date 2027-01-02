# quem é quem entre as miniaturas: altura na mesa em metros, giro, pose
from mini import *
C={
 'gosma':dict(m='m_gosma',h=.105,tema='terra',rb=.066,rug=.22),
 'goblin':dict(m='m_goblin',h=.135,tema='terra'),
 'chefe':dict(m='m_goblin2',h=.150,tema='terra',giro=-15,rb=.070),
 'aranha':dict(m='m_aranha2',h=.066,tema='terra',ganho=1.7,rb=.074,tri=3000),
 'fantasma':dict(m='m_fantasma',h=.135,tema='terra',sobe=4.2,rb=.050,rug=.35),
 'ente':dict(m='m_ente',h=.205,tema='terra',an=0,t=.5,alfa=1,tri=3300),
 'guardiao':dict(m='m_ente2',h=.240,tema='terra',ganho=1.25,tri=3200,brilho=1.6),
 'planta':dict(m='m_planta',h=.185,tema='terra',tri=3200),
 'esqueleto':dict(m='m_esqueleto',h=.165,tema='pedra',an=0,t=10,ganho=1.25),
 'mimico':dict(m='m_mimico',h=.125,tema='pedra'),
 'armadura':dict(m='m_armadura2',h=.185,tema='pedra',tri=3200,ganho=1.2),
 'gargula':dict(m='m_gargula',h=.175,tema='pedra',giro=70,ganho=1.3),
 'rei':dict(m='m_rei',h=.225,tema='pedra',an=0,t=3.2,ganho=1.55,tri=3200),
 'praga':dict(m='m_praga',h=.215,tema='terra',an=0,t=1.2,tri=3200,ganho=1.1,fora=('09_-',)),
 'dragao':dict(m='m_dragao',h=.100,tema='pedra',rb=.066),
 'espantalho':dict(m='m_espantalho',h=.200,tema='terra',rb=.050,ganho=1.1),
 'troll':dict(m='m_troll2',h=.225,tema='terra',an=0,t=1.,tri=3200,ganho=1.1),
 'lama':dict(m='m_troll',h=.190,tema='terra',tri=3000),
 'verme':dict(m='m_verme2',h=.070,tema='terra',an=0,t=1.,giro=-60,rb=.074),
}
for c in C.values():
    c['h']*=1.28
    if 'rb' in c: c['rb']*=1.22
if __name__=='__main__':
    for n in sys.argv[1:] or C:
        try: faz(n,C[n])
        except Exception as e:
            import traceback;print('FALHOU',n,repr(e)[:300]);traceback.print_exc()
