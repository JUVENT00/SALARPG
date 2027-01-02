# Quem senta na mesa: de onde veio, o que sai fora (arma solta, rabo que atravessa a cadeira) e de que cor é o nome
from collections import namedtuple
import numpy as np
B=namedtuple('B','x0 x1 y0 y1 z0 z1 cx cy cz n mat')
E={
 'lobo':dict(id='3de971',fora=lambda b:(b.cz<-.12 and b.cy<.5 and b.n>1000) or (b.cy<.43 and (b.cx<-.42 or b.cx>.49)) or (b.y1<.36 and b.cy<.34 and abs(b.cx)>.28)),
 'lobox':dict(id='e0d512',fora=lambda b:False,corta=lambda V:(V[:,2]<-.045)&(V[:,1]<.31)),
 'raposa':dict(id='349655',fora=lambda b:b.mat=='T_Staff'),
 'corvo':dict(id='12ed02',fora=lambda b:(b.x0>.28 and b.y0>.7) or (b.z0<-.15 and b.cy<.56 and b.n<400)),
 'sapo':dict(id='97c5be',giro=-90,fora=lambda b:False),
 'sapinha':dict(id='6cb686',fora=lambda b:False),
 'panda':dict(id='6a6c41',fora=lambda b:b.z1<.02 and b.y1>.3 and b.n<2500 and b.y0>.3),
 'coelho':dict(id='09c2cb',fora=lambda b:(b.x0>.085 and b.y1<.47) or b.mat=='lambert2SG',corta=lambda V:V[:,1]<.165),
 'rato':dict(id='f5843c',fora=lambda b:b.x0>.33 or b.n==19,corta=lambda V:(V[:,2]<.055)&(V[:,1]<.235)&(np.abs(V[:,0])<.05)),
 'tartaruga':dict(id='01f8b6',contas=1,fora=lambda b:b.x0>.3 or (b.x0>-.13 and b.z1<-.10 and b.y1<.66)),
 'lagarto':dict(id='3f894a',fora=lambda b:False,corta=lambda V:(V[:,1]<.52)&(np.abs(V[:,0])<.085)&(V[:,2]<.105-.25*(V[:,1]-.45))),
 'gato':dict(id='e9e54b',fora=lambda b:False),
 'javali':dict(id='e6ad9f',fora=lambda b:b.mat=='Material.010'),
 'touro':dict(id='d56124',fora=lambda b:b.cz<-.08 and b.cy<.35 and abs(b.cx)<.03 and b.n>200),
 'mestre':dict(id='2caff2',fora=lambda b:b.z0>.2 and b.y0>.7),
}
