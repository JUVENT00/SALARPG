# Cabeca do lobo, esculpida como campo implicito. Unidade: cm. +Y cima, +Z focinho, +X esquerda dele.
import sys
from caminhos import MESA,REPO
from sdf import *
A=lambda *a: np.array(a,np.float64)
# --- perfis do focinho ao longo de Z
ZT =A(-1., 1.5, 3.2, 4.8, 6.8, 9.3, 11.8, 13.4, 14.5,15.2)
YT =A(4.6, 3.75,2.95,2.10,1.42,0.92,0.62,0.45, 0.20,-0.4)      # linha de cima (cana do nariz)
YB =A(-3.1,-3.2,-3.35,-3.55,-3.8,-4.1,-4.50,-4.60,-4.42,-3.7)   # labio de cima
WT =A(5.6, 5.0, 4.35, 3.80,3.28,2.95,2.85,2.50,1.95,0.7)      # meia largura
ZJ =A(-5.0,-2.0, 1.0, 4.0, 7.0,10.0,12.2,13.3,14.0)
YJT=A(-2.0,-2.4,-2.9,-3.3,-3.6,-3.85,-4.12,-4.30,-4.55)
YJB=A(-6.9,-7.3,-7.0,-6.6,-6.35,-6.25,-6.2,-5.95,-5.15)
WJ =A(4.9, 4.8, 4.2, 3.3, 2.65,2.25,2.02,1.6,0.35)
EYE=A(3.62,1.50,2.95); ER=1.36
EYAW=math.radians(21); EPIT=math.radians(-2); EROLL=math.radians(21)

@njit(inline='always')
def loft(x,y,z,ZA,YTa,YBa,Wa,p,z0,z1):
    zz=clamp(z,z0,z1)
    yt=interp(zz,ZA,YTa);yb=interp(zz,ZA,YBa);w=interp(zz,ZA,Wa)
    cy=(yt+yb)*.5;h=(yt-yb)*.5
    a=abs(x)/w;b=abs(y-cy)/h
    r=(a**p+b**p)**(1.0/p)
    m=min(w,h)
    d=(r-1.0)*m*0.92
    dz=max(z0-z,z-z1)
    if dz>0: return math.sqrt(max(d,0)**2+dz*dz) if d>0 else max(d,dz)
    return max(d,dz)

@njit(inline='always')
def eye_local(x,y,z):
    # x ja espelhado (>=0)
    X=x-EYE[0];Y=y-EYE[1];Z=z-EYE[2]
    c=math.cos(EYAW);s=math.sin(EYAW); X,Z=c*X-s*Z,s*X+c*Z      # gira em Y
    c=math.cos(EPIT);s=math.sin(EPIT); Y,Z=c*Y+s*Z,-s*Y+c*Z
    c=math.cos(EROLL);s=math.sin(EROLL); X,Y=c*X+s*Y,-s*X+c*Y   # canto de fora mais alto
    return X,Y,Z

EB=A(5.0,4.4,-5.0); ET=A(7.9,13.9,-5.4)
@njit(inline='always')
def ear_field(x,y,z):
    # referencial da orelha: v ao longo, u atravessado, w normal da frente (aberta pra frente e pra fora)
    vx=ET[0]-EB[0];vy=ET[1]-EB[1];vz=ET[2]-EB[2];H=L3(vx,vy,vz);vx/=H;vy/=H;vz/=H
    yaw=math.radians(30)
    nx=math.sin(yaw);ny=0.02;nz=math.cos(yaw)
    d=nx*vx+ny*vy+nz*vz; nx-=d*vx;ny-=d*vy;nz-=d*vz;l=L3(nx,ny,nz);nx/=l;ny/=l;nz/=l
    ux=vy*nz-vz*ny;uy=vz*nx-vx*nz;uz=vx*ny-vy*nx
    px=x-EB[0];py=y-EB[1];pz=z-EB[2]
    v=(px*vx+py*vy+pz*vz)/H; u=px*ux+py*uy+pz*uz; w=px*nx+py*ny+pz*nz
    vv=clamp(v,-0.3,1.0)
    t=clamp(vv,0.,1.)
    W=3.35*math.sqrt(max(1e-4,1.0-t**1.9))*(0.96+0.12*math.sin(math.pi*clamp(t*1.15,0.,1.)))
    W=max(W,0.25)
    u=u-0.25*t*t
    curl=0.150*(1.0-0.45*t)
    wc=w-curl*u*u*(1.10 if u>0 else 0.95) - 0.30*math.sin(math.pi*t) + 1.2*max(0.,0.28-t)*1.3
    edge=math.sqrt(max(0.,1-(u/W)**2)) if abs(u)<W else 0.0
    th=mix(0.62,0.24,sstep(0.,0.95,t))*(0.62+0.38*edge)
    du=abs(u)-W
    dw=abs(wc)-th
    dv=max(-0.3-v,v-1.0)*H
    r=0.16
    a=max(du+r,0.);b=max(dw+r,0.);c=max(dv+r,0.)
    d=math.sqrt(a*a+b*b+c*c)+min(max(du,max(dw,dv))+r,0.)-r
    return d*0.80,u/W,v,wc

