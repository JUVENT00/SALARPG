# Enfeites da parede da direita e da porta: escudo com espadas cruzadas, estandarte com um d20, lampiões acesos, porta de tábua e barris.
import sys; sys.path.insert(0,'/home/claude/mesa/tools')
import numpy as np, math, pickle, os, glob
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
import sala as S
from sala import *
from texturas import lin, srgb, nrm as nrm_tex, ruido, T
OUT='/home/claude/mesa/out_mesa/';os.makedirs(OUT,exist_ok=True)
ARM,PAN=12,16
def texturas_novas():
    le=lambda p,t=None,m='RGB':np.asarray((Image.open(p).convert(m) if t is None else Image.open(p).convert(m).resize(t,Image.LANCZOS)),float)/255
    A=[np.zeros((1024,1024,3)) for _ in range(3)];d_='/home/claude/mesa/tex/modelos/'
    for (pasta,base,a,b) in (('kite_shield','kite_shield_body',0,0),('kite_shield','kite_shield_clamps_trim',0,512),('antique_estoc','antique_estoc',512,0),('wine_barrel_01','wine_barrel_01',512,512)):
        for q,m in enumerate(('diff','nor_gl','arm')): A[q][a:a+512,b:b+512]=le(f'{d_}{pasta}/textures/{base}_{m}_1k.jpg',(512,512))
    def grava(i,cor,n,rug,q=(80,86)):
        Image.fromarray((srgb(np.clip(cor,0,1))*255+.5).astype(np.uint8)).save(f'{OUT}s{i}.webp',quality=q[0],method=6);b=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,rug],-1);Image.fromarray((np.clip(b,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}m{i}.webp',quality=q[1],method=6)
    c=lin(A[0]);c[512:,:512]*=.55;grava(ARM,c*.62,A[1]*2-1,np.clip(A[2][...,1],0,1))
    # estandarte 1024x1024 (meia largura usada: 512x1024 pro pano, resto liso)
    W,H=1024,2048;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);g=255;cx,cy,R=W/2,820,330
    hx=[(cx+R*math.cos(t),cy+R*math.sin(t)) for t in np.linspace(-math.pi/2,1.5*math.pi,7)];tri=[(cx,cy-R*.60),(cx+R*.53,cy+R*.32),(cx-R*.53,cy+R*.32)];L=17
    d.line(hx+[hx[1]],fill=g,width=L+5,joint='curve');d.line(tri+[tri[0],tri[1]],fill=g,width=L,joint='curve')
    for a,b in ((0,0),(0,1),(0,5),(1,1),(1,2),(1,3),(2,3),(2,4),(2,5)): d.line([tri[a],hx[b]],fill=g,width=L-3)
    try: f=ImageFont.truetype('/home/claude/salarpg/letras/grenze-gotisch.woff2',250);
    except Exception as e: print('letra',e);f=ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSerif-Bold.ttf',recursive=True)[0],190)
    d.text((cx,cy+10),'20',font=f,fill=g,anchor='mm')
    for k in range(24): # raios em volta
        a=k*math.pi/12+math.pi/24;r0,r1=R*1.17,R*(1.34 if k%2 else 1.24);d.polygon([(cx+math.cos(a-.030)*r0,cy+math.sin(a-.030)*r0),(cx+math.cos(a)*r1,cy+math.sin(a)*r1),(cx+math.cos(a+.030)*r0,cy+math.sin(a+.030)*r0)],fill=g)
    def espada(x0,y0,x1,y1,w):
        t=np.array([x1-x0,y1-y0],float);l=np.linalg.norm(t);t/=l;n=np.array([-t[1],t[0]]);p=lambda a,b:tuple(np.array([x0,y0])+t*a*l+n*b);d.polygon([p(.26,-w),p(.94,-w*.7),p(1,0),p(.94,w*.7),p(.26,w)],fill=g);d.line([p(.28,0),p(.90,0)],fill=90,width=4);d.line([p(.25,-w*5.4),p(.235,0),p(.25,w*5.4)],fill=g,width=22,joint='curve');d.line([p(.05,0),p(.24,0)],fill=g,width=20);a=p(.03,0);d.ellipse([a[0]-20,a[1]-20,a[0]+20,a[1]+20],fill=g)
    espada(250,1790,774,1325,15);espada(774,1790,250,1325,15)
    for k,y in ((0,150),(1,300)): # nó de corda em cima
        pass
    x=np.linspace(70,W-70,400)
    for ph in (0,math.pi): d.line([(a,205+34*math.sin(a/38+ph)) for a in x],fill=g,width=13)
    for a in np.arange(70+38*math.pi/2,W-70,38*math.pi): d.ellipse([a-9,196,a+9,214],fill=g)
    for b,w in ((40,16),(66,6)): d.line([(b,40),(b,H-10)],fill=g,width=w);d.line([(W-b,40),(W-b,H-10)],fill=g,width=w)
    d.line([(40,48),(W-40,48)],fill=g,width=16)
    M=np.asarray(im.resize((512,1024),Image.LANCZOS),float)/255;h,w=M.shape;y,x=np.mgrid[0:h,0:w]
    tr=le(T+'poly_wool_herringbone/Diffuse.jpg',(512,512),'L');tr=np.tile(tr,(2,1));tr=tr/tr.mean();r1=ruido(1024,1.7,lo=2)[:,:512];r2=ruido(1024,1.,lo=14)[:,:512];gasto=np.clip(.90+.10*r2-.25*np.clip(r1-.8,0,1),.3,1)
    fio=np.sin((x+y)*1.35)*.5+.5;ouro=np.array([.52,.315,.085]);verm=np.array([.175,.020,.018]);C=verm*(tr**1.3)[...,None]*(1+.22*r1+.10*r2)[...,None];q=(M*gasto)[...,None];C=C*(1-q)+ouro*(.62+.50*fio[...,None])*(1+.12*r1)[...,None]*q
    C*=(1-.30*np.clip((y/h-.72)/.28,0,1)**2)[...,None];alt=gaussian_filter(M,1.2)*2.2+fio*M*.5+tr*.35;n=nrm_tex(alt,1.3);X=np.zeros((1024,1024,3));X[...,2]=0;X[:,:512]=C;X[:,512:]=verm*.7;Nn=np.zeros((1024,1024,3));Nn[...,2]=1;Nn[:,:512]=n;rg=np.full((1024,1024),.92);rg[:,:512]=.92-.34*M;grava(PAN,X,Nn,rg,(84,84))
    print({f:os.path.getsize(OUT+f)//1024 for f in os.listdir(OUT) if f.endswith('webp')})
def pecas():
    S.PART.clear();Y=math.pi/2
    # escudo e espadas na parede da direita (olhando pra -x)
    K=gltf('kite_shield');e=.66;zc,yc=-1.25,1.98;base=TRS([SX-.10,yc,zc],-Y,e);off=np.eye(4);off[:3,3]=[-.6790219,-.8346058,-.1325961]
    peca(K['Plane'],base,ARM,420,(.25,.25,.25),'arma',quad=(0,0));peca(K['Plane.016'],base@off,ARM,420,(.20,.17,.14),'arma',quad=(.5,0));peca(K['Plane.020'],base@off,ARM,260,(.20,.17,.14),'arma',quad=(.5,0))
    E=gltf('antique_estoc')['Cylinder.004']
    for s in (1,-1): # lâmina pra cima, cruzadas atrás do escudo
        M=TRS([SX-.055-.012*(s>0),yc-.43,zc+s*.37],-Y,.88,0,s*.66)@TRS([0,0,0],0,1,math.pi/2);M=M@TRS([0,0,0],0,1,0,Y);peca(E,M,ARM,620,(.34,.33,.31),'arma',quad=(0,.5))
    for s in (1,-1): giro([(.001,0),(.011,0),(.011,.05),(.001,.05)],(0,0,0),MET,(.10,.09,.085),8,.1,g='arma');q=S.PART[-1];R=np.array([[0,-1,0],[1,0,0],[0,0,1.]]);q['P']=q['P']@R.T+[SX-.02,yc-.10,zc+s*.235];q['N']=q['N']@R.T
    # estandarte
    zc=.70;w,h=1.02,1.62;nu,nv=29,30;y0=2.56;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);A,B=np.meshgrid(u,v);comp=1-.115*np.abs(A-.5)*2;comp=1.-.13*(1-np.abs(A-.5)*2);am=.010+.030*B**1.2;dob=am*(np.sin(A*17.5+.6+B*.5)+.35*np.sin(A*31+2.+B));P=np.stack([SX-.115+dob*-1,y0-B*h*comp,zc+(A-.5)*w*(1-.035*B)],-1).reshape(-1,3);F=grade(nu,nv);N=normais(P,F)
    if N[:,0].mean()>0: F=F[:,::-1];N=-N
    U=np.stack([A.ravel()*.5*.992+.002,B.ravel()*comp.ravel()],1);add(P,N,U,F,PAN,(.25,.25,.25),grupo='pano');add(P-N*.002,-N,np.stack([.6+A.ravel()*.3,B.ravel()],1),F[:,::-1],PAN,(.12,.12,.12),grupo='pano')
    viga([SX-.10,y0+.012,zc-w*.5-.10],[SX-.10,y0+.012,zc+w*.5+.10],.036,.036,CAS,(.13,.085,.05),.6,seed=3,tosco=.003,nv=5,grupo='arma')
    for s in (1,-1): giro([(.0005,0),(.024,.004),(.030,.024),(.020,.046),(.0005,.056)],(0,0,0),MET,(.42,.26,.10),12,.2,g='arma');q=S.PART[-1];R=np.array([[1,0,0],[0,0,-s],[0,s,0.]]);q['P']=q['P']@R.T+[SX-.10,y0+.012,zc+s*(w*.5+.09)];q['N']=q['N']@R.T
    for z in (zc-.36,zc+.36): tubo([[SX-.01,y0+.05,z],[SX-.07,y0+.055,z],[SX-.105,y0+.036,z],[SX-.115,y0+.008,z]],[.008,.008,.007,.006],6,MET,(.07,.065,.06),esc=.2,g='arma')
    # franja dourada
    for k in range(nu-1):
        for j in range(2):
            a=(k+j*.5)/(nu-1);i=min(nu-2,int(a*(nu-1)));f=a*(nu-1)-i;p=P.reshape(nv,nu,3)[-1,i]*(1-f)+P.reshape(nv,nu,3)[-1,i+1]*f;l=.050+.008*math.sin(k*3.1+j);tubo([p+[0,.006,0],p+[-.003,-l*.5,0],p+[-.001,-l,.002*math.sin(k)]],[.0062,.0070,.0045],4,CER,(.44,.27,.075),esc=.3,g='pano')
    # porta de tabua na parede do fundo
    zp=SZ1-.075;cp=(.150,.092,.052)
    for k in range(6): viga([-.44+k*.176,.03,zp],[-.44+k*.176,2.10,zp],.172,.055,PIS if k%2 else VIG,np.array(cp)*(1+.18*math.sin(k*2.3)),2.,seed=k*3.3,up=(0,0,1),tosco=.004,nv=6,grupo='porta')
    for s in (1,-1): viga([s*.60,0,zp+.005],[s*.60,2.22,zp+.005],.17,.15,VIG,(.155,.105,.068),2.,seed=s+4,up=(0,0,1),nv=7,grupo='porta')
    viga([-.74,2.22,zp+.005],[.74,2.22,zp+.005],.16,.19,VIG,(.155,.105,.068),2.,seed=8,nv=6,grupo='porta')
    for y in (.45,1.68):
        for a,b in ((-.52,.30),): viga([a,y,zp-.036],[b,y,zp-.036],.014,.070,MET,(.060,.055,.052),.5,seed=y,tosco=.0015,nv=6,grupo='porta')
        for x in np.linspace(-.47,.26,5): giro([(.0005,0),(.010,.001),(.0125,.006),(.007,.012),(.0005,.013)],(0,0,0),MET,(.075,.070,.066),8,.1,g='porta');q=S.PART[-1];R=np.array([[1,0,0],[0,0,1],[0,-1,0.]]);q['P']=q['P']@R.T+[x,y,zp-.043];q['N']=q['N']@R.T
    a=np.linspace(0,2*np.pi,15);tubo(np.stack([.40+.052*np.cos(a),1.03+.052*np.sin(a),np.full(15,zp-.055)],1),.0085,6,MET,(.085,.080,.075),esc=.2,g='porta');giro([(.0005,0),(.040,.001),(.036,.010),(.018,.014),(.0005,.030)],(0,0,0),MET,(.075,.07,.066),14,.2,g='porta');q=S.PART[-1];R=np.array([[1,0,0],[0,0,1],[0,-1,0.]]);q['P']=q['P']@R.T+[.40,1.085,zp-.03];q['N']=q['N']@R.T
    # barris
    Ba=gltf('wine_barrel_01')
    def barril(M): 
        peca(Ba['Plane.006'],M,ARM,1150,(.25,.25,.25),'barril',quad=(.5,.5));peca(Ba['DiameterSmall.012'],M,ARM,60,(.25,.25,.25),'barril',quad=(.5,.5));peca(Ba['DiameterSmall.004'],M,ARM,60,(.25,.25,.25),'barril',quad=(.5,.5))
    barril(TRS([2.38,0,3.10],.7,.95));barril(TRS([1.58,0,3.22],2.4,.92));barril(TRS([-2.45,0,3.12],1.1,.95))
    return S.PART[:]
if __name__=='__main__':
    texturas_novas();P=pecas();pickle.dump(P,open('/home/claude/mesa/build/enfeite.pkl','wb'));from collections import Counter;c=Counter()
    for p in P: c[p['g']]+=len(p['F'])
    print(c)
    for g in ('arma','pano','porta','barril'): V=np.concatenate([p['P'] for p in P if p['g']==g]);print(g,V.min(0).round(2),V.max(0).round(2))
