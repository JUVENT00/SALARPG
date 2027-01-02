# transforma o cenário cru em ilustração pintada: pincelada que segue a forma, névoa, brilho de vela e cor de clima
import sys,os,numpy as np,math; from PIL import Image
from numba import njit,prange
from scipy.ndimage import gaussian_filter,map_coordinates,zoom
sys.path.insert(0,'/home/claude/arte'); from cenas import C
W,H=1280,720; D='/home/claude/arte/cenas/'
@njit(parallel=True,cache=True,fastmath=True)
def kuwa(I,cs,sn,an,raio,q):
    """pincel: cada ponto pega a média do lado mais liso em volta, num oval virado pra direção do traço"""
    h,w,_=I.shape;O=np.zeros_like(I);N=8;zeta=2./raio;eta=.58;PI=math.pi;s22=math.sin(PI/8);c22=math.cos(PI/8)
    for y in prange(h):
        m=np.zeros((8,4));s=np.zeros((8,3));W_=np.zeros(8)
        for x in range(w):
            m[:]=0;s[:]=0;a=raio*min(2.,max(.5,(1.+an[y,x])/1.));b=raio*max(.35,1./(1.+an[y,x]));co=cs[y,x];si=sn[y,x];mx=int(math.sqrt(a*a*co*co+b*b*si*si));my=int(math.sqrt(a*a*si*si+b*b*co*co))
            for j in range(-my,my+1):
                yy=min(h-1,max(0,y+j))
                for i in range(-mx,mx+1):
                    vx=(co*i+si*j)/a;vy=(-si*i+co*j)/b;d=vx*vx+vy*vy
                    if d>1.: continue
                    xx=min(w-1,max(0,x+i));vx*=2.;vy*=2.;sm=0.
                    vxx=zeta-eta*vx*vx;vyy=zeta-eta*vy*vy;z=max(0.,vy+vxx);W_[0]=z*z;z=max(0.,-vx+vyy);W_[2]=z*z;z=max(0.,-vy+vxx);W_[4]=z*z;z=max(0.,vx+vyy);W_[6]=z*z
                    px=.70710678*(vx-vy);py=.70710678*(vx+vy);vxx=zeta-eta*px*px;vyy=zeta-eta*py*py;z=max(0.,py+vxx);W_[1]=z*z;z=max(0.,-px+vyy);W_[3]=z*z;z=max(0.,-py+vxx);W_[5]=z*z;z=max(0.,px+vyy);W_[7]=z*z
                    for k in range(8): sm+=W_[k]
                    if sm<=0.: continue
                    g=math.exp(-3.125*d)/sm;c0=I[yy,xx,0];c1=I[yy,xx,1];c2=I[yy,xx,2]
                    for k in range(8):
                        wk=W_[k]*g;m[k,0]+=c0*wk;m[k,1]+=c1*wk;m[k,2]+=c2*wk;m[k,3]+=wk;s[k,0]+=c0*c0*wk;s[k,1]+=c1*c1*wk;s[k,2]+=c2*c2*wk
            t=0.;o0=0.;o1=0.;o2=0.
            for k in range(8):
                if m[k,3]<=1e-9: continue
                r=m[k,0]/m[k,3];g_=m[k,1]/m[k,3];b_=m[k,2]/m[k,3];v=abs(s[k,0]/m[k,3]-r*r)+abs(s[k,1]/m[k,3]-g_*g_)+abs(s[k,2]/m[k,3]-b_*b_);f=1./(1.+(255.*v)**(.5*q));o0+=r*f;o1+=g_*f;o2+=b_*f;t+=f
            if t>0: O[y,x,0]=o0/t;O[y,x,1]=o1/t;O[y,x,2]=o2/t
            else: O[y,x]=I[y,x]
    return O
def traco(I,sig=2.2):
    g=I@[.3,.59,.11];gx=np.gradient(g,axis=1);gy=np.gradient(g,axis=0);e=gaussian_filter(gx*gx,sig);f=gaussian_filter(gx*gy,sig);h=gaussian_filter(gy*gy,sig);l=np.sqrt(np.maximum((e-h)**2+4*f*f,1e-12));l1=.5*(e+h+l);l2=.5*(e+h-l);th=.5*np.arctan2(2*f,e-h)+np.pi/2;return np.cos(th),np.sin(th),np.where(l1+l2>1e-9,(l1-l2)/(l1+l2+1e-9),0)
def pincel(I,r,q=7.):
    c,s,a=traco(I);return kuwa(I.astype(np.float64),c,s,a,float(r),q)
