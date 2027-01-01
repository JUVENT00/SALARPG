# Corpo sentado (tronco, bracos, maos). cm. Origem no chao, +Y cima, +Z pra mesa. Tampo em y=76.
import sys
from caminhos import MESA,REPO
from sdf import *
A=lambda *a: np.array(a,np.float64)
TAMPO=76.0
CABECA=A(0.,128.0,7.5); CESC=1.20        # onde fica a origem da cabeca e a escala dela
# braco: cotovelo, punho, direcao da mao (graus em torno de Y; 0 = +Z), lado do polegar
OMBRO=A(22.0,103.5,-4.0)
COT=np.array([[31.5,80.4,16.0],[-31.0,80.2,15.0]])     # esquerda dele (+X), direita (-X)
PUN=np.array([[20.0,80.1,39.5],[-13.5,79.9,37.0]])
MDIR=np.radians(np.array([-16.0,30.0]))                 # esquerda aponta um pouco pra dentro (-X); direita pra dentro (+X)
# dedos no referencial da mao: a (frente), b (lado do polegar), h (altura sobre o tampo)
DED=np.array([
 [[8.9,3.3,4.9],[12.6,4.3,4.9],[14.7,4.8,3.0],[15.8,5.05,1.60]],
 [[9.5,1.10,5.3],[13.6,1.45,5.3],[16.0,1.62,3.3],[17.2,1.70,1.60]],
 [[9.1,-1.20,5.1],[13.0,-1.65,5.0],[15.3,-1.9,3.1],[16.5,-2.02,1.60]],
 [[8.1,-3.35,4.5],[11.2,-4.4,4.2],[13.0,-5.0,2.7],[14.0,-5.3,1.45]],
 [[2.6,2.8,3.3],[5.5,5.4,3.3],[8.0,7.1,2.6],[9.5,7.9,1.60]]])
RD=np.array([[1.58,1.46,1.26,1.22],[1.64,1.52,1.30,1.26],[1.58,1.46,1.26,1.22],[1.44,1.30,1.12,1.08],[1.90,1.64,1.40,1.28]])
@njit(inline='always')
def mao_local(x,y,z,m):
    px=x-PUN[m,0];pz=z-PUN[m,2]; c=math.cos(MDIR[m]);s=math.sin(MDIR[m])
    a=px*s+pz*c           # frente
    l=px*c-pz*s           # lado +X
    b=-l if m==0 else l   # polegar pra dentro
    return a,b,y-TAMPO
@njit(inline='always')
def mao(x,y,z,m):
    a,b,h=mao_local(x,y,z,m)
    # palma
    d=cap(a,b,h,0.0,0.,3.7,8.2,0.1,3.9,2.75,2.7)
    d=smin(d,cap(a,b,h,1.5,1.3,3.5,8.6,2.9,3.7,2.1,1.75),1.2)
    d=smin(d,cap(a,b,h,1.5,-1.2,3.4,7.8,-3.0,3.4,2.0,1.65),1.2)
    d=smin(d,cap(a,b,h,1.2,1.8,2.6,5.4,4.9,2.8,1.9,1.6),1.0)
    for k in range(5):
        q=1e3
        for j in range(3):
            p=DED[k,j];r=DED[k,j+1]
            q=smin(q,cap(a,b,h,p[0],p[1],p[2],r[0],r[1],r[2],RD[k,j],RD[k,j+1]),0.25)
        # no do dedo e almofada da ponta
        p=DED[k,1]; q=smin(q,ell(a,b,h,p[0],p[1],p[2]+0.28,1.15,1.22,1.05),0.5)
        p=DED[k,2]; q=smin(q,ell(a,b,h,p[0],p[1],p[2]+0.18,0.95,1.02,0.85),0.4)
        p=DED[k,3]; q=smin(q,ell(a,b,h,p[0]-0.15,p[1],0.80,1.25,1.05,0.80),0.4)
        d=smin(d,q,0.9 if k<4 else 1.3)
        # tendao nas costas da mao
        if k<4:
            p=DED[k,0]; d=smin(d,cap(a,b,h,2.0,p[1]*0.30,5.75,p[0],p[1],p[2]+1.15,0.28,0.42),0.9)
    return d
@njit(inline='always')
def braco(x,y,z,m):
    s=1.0 if m==0 else -1.0
    c=COT[m];p=PUN[m]
    # antebraco com volume
    d=cap(x,y,z,c[0],c[1],c[2],p[0],p[1],p[2],5.0,3.15)
    mx=c[0]*.68+p[0]*.32;mz=c[2]*.68+p[2]*.32
    d=smin(d,ellr(x,y,z,mx+s*0.9,80.9,mz,4.9,4.6,8.6,0.,math.atan2(p[0]-c[0],p[2]-c[2]),0.),2.5)
    # cotovelo
    d=smin(d,ell(x,y,z,c[0]+s*0.4,c[1]-0.4,c[2]-2.6,4.0,3.9,3.9),2.0)
    return d