@njit(inline='always')
def head_one(x0,y0,z0):
    # assimetria leve
    x=x0+0.10*vnoise(x0*.16,y0*.16,z0*.16,3); y=y0+0.10*vnoise(x0*.16,y0*.16,z0*.16,7); z=z0
    sx=1.0 if x>=0 else -1.0
    ax=abs(x)
    # cranio
    d=ell(ax,y,z,0,1.3,-4.6,6.5,5.5,7.2)
    d=smin(d,ell(ax,y,z,0,3.45,-0.9,4.9,3.2,4.9),2.2)
    # focinho de cima
    mz=loft(ax,y,z,ZT,YT,YB,WT,2.5,-1.0,15.2)
    d=smin(d,mz,1.7)
    # cana do nariz: aresta macia dos dois lados
    d=smin(d,cap(ax,y,z,0.50,1.62,5.0,0.42,0.22,12.6,0.85,0.75),0.9)
    # almofada do bigode
    d=smin(d,ellr(ax,y,z,1.85,-2.35,11.9,1.45,1.7,2.9,0.0,0.06,0.0),0.9)
    # sobrancelha (osso) pesa em cima do olho
    d=smin(d,cap(ax,y,z,1.75,3.66,3.25,4.6,3.35,1.55,0.78,0.50),1.7)
    d=smin(d,ell(ax,y,z,5.0,2.3,-1.2,1.5,1.9,2.6),1.6)
    # zigomatico
    d=smin(d,cap(ax,y,z,4.7,-1.0,2.2,6.9,-1.0,-2.4,1.2,1.7),1.6)
    d=smin(d,cap(ax,y,z,6.9,-1.0,-2.4,6.4,1.0,-6.2,1.7,1.7),1.9)
    # bochecha / masseter
    d=smin(d,ellr(ax,y,z,4.9,-3.5,-1.8,2.6,3.8,4.4,0.25,0.1,0.0),2.0)
    # mandibula: junta macia atras, vinco na frente
    mj=loft(ax,y,z,ZJ,YJT,YJB,WJ,2.3,-5.0,14.0)
    d=smin(d,mj,mix(0.25,2.0,sstep(5.0,1.5,z)))
    # recheio entre os dois (sem buraco)
    d=smin(d,loft(ax,y,z,ZJ,YJT+1.2,YJT-1.2,WJ*0.95,2.3,-4.0,13.9),0.35)
    # labio: aba de cima cai um pouco por fora
    d=smin(d,cap(ax,y,z,3.25,-3.45,4.3,2.72,-3.72,7.6,0.20,0.34),0.9)
    d=smin(d,cap(ax,y,z,2.72,-3.72,7.6,2.25,-4.1,12.6,0.34,0.36),0.9)
    # vinco da boca por deslocamento (sem furo)
    ym=interp(z,ZT,YB)-0.18
    fr=sstep(2.2,5.0,z)
    ymc=ym+mix(0.9,0.0,sstep(2.2,5.5,z))
    g=(y-ymc)/0.17
    d=d+0.30*fr*math.exp(-g*g)+0.10*fr*math.exp(-g*g*0.12)
    # pescoco
    d=smin(d,cap(ax,y,z,0,-1.0,-8.0,0,-15.0,-13.0,6.8,9.0),3.0)
    # sulco da testa
    d=d+0.38*math.exp(-(ax/0.55)**2)*sstep(5.0,3.2,z)*sstep(-3.5,-0.5,z)*(1.0 if y>2 else 0.0)
    # ---- orbita e palpebras
    d=smax(d,-ell(ax,y,z,EYE[0]+0.15,EYE[1]-0.05,EYE[2]+0.9,1.75,1.30,1.5),1.1)
    X,Y,Z=eye_local(ax,y,z)
    r=L3(X,Y,Z)
    d=smin(d,r-(ER+0.25),0.8)
    # prega de cima e bolsa de baixo
    d=smin(d,cap(X,Y,Z,-1.0,1.02,0.95,1.15,1.02,0.70,0.22,0.16),0.7)
    d=smin(d,cap(X,Y,Z,-0.9,-1.18,0.70,0.8,-1.22,0.60,0.15,0.12),0.7)
    d=max(d,-(r-(ER+0.025)))          # oco do globo
    hx=clamp((X+0.02)/1.46,-1.25,1.25)
    yu= 0.70*(1-abs(hx)**2.3)*(1.0-0.16*hx)
    yl=-0.56*(1-abs(hx)**2.0)*(1.0+0.24*hx)
    op=max(Y-yu,yl-Y)
    if abs(hx)>=1.0: op=max(op,(abs(hx)-1.0)*1.5)
    if Z>0: d=smax(d,-op*0.85,0.11)
    # canto interno desce em direcao ao focinho
    if Z>-0.3:
        d=smax(d,-cap(X,Y,Z,-1.38,-0.10,0.62,-2.05,-0.46,0.70,0.12,0.04),0.14)
    if Z>0: d=smin(d,ell(X,Y,Z,-1.42,-0.20,0.62,0.30,0.17,0.22),0.10)
    # ---- orelha
    e,eu,ev,ew=ear_field(ax,y,z)
    d=smin(d,e,mix(1.9,0.25,sstep(0.05,0.45,ev)))
    # fundo da concha
    d=smax(d,-ell(ax,y,z,5.95,6.2,-3.35,1.25,2.0,1.15),0.7)
    return d