rg=np.random.default_rng(5)
def ruido(f,oit=4,sem=0):
    r=np.zeros((H,W));a=.5;g=np.random.default_rng(sem)
    for k in range(oit): n=g.random((int(f*2**k*H/W)+3,int(f*2**k)+3));z=zoom(n,(H/(n.shape[0]-2),W/(n.shape[1]-2)),order=3)[:H,:W];r+=a*z;a*=.5
    return (r-r.min())/(r.max()-r.min())
def cerdas(I,am):
    """marca da cerda: um grão arrastado na direção do traço, que pega a luz de lado"""
    c,s,_=traco(I,5.);n=gaussian_filter(np.random.default_rng(9).random((H,W)),.8);Y,X=np.mgrid[0:H,0:W].astype(float);t=np.zeros((H,W));px,py=X.copy(),Y.copy()
    for k in range(13):
        t+=map_coordinates(n,[py,px],order=1,mode='reflect');ix=np.clip(px,0,W-1).astype(int);iy=np.clip(py,0,H-1).astype(int);px+=c[iy,ix]*1.5;py+=s[iy,ix]*1.5
    t=(t-t.mean())/t.std();d=np.gradient(gaussian_filter(t,.7),axis=0)+np.gradient(gaussian_filter(t,.7),axis=1);return np.clip(1+d*am,.72,1.3)
