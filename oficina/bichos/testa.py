import sys; sys.path.insert(0,'/home/claude/bichos')
from rig import *; from cena import *; import config, importlib, time, os, pickle
def faz(n,novo=False):
    c=config.C[n];t=time.time();m=limpo(n);m=pesos(m,c['J'],c);p=senta(m,c);print(n,f'{time.time()-t:.0f}s',confere(p),flush=True);return p
if __name__=='__main__':
    L=sys.argv[2:];M=[(n,faz(n)) for n in L];prancha(M,f'/home/claude/bichos/prev/{sys.argv[1]}.jpg')
