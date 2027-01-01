# Cadeiras de madeira viva: pes e colunas de galho, encosto entalhado, assento gasto. cm, +Z pra mesa.
import sys
from caminhos import MESA,REPO
from sdf import *
M=np.load(MESA+'/build/motivos.npz');MOT=[M[k] for k in M.files]
@njit(inline='always')
def amos(a,u,v):
    n=a.shape[0]; x=clamp(u,0.,.9999)*(n-1);y=clamp(v,0.,.9999)*(n-1);i=int(x);j=int(y);fx=x-i;fy=y-j
    return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
@njit(inline='always')
def galho(x,y,z,P,R,n):
    d=1e9
    for i in range(n-1): d=smin(d,cap(x,y,z,P[i,0],P[i,1],P[i,2],P[i+1,0],P[i+1,1],P[i+1,2],R[i],R[i+1]),1.2)
    return d
@njit(parallel=True,cache=True)
def campo(P,mot,G,GR,GN,top,larg,alt,sem):
    n=P.shape[0];o=np.empty(n);ng=G.shape[0]
    for q in prange(n):
        x=P[q,0];y=P[q,1];z=P[q,2]
        nb=.55*vnoise(x*.16,y*.10,z*.16,sem)+.22*vnoise(x*.5,y*.16,z*.5,sem+1)
        fib=.10*vnoise(x*1.5,y*.14,z*1.5,sem+2)
        d=1e9
        for k in range(ng): d=smin(d,galho(x,y,z,G[k],GR[k],GN[k])+nb*.55+fib*1.6+.22*math.sin(y*.55+x*.2+k)*.4,1.5)
        # assento gasto
        a=larg*.5+1.2; wx=abs(x)/(a*(.90+.10*sstep(-22.,14.,z))); wz=abs(z-.5)/23.5
        r=(wx**5.5+wz**5.5)**(1/5.5); conc=2.1*math.exp(-((x/15.)**2+((z+2)/14.)**2))+.35*math.exp(-((abs(x)-9.)/6.)**2-((z-12)/9.)**2)
        ds=max((r-1.)*19.,abs(y-43.2+.25*nb)-2.5); ds=smax(ds,y-(45.6-conc+nb*.18+fib*.5),1.1)
        d=smin(d,ds,.9)
        # encosto: tabua curva entalhada
        u=x/(larg*.5);y0=57.;y1=alt
        zc=-26.2-(y-45.)*.085-2.6*(1-u*u)+.0
        bord=y1+ top*(1-u*u)*7.5+2.0*math.cos(u*5.2)+1.2*vnoise(x*.2,1.,2.,sem+5)
        baixo=y0-3.0*(1-u*u)+1.0*math.cos(u*6.)
        ext=max(max(y-bord,baixo-y),abs(x)-larg*.5)
        # relevo na frente
        cy=(y0+y1)*.5+2.5;hs=(y1-y0)*.60; mu=(x/hs)*.5+.5;mv=((y-cy)/hs)*.5+.5
        rel=amos(mot,mu,mv) if (0<mu<1 and 0<mv<1) else 0.
        bo=math.exp(-((ext+2.1)/.75)**2)*.9+.35*math.exp(-((ext+3.9)/.45)**2)      # moldura
        fundo=-.55*sstep(-3.2,-4.6,ext)
        f=rel*1.15+bo+fundo+fib*.9+nb*.10
        dz=z-zc; dp=max(dz-1.45-f*.80,-dz-1.45+fib*.5); dp=smax(dp,ext,.75)
        d=smin(d,dp,.8)
        o[q]=d*.82
    return o
def monta(var,grande=False):
    r=np.random.default_rng(40+var);larg=46. if not grande else 58.;alt=103. if not grande else 138.
    G=[];R=[];N=[]
    def g(p,ra):
        p=np.array(p,float);k=len(p);a=np.zeros((9,3));b=np.zeros(9);a[:k]=p;a[k:]=p[-1];b[:k]=ra;b[k:]=ra[-1];G.append(a);R.append(b);N.append(k)
    w=larg*.5
    for s in (1,-1):
        j=lambda a: r.normal(0,a)
        topo=alt+13+r.uniform(0,5)
        g([(s*(w+.5),0,-23.5),(s*(w-.6+j(.5)),22,-22.5+j(.6)),(s*(w-.8),45,-24.5),(s*(w+.9+j(.6)),66,-27+j(.5)),(s*(w-.2+j(.7)),86,-29.5+j(.5)),(s*(w+1.3),alt,-31.5),(s*(w+.6+j(1)),topo,-33)],[2.9,2.5,2.9,2.55,2.35,2.2,1.55])
        # galho quebrado no alto
        g([(s*(w+1.0),alt-3,-31.3),(s*(w+4.6+j(1)),alt+5,-31.5),(s*(w+6.2+j(1)),alt+12+j(2),-30.5)],[1.7,1.15,.55])
        if r.random()<.7: g([(s*(w-.2),84,-29.4),(s*(w+3.8),89,-29.),(s*(w+5.0),93+j(2),-28.)],[1.4,.9,.42])
        g([(s*(w-2.5),43.5,18.5),(s*(w-1.4+j(.5)),30,19.6),(s*(w-2.2+j(.5)),15,20.4),(s*(w-.8),0,21.5)],[2.9,2.35,2.1,2.5])
        g([(s*(w-1.6),17,20),(s*(w-.8),18.5+j(1),0),(s*(w-.6),17,-22.5)],[1.45,1.25,1.45])
    g([(-w+2,20,20),(0,22.5,20.5+j(1)),(w-2,20,20)],[1.4,1.15,1.4])
    # travessa de cima: galho grosso arqueado
    g([(-w-1,alt-1,-31.2),(-w*.45,alt+6.2,-32.6),(0,alt+8.4+r.normal(0,.8),-33.2),(w*.5,alt+6.0,-32.6),(w+1,alt-1,-31.2)],[2.1,2.35,2.6,2.3,2.1])
    return [np.array(G),np.array(R),np.array(N),1.0,larg-2.,alt,var*13+3],alt
def faz(var,h=.55,grande=False):
    arg,alt=monta(var,grande);m=MOT[var%4 if not grande else 4].astype(np.float64)
    esc=1.0
    v,f=polygonize(lambda P: campo(P,m,*arg),(-40,-3.5,-42),(40,alt+24,28),h)
    return v,f,arg
if __name__=='__main__':
    D={}
    for i in range(4): v,f,a=faz(i);D[f'v{i}']=v;D[f'f{i}']=f
    v,f,a=faz(4,.6,True);D['vm']=v;D['fm']=f
    np.savez(MESA+'/build/cadeiras.npz',**D)
