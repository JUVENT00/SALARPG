import sys; sys.path.insert(0,'/home/claude/bichos')
from assa import *
L=sys.argv[2:];W=430;S=Image.new('RGB',(W*4,W*(-(-len(L)//2))))
for k,n in enumerate(L):
    m=leve(n)
    for i,v in enumerate(('frente','quina')):
        c,a,f=cena.VS[v]
        if n in('mestre','raposa','gato','javali','coelho','lobox'): c=[c[0]*1.15,c[1]+.08,c[2]*1.15];a=[a[0],a[1]+.12,a[2]]
        S.paste(cena.foto(m,c,a,f,W,W,trono=n=='mestre'),((k%2*2+i)*W,k//2*W))
    ImageDraw.Draw(S).text((k%2*2*W+5,k//2*W+4),n,fill='yellow')
S.save(f'/home/claude/bichos/prev/{sys.argv[1]}.jpg',quality=90)
