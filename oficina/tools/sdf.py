# Ferramentas de escultura implícita (campo de distância) em numba.
import numpy as np, math, time
from numba import njit, prange
F=np.float64

@njit(inline='always')
def smin(a,b,k):
    if k<=1e-6: return a if a<b else b
    h=max(k-abs(a-b),0.0)/k
    return min(a,b)-h*h*h*k*(1.0/6.0)
@njit(inline='always')
def smax(a,b,k): return -smin(-a,-b,k)
@njit(inline='always')
def clamp(x,a,b): return a if x<a else (b if x>b else x)
@njit(inline='always')
def sstep(a,b,x):
    t=clamp((x-a)/(b-a),0.0,1.0); return t*t*(3-2*t)
@njit(inline='always')
def mix(a,b,t): return a+(b-a)*t
@njit(inline='always')
def L3(x,y,z): return math.sqrt(x*x+y*y+z*z)
@njit(inline='always')
def ell(x,y,z,cx,cy,cz,rx,ry,rz):
    x-=cx;y-=cy;z-=cz
    k0=L3(x/rx,y/ry,z/rz); k1=L3(x/(rx*rx),y/(ry*ry),z/(rz*rz))
    if k1<1e-9: return -min(rx,min(ry,rz))
    return k0*(k0-1.0)/k1
@njit(inline='always')
def rot(x,y,z,ax,ay,az):
    # aplica rotacao inversa (graus) Rz*Ry*Rx
    c=math.cos(ax);s=math.sin(ax); y,z=c*y+s*z,-s*y+c*z
    c=math.cos(ay);s=math.sin(ay); x,z=c*x-s*z,s*x+c*z
    c=math.cos(az);s=math.sin(az); x,y=c*x+s*y,-s*x+c*y
    return x,y,z
@njit(inline='always')
def ellr(x,y,z,cx,cy,cz,rx,ry,rz,ax,ay,az):
    a,b,c=rot(x-cx,y-cy,z-cz,ax,ay,az)
    return ell(a,b,c,0.,0.,0.,rx,ry,rz)
@njit(inline='always')
def cap(x,y,z,ax,ay,az,bx,by,bz,ra,rb):
    px=x-ax;py=y-ay;pz=z-az; dx=bx-ax;dy=by-ay;dz=bz-az
    h=clamp((px*dx+py*dy+pz*dz)/(dx*dx+dy*dy+dz*dz+1e-12),0.,1.)
    return L3(px-dx*h,py-dy*h,pz-dz*h)-(ra+(rb-ra)*h)
@njit(inline='always')
def interp(x,xs,ys):
    n=xs.shape[0]
    if x<=xs[0]: return ys[0]
    if x>=xs[n-1]: return ys[n-1]
    i=0
    while x>xs[i+1]: i+=1
    # catmull-rom monotono simples
    h=xs[i+1]-xs[i]; t=(x-xs[i])/h
    d=(ys[i+1]-ys[i])/h
    m0=d if i==0 else 0.5*(d+(ys[i]-ys[i-1])/(xs[i]-xs[i-1]))
    m1=d if i==n-2 else 0.5*(d+(ys[i+2]-ys[i+1])/(xs[i+2]-xs[i+1]))
    t2=t*t;t3=t2*t
    return (2*t3-3*t2+1)*ys[i]+(t3-2*t2+t)*h*m0+(-2*t3+3*t2)*ys[i+1]+(t3-t2)*h*m1

@njit(inline='always')
def _hash(ix,iy,iz,s):
    h=(ix*374761393+iy*668265263+iz*2147483647+s*1274126177)&0xffffffff
    h=((h^(h>>13))*1274126177)&0xffffffff
    h=(h^(h>>16))&0xffffffff
    return h/4294967296.0
@njit(inline='always')
def vnoise(x,y,z,s=0):
    ix=math.floor(x);iy=math.floor(y);iz=math.floor(z)
    fx=x-ix;fy=y-iy;fz=z-iz
    ux=fx*fx*fx*(fx*(fx*6-15)+10);uy=fy*fy*fy*(fy*(fy*6-15)+10);uz=fz*fz*fz*(fz*(fz*6-15)+10)
    ix=int(ix);iy=int(iy);iz=int(iz)
    r=0.0
    for i in range(2):
        for j in range(2):
            for k in range(2):
                w=(ux if i else 1-ux)*(uy if j else 1-uy)*(uz if k else 1-uz)
                r+=w*_hash(ix+i,iy+j,iz+k,s)
    return r*2-1
@njit(inline='always')
def fbm(x,y,z,o,s=0):
    a=0.5;r=0.0;f=1.0
    for i in range(o):
        r+=a*vnoise(x*f,y*f,z*f,s+i*17); f*=2.03;a*=0.5
    return r
@njit(inline='always')
def worley(x,y,z,s=0):
    ix=int(math.floor(x));iy=int(math.floor(y));iz=int(math.floor(z))
    d1=9.;d2=9.
    for i in range(-1,2):
        for j in range(-1,2):
            for k in range(-1,2):
                cx=ix+i+_hash(ix+i,iy+j,iz+k,s);cy=iy+j+_hash(ix+i,iy+j,iz+k,s+5);cz=iz+k+_hash(ix+i,iy+j,iz+k,s+11)
                d=(x-cx)**2+(y-cy)**2+(z-cz)**2
                if d<d1: d2=d1;d1=d
                elif d<d2: d2=d
    return math.sqrt(d1),math.sqrt(d2)

def polygonize(field, lo, hi, h, verbose=True, lip=1.35, block=8):
    """Avalia so perto da superficie e extrai a malha. field(pts(N,3))->d(N)"""
    from skimage.measure import marching_cubes
    t0=time.time()
    lo=np.array(lo,float);hi=np.array(hi,float)
    n=np.ceil((hi-lo)/h/block).astype(int)*block+1
    vol=np.full(n,1e3,np.float32)
    bs=block*h
    nb=(n-1)//block
    cx,cy,cz=[lo[i]+(np.arange(nb[i])+.5)*bs for i in range(3)]
    C=np.stack(np.meshgrid(cx,cy,cz,indexing='ij'),-1).reshape(-1,3)
    dc=field(C)
    keep=np.abs(dc)<bs*0.5*math.sqrt(3)*lip+h
    idx=np.stack(np.unravel_index(np.nonzero(keep)[0],nb),-1)
    # preenche fundo com sinal certo
    sg=np.where(dc<0,-1e3,1e3).reshape(nb).astype(np.float32)
    vol[:-1,:-1,:-1]=np.repeat(np.repeat(np.repeat(sg,block,0),block,1),block,2)
    loc=np.stack(np.meshgrid(*[np.arange(block+1)]*3,indexing='ij'),-1).reshape(-1,3)
    CH=4096
    for s in range(0,len(idx),CH):
        b=idx[s:s+CH]
        g=(b[:,None,:]*block+loc[None]).reshape(-1,3)
        d=field(lo+g*h).astype(np.float32)
        vol[g[:,0],g[:,1],g[:,2]]=d
    v,f,nn,_=marching_cubes(vol,0.0,spacing=(h,h,h))
    v=v+lo
    # skimage devolve virado pra dentro quando dentro<0? confere pelo volume
    vv=v[f]; vol6=np.einsum("ij,ij->i",vv[:,0],np.cross(vv[:,1],vv[:,2])).sum()
    if vol6<0: f=f[:,::-1]
    if verbose: print(f'malha {len(v)} v {len(f)} t  grade {tuple(n)} blocos {len(idx)}/{len(C)}  {time.time()-t0:.1f}s',flush=True)
    return v,f.copy()