@njit(inline='always')
def superior(x,y,z,m):
    s=1.0 if m==0 else -1.0
    c=COT[m]
    d=cap(x,y,z,s*OMBRO[0],OMBRO[1],OMBRO[2],c[0],c[1],c[2],7.4,5.2)
    d=smin(d,ell(x,y,z,s*26.0,93.0,5.5,6.6,9.0,6.8),3.0)
    return d
@njit(inline='always')
def tronco(x,y,z):
    ax=abs(x)
    d=ell(ax,y,z,0,91,-4.5,19.5,22,14.0)
    d=smin(d,ell(ax,y,z,0,68,-3,17.5,20,14.0),6.)
    d=smin(d,ell(ax,y,z,22.0,104.0,-4.2,8.0,7.6,7.8),5.)
    d=smin(d,cap(ax,y,z,0,113,-8,18,107.5,-6,6.0,5.2),5.)
    d=smin(d,ellr(ax,y,z,8.0,97,4.6,10.0,10.0,5.6,0.,0.15,0.),7.)
    d=smin(d,cap(ax,y,z,0,124,-1,0,109,-6.5,6.9,9.4),4.)
    return d
@njit(parallel=True,cache=True)
def campo_maos(P):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x=P[i,0];y=P[i,1];z=P[i,2]; m=0 if x>4.0 else 1
        # as duas maos sao separadas; usa a mais perto
        d0=smin(mao(x,y,z,0),braco(x,y,z,0),1.8);d1=smin(mao(x,y,z,1),braco(x,y,z,1),1.8)
        o[i]=min(d0,d1)
    return o
@njit(parallel=True,cache=True)
def campo_corpo(P):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x=P[i,0];y=P[i,1];z=P[i,2]
        d=tronco(x,y,z)
        for m in range(2):
            d=smin(d,smin(superior(x,y,z,m),braco(x,y,z,m),2.5),3.5)
        o[i]=d
    return o
def garras():
    """malha de cada garra: curva, afina, com estrias; devolve v,f,uv,idx"""
    V=[];F=[];U=[];I=[];off=0
    ns=18;nt=16
    for m in range(2):
        for k in range(5):
            p=DED[k,3];q=DED[k,2]
            fr=np.array([p[0]-q[0],p[1]-q[1],0.]);fr/=np.linalg.norm(fr)
            L=2.75 if k<4 else 2.35
            if k==3: L=2.3
            base=np.array([p[0],p[1],p[2]+0.10])+fr*0.35
            # curva: sai pra frente e desce
            pts=[];tg=[]
            for i in range(ns):
                t=i/(ns-1); ang=math.radians(4-62*t**1.15)
                if i==0: c=base.copy()-fr*0.5
                else: c=pts[-1]+ (fr*math.cos(ang)+np.array([0,0,math.sin(ang)]))*L/(ns-1)
                pts.append(c);tg.append(fr*math.cos(ang)+np.array([0,0,math.sin(ang)]))
            pts=np.array(pts);tg=np.array(tg)
            # ponta encosta no tampo
            dh=pts[-1,2]-0.05; pts[:,2]-=dh*(np.linspace(0,1,ns)**1.3)
            sd=np.array([-fr[1],fr[0],0.])
            for i in range(ns):
                t=i/(ns-1); up=np.cross(tg[i],sd); up*=np.sign(up[2]) or 1
                w=.52*(1-t**1.7)**.75*(1.0 if k<4 else 1.1)+.012; hh=.60*(1-t**1.5)**.8+.012
                for j in range(nt):
                    a=2*math.pi*j/nt; ca=math.cos(a);sa=math.sin(a)
                    # por baixo e mais chato (sulco)
                    r=1.0-(0.28*max(0.,-sa)**2)+0.018*math.sin(a*7+k)
                    c=pts[i]+sd*ca*w*r+up*sa*hh*r
                    V.append(c);U.append((j/nt,t))
            for i in range(ns-1):
                for j in range(nt):
                    a=off+i*nt+j;b=off+i*nt+(j+1)%nt;c=a+nt;d=b+nt
                    F.append((a,b,d));F.append((a,d,c))
            I+= [m*5+k]*(ns*nt); off+=ns*nt
    V=np.array(V);I=np.array(I);m=I//5
    c=np.cos(MDIR)[m];s=np.sin(MDIR)[m]; l=np.where(m==0,-V[:,1],V[:,1])
    W=np.stack([PUN[m,0]+V[:,0]*s+l*c,TAMPO+V[:,2],PUN[m,2]+V[:,0]*c-l*s],1)
    F=np.array(F)
    # orientacao pra fora
    fl=m[F[:,0]]==0
    F[fl]=F[fl][:,::-1]
    return W,F,np.array(U),I
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else .2
    v,f=polygonize(campo_maos,(-42,74.5,4),(42,90,62),h)
    bv,bf=polygonize(campo_corpo,(-44,55,-24),(44,128,48),max(h*3,.6))
    gv,gf,gu,gi=garras()
    np.savez(MESA+'/build/corpo_raw.npz',v=v,f=f,bv=bv,bf=bf,gv=gv,gf=gf,gu=gu,gi=gi)
