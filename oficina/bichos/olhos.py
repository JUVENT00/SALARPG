import sys; sys.path.insert(0,'/home/claude/bichos')
from testa import *
def cara(n,w=.20,H=640):
    p=faz(n);h=p['W'][:,IO['cabeca']]>.6;V=p['V'][h];c=p['junta']['cabeca'];y=V[:,1];o=(np.abs(V[:,0])<.12);yc=np.percentile(y[o],45);return n,retrato(p,2,cx=(-w,w),cy=(yc-w*.9,yc+w*.9),passo=.01,H=H)
L=[cara(n) for n in sys.argv[2:]];w=max(i.width for _,i in L);S=Image.new('RGB',(w*2,640*(-(-len(L)//2))))
for k,(n,i) in enumerate(L): S.paste(i,(k%2*w,k//2*640));ImageDraw.Draw(S).text((k%2*w+30,k//2*640+4),n,fill='yellow')
S.save(f'/home/claude/bichos/prev/{sys.argv[1]}.jpg',quality=88);print(S.size)