@njit(inline='always')
def nose_one(x0,y0,z0):
    x=abs(x0);y=y0;z=z0
    # almofada: larga em cima, afina pra baixo, frente quase reta
    d=ell(x,y,z,0,-0.52,14.50,1.50,1.20,1.45)
    d=smin(d,cap(x,y,z,0.0,0.02,14.62,1.02,-0.12,14.52,0.60,0.56),0.45)
    d=smin(d,ell(x,y,z,1.02,-0.62,14.62,0.74,0.80,1.10),0.45)
    d=smax(d,x*0.80-(y+0.52)*0.60-1.36,0.45)
    d=smax(d,z-15.70+0.10*(y+0.35)*(y+0.35)+0.05*x*x,0.40)
    d=smin(d,cap(x,y,z,0.0,-1.40,14.72,0.0,-2.35,14.70,0.50,0.22),0.40)
    d=smin(d,cap(x,y,z,0.0,-2.2,14.70,0.0,-4.2,14.55,0.17,0.13),0.24)
    # asa da narina: um rolinho que abraca o furo por fora e por cima
    d=smin(d,cap(x,y,z,0.50,-0.10,15.28,1.22,-0.30,15.02,0.25,0.26),0.16)
    d=smin(d,cap(x,y,z,1.22,-0.30,15.02,1.50,-0.78,14.55,0.26,0.20),0.16)
    # narina em virgula: furo perto do meio e rasgo que foge pro lado e pra tras
    n=cap(x,y,z,0.66,-0.62,16.1,0.58,-0.66,14.0,0.33,0.24)
    n=smin(n,cap(x,y,z,0.82,-0.74,15.8,1.28,-0.96,15.15,0.24,0.17),0.14)
    n=smin(n,cap(x,y,z,1.28,-0.96,15.15,1.66,-0.94,14.35,0.17,0.09),0.10)
    d=smax(d,-n,0.10)
    # sulco do meio, da ponta do nariz ate o labio
    d=smax(d,-cap(x,y,z,0,-0.05,15.78,0,-1.55,15.30,0.085,0.11),0.10)
    d=smax(d,-cap(x,y,z,0,-1.55,15.30,0,-4.2,14.74,0.10,0.07),0.10)
    return d

@njit(parallel=True,cache=True)
def head_field(P):
    n=P.shape[0];o=np.empty(n)
    for i in prange(n):
        o[i]=head_one(P[i,0],P[i,1],P[i,2])
    return o
@njit(parallel=True,cache=True)
def nose_field(P):
    n=P.shape[0];o=np.empty(n)
    for i in prange(n): o[i]=nose_one(P[i,0],P[i,1],P[i,2])
    return o
@njit(parallel=True,cache=True)
def head_aux(P):
    # 0: distancia ate a borda da palpebra  1: vinco da boca (0..1)  2: dentro da orelha (frente) 3: v da orelha 4: u da orelha 5: dist ao nariz 6: distancia ao centro do olho 7: d orelha
    n=P.shape[0];o=np.zeros((n,8))
    for i in prange(n):
        x=abs(P[i,0]);y=P[i,1];z=P[i,2]
        X,Y,Z=eye_local(x,y,z); r=L3(X,Y,Z)
        hx=clamp((X+0.02)/1.46,-1.25,1.25)
        yu= 0.70*(1-abs(hx)**2.3)*(1.0-0.16*hx); yl=-0.56*(1-abs(hx)**2.0)*(1.0+0.24*hx)
        op=max(Y-yu,yl-Y)
        if abs(hx)>=1.0: op=max(op,(abs(hx)-1.0)*1.5)
        if Z<0: op=9.
        o[i,0]=op; o[i,6]=r
        ym=interp(z,ZT,YB)-0.18; fr=sstep(2.2,5.0,z); ymc=ym+mix(0.9,0.0,sstep(2.2,5.5,z))
        o[i,1]=fr*math.exp(-((y-ymc)/0.34)**2)
        e,eu,ev,ew=ear_field(x,y,z)
        o[i,2]=ew;o[i,3]=ev;o[i,4]=eu;o[i,7]=e
        o[i,5]=nose_one(P[i,0],y,z)
    return o
LO=(-12.5,-17,-19);HI=(12.5,18.5,17)
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else 0.25
    v,f=polygonize(head_field,LO,HI,h)
    nv,nf=polygonize(nose_field,(-3,-4,11.5),(3,1.5,17),h*0.5)
    np.savez(MESA+'/build/cabeca_raw.npz',v=v,f=f,nv=nv,nf=nf)