L=lambda f:np.asarray(Image.open(f)).astype(float)/255
def faz(c):
    n=c['n'];k=c['clima'];Y,X=np.mgrid[0:H,0:W];u=X/W;v=Y/H;asp=W/H
    B=L(f'{D}cru/{n}_fundo.png')[...,:3];B=B*(1-k.get('escuro',0)) ;tem=os.path.exists(f'{D}cru/{n}_bon.png');P=pincel(B,7)
    if k.get('mesa'): # a mesa de madeira embaixo das coisas da carta
        t=Image.open('/home/claude/mesa/tex/oak_wood_planks/Diffuse.jpg').convert('RGB').resize((1024,1024));T=(np.asarray(t).astype(float)/255)**1.5;f=720/2/math.tan(math.radians(20));pi_=math.radians(-16);yy=(H/2-Y-.5)/f;xx=(X+.5-W/2)/f;dy=yy*math.cos(pi_)+math.sin(pi_);dz=-(math.cos(pi_)-yy*math.sin(pi_));q=dy<-.02;z=np.where(q,.62/np.maximum(-dy,.02),9);wx=xx*z;wz=dz*z;cx=(wx*.9%1)*1023;cz=((wz*.9)%1)*1023;S=np.stack([map_coordinates(T[...,i],[cz,cx],order=1,mode='wrap') for i in range(3)],-1);lz=np.exp(-(((wx-.45)/.75)**2+((wz+1.1)/.65)**2));S=S*(.10+1.5*lz[...,None])*np.array([1.,.72,.45]);m=np.clip((-dy-.02)/.10,0,1)*np.clip((3.2-z)/1.2,0,1);P=P*(1-m[...,None])+S*m[...,None]
    I=P
    if tem:
        b=L(f'{D}cru/{n}_bon.png');so=gaussian_filter(L(f'{D}cru/{n}_som.png')[...,3],7.);A=b[...,3];I=I*(1-.56*so[...,None]*np.clip(1-A,0,1)[...,None]);cor=b[...,:3];cheio=cor*A[...,None]+I*(1-A[...,None]);pin=pincel(cheio,3.2,9.);am=np.clip(gaussian_filter(A,1.2)*1.4,0,1)[...,None];I=I*(1-am)+pin*am
    if 'agua' in k:
        y0=int(k['agua']*H);dy=np.arange(H)-y0;re=np.clip(y0-dy*1.02,0,H-1);on=np.sin(dy[:,None]*.62/(1+dy[:,None]*.012)+ruido(9,2,3)*9)*(1.5+np.maximum(dy,0)[:,None]*.045);sx=np.clip(X+on,0,W-1);R=np.stack([map_coordinates(I[...,i],[np.repeat(re[:,None],W,1),sx],order=1) for i in range(3)],-1);m=np.clip((dy[:,None]+5)/10.,0,1)*np.ones((1,W));R=R*np.array([.62,.78,.80]);li=np.clip(np.sin(dy[:,None]*.9/(1+np.maximum(dy,0)[:,None]*.01)+ruido(14,3,8)*14)-.82,0,1)*.5;I=I*(1-m[...,None])+(R*.9+li[...,None]*np.array([.5,.7,.7])*.35)*m[...,None]
    if 'teia' in k: # fios de teia pegando a luz
        from PIL import ImageDraw
        im=Image.new('L',(W*2,H*2));d=ImageDraw.Draw(im);g=np.random.default_rng(4)
        for cx,cy,R_,nr in ((1900,330,620,19),(360,240,520,17),(1240,120,360,15)):
            an=np.sort(g.random(nr)*2*np.pi);an=an+np.linspace(0,.1,nr);p=[(cx+math.cos(a)*R_*(.75+.5*g.random()),cy+math.sin(a)*R_*.8*(.75+.5*g.random())) for a in an]
            for q in p: d.line([(cx,cy),q],fill=120,width=2)
            for j in range(3,26):
                f=(j/26)**1.15;pt=[(cx+(q[0]-cx)*f*(1+.03*g.random()),cy+(q[1]-cy)*f*(1+.03*g.random())) for q in p]
                for a_,b_ in zip(pt,pt[1:]+pt[:1]): mx=(a_[0]+b_[0])/2*.94+cx*.06;my=(a_[1]+b_[1])/2*.94+cy*.06;d.line([a_,(mx,my),b_],fill=int(95*(1-f*.45)),width=2)
        w=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float)/255;w=w*(.25+.9*ruido(5,3,2));tam=1. if not tem else np.clip(1.15-gaussian_filter(A,1.5),0,1);I=I+(w*tam)[...,None]*np.array([.62,.72,.95])*.62
    # névoa
    fo,fc=k.get('nevoa',(0,(0,0,0)));nv=ruido(5,5,len(n));ga=np.exp(-((v-.60)/.26)**2)*.8+.25;m=np.clip(fo*2.2*ga*(nv*1.5-.25),0,.85)
    if tem: m=m*(1-.62*np.clip(A,0,1))
    I=I*(1-m[...,None])+np.array(fc)/255*m[...,None]
    if 'raios' in k:
        px,py=k['raios'];g=np.clip(I@[.3,.59,.11]-.34,0,1)+.0;ac=np.zeros((H,W));N=46
        for i in range(N): f=i/N*.72;ac+=map_coordinates(g,[Y+(py*H-Y)*f,X+(px*W-X)*f],order=1,mode='nearest')*(1-i/N)
        I=I+np.clip(ac/N*1.1,0,1)[...,None]*np.array(k['luz'])/255*.62
    for (hx,hy,hr,hc,hf) in k.get('halo',[]): d=np.sqrt(((u-hx)*asp)**2+(v-hy)**2)/hr;I=I+(np.exp(-d*d*2.4)*hf*.55*(.8+.4*nv))[...,None]*np.array(hc)/255
    if 'lua' in k: hx,hy,hr=k['lua'];d=np.sqrt(((u-hx)*asp)**2+(v-hy)**2);q=np.clip((hr-d)/.004,0,1)*(.86+.22*ruido(26,3,6));livre=1. if not tem else 1-A;I=I*(1-(q*livre)[...,None])+(q*livre)[...,None]*np.array([.95,.97,1.])
    # cor de clima: sombra puxa pra um lado, luz puxa pro outro
    I=np.clip(I,0,2.5);I=I/(1+np.maximum(I-.72,0)*.62);g=np.clip(I@[.3,.59,.11],0,1);I=g[...,None]+(I-g[...,None])*k.get('sat',1.);f=k['forca'];s=np.array(k['sombra'])/255;l=np.array(k['luz'])/255;t=np.clip(g,0,1)**.8;tom=(s*(1-t)[...,None]+l*t[...,None]);tom=tom*(g/np.maximum(tom@[.3,.59,.11],1e-3))[...,None];I=I*(1-f*.62)+tom*f*.62+s*(1-t)[...,None]**3*.20
    I=pincel(np.clip(I,0,1),2.6,8.);I=I*cerdas(I,.085)[...,None];bl=np.stack([gaussian_filter(np.clip(I[...,i]-.62,0,1),16) for i in range(3)],-1);I=I+bl*.9
    d=np.sqrt(((u-.5)*1.02)**2+((v-.5)*.98)**2);I=I*(1-np.clip((d-.34)/.42,0,1)**1.7*.62)[...,None];g=np.clip(I,0,1);g=g+(g-gaussian_filter(g,(1.4,1.4,0)))*.5;I=np.clip((g-.5)*1.07+.5,0,1);return I
if __name__=='__main__':
    so=sys.argv[1:]
    for c in C:
        if so and c['n'] not in so: continue
        if not os.path.exists(f"{D}cru/{c['n']}_fundo.png"): print('sem foto',c['n']);continue
        im=Image.fromarray((faz(c)*255).astype(np.uint8)).resize((1024,576),Image.LANCZOS);im.save(f"{D}{c['n']}.png");print(c['n'],end=' ',flush=True)
