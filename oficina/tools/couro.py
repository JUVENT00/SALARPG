# Colete de couro com debrum, ilhos e cadarco; camisa por baixo; tira com fivela; broches e corrente.
import sys
from caminhos import MESA,REPO
import numpy as np, math, pickle, trimesh
from scipy.interpolate import CubicSpline
import lobo_corpo as C
from sdf import *
from pelo import nrm, normais
import vestir as W
from vestir import ponto, junta, rng
@njit(inline='always')
def vao(y): return 1.25+7.4*sstep(93.5,111.5,y)**1.25
@njit(inline='always')
def colete(x,y,z):
    b=tronco_(x,y,z)
    ax=abs(x)
    rug=.30*vnoise(x*.13,y*.09,z*.13,21)+.13*vnoise(x*.32+y*.15,y*.30,z*.3,22)+.05*vnoise(x*1.1,y*1.1,z*1.1,23)
    # dobras na cintura
    rug+=.16*math.sin(y*.85+1.6*math.sin(x*.18))*math.exp(-((y-79)/5.5)**2)
    g=vao(y)-ax
    deb=.10*sstep(-1.45,-1.25,g)           # debrum mais grosso
    off=1.62+rug+deb*.5
    d=abs(b-off)-(.20+deb)
    c=max(g,max(y-112.5-.0*ax,58.0-y)); c=max(c,-3.5-z)
    # cava
    c=max(c,3.0-L3(0.,(y-106.)*.55,ax-23.5)) if y>90 else max(c,ax-21.5-.0)
    return smax(d,c,.18)
@njit(inline='always')
def tronco_(x,y,z): return C.tronco(x,y,z)
@njit(parallel=True,cache=True)
def campo_colete(P):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]): o[i]=colete(P[i,0],P[i,1],P[i,2])
    return o
@njit(inline='always')
def camisa(x,y,z):
    b=tronco_(x,y,z);ax=abs(x)
    pr=.16*math.sin(x*1.9+.5*math.sin(y*.22)+.8*vnoise(x*.2,y*.12,0.,31))*sstep(112.,98.,y)+.22*vnoise(x*.22,y*.16,z*.2,32)
    d=abs(b-(.62+pr))-.085
    ab=-.9+6.4*sstep(92.5,110.,y)**1.05     # decote aberto em cima, fechado embaixo
    c=max(ab-ax,max(y-111.5,60.-y));c=max(c,max(-1.5-z,ax-15.))
    # carcela dobrada
    d=smin(d,max(abs(b-(.80+pr*.4))-.13,max(ax-ab-1.5,ab-ax)),.06)
    return smax(d,c,.07)
@njit(parallel=True,cache=True)
def campo_camisa(P):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]): o[i]=camisa(P[i,0],P[i,1],P[i,2])
    return o
def uvcil(P,r=.19): return np.stack([np.arctan2(P[:,0],P[:,2]+5.)*r,P[:,1]*.01],1)
def decima(v,f,alvo):
    import fast_simplification as fs
    if len(f)<=alvo: return v,f
    a,b=v.astype(np.float32),f.astype(np.int32)
    for _ in range(6):
        if len(b)<=alvo*1.05: break
        a,b=fs.simplify(a,b,target_count=int(alvo),agg=6.0)
    return a.astype(float),b
def tubo(p,r,lad=8,cap=True,n0=None):
    p=np.asarray(p,float);r=np.broadcast_to(np.asarray(r,float),(len(p),));t=nrm(np.gradient(p,axis=0))
    n=np.cross(t[0],[0,0,1.] if abs(t[0][2])<.9 else [1.,0,0]);n/=np.linalg.norm(n);Ns=[n]
    for i in range(1,len(p)): n=Ns[-1]-t[i]*(Ns[-1]@t[i]);Ns.append(n/np.linalg.norm(n))
    Ns=np.array(Ns);B=np.cross(t,Ns);a=np.linspace(0,2*np.pi,lad,endpoint=False)
    N=np.cos(a)[None,:,None]*Ns[:,None]+np.sin(a)[None,:,None]*B[:,None];V=p[:,None]+N*r[:,None,None]
    F=[]
    for i in range(len(p)-1):
        for j in range(lad): A=i*lad+j;b=i*lad+(j+1)%lad;F+=[(A,b,b+lad),(A,b+lad,A+lad)]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]*.01
    U=np.stack(np.broadcast_arrays(a[None]/6.28*r.mean()*.06,L[:,None]),-1)
    V=V.reshape(-1,3);N=N.reshape(-1,3);F=np.array(F)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (fn*N[F[:,0]]).sum()<0: F=F[:,::-1]
    return V,N,U.reshape(-1,2),F
def anel(c,n,R,r,a=28,b=10,esc=(1,1),up=None):
    n=nrm(np.asarray(n,float)); x=np.cross(n,[0,1,0] if up is None else up); x=nrm(x);y=np.cross(n,x)
    t=np.linspace(0,2*np.pi,a+1);p=np.asarray(c)+x*(np.cos(t)*R*esc[0])[:,None]+y*(np.sin(t)*R*esc[1])[:,None]
    return tubo(p,r,b)
if __name__=='__main__':
    PART=pickle.load(open(MESA+'/build/pano.pkl','rb'));W.PART=PART;add=W.add
    for k in ('colete','camisa_f','metal','cadarco','tira','linha_c'): PART.pop(k,None)
    v,f=polygonize(campo_colete,(-26,58,-5),(26,113,20),.17)
    vd,fd=decima(v,f,17000);tm=trimesh.Trimesh(v,f,process=False)
    add('colete',vd,nrm(grad_(vd,campo_colete)) if False else normais(vd,fd),uvcil(vd),fd,'couro')
    cv,cf=polygonize(campo_camisa,(-16,60,-3),(16,112.5,20),.14);cd,cfd=decima(cv,cf,9000);add('camisa_f',cd,normais(cd,cfd),uvcil(cd)*[1,1],cfd,'linho')
    tc=trimesh.Trimesh(cv,cf,process=False)
    def acha(xy,tms=(tm,),z=40):
        xy=np.atleast_2d(xy);O=np.c_[xy,np.full(len(xy),z)];D=np.tile([0,0,-1.],(len(xy),1));best=np.full(len(xy),-1e9);NN=np.zeros((len(xy),3))
        for t in tms:
            loc,ir,it=t.ray.intersects_location(O,D,multiple_hits=False)
            m=loc[:,2]>best[ir];best[ir[m]]=loc[m,2];NN[ir[m]]=t.face_normals[it[m]]
        P=np.c_[xy,best]; return P,NN
    def suave(N,k=5):
        from scipy.ndimage import uniform_filter1d
        return nrm(uniform_filter1d(N,k,axis=0,mode='nearest'))
    # costura dupla no debrum e pesponto
    L=[]
    for s in (1,-1):
        for dx,passo,co,rr in ((1.62,.80,.52,.045),(.45,.80,.50,.04)):
            y=np.arange(74,111,.1);x=s*(np.array([vao(q) for q in y])+dx);P,N=acha(np.c_[x,y]);ok=P[:,2]>-3;P=P[ok];N=suave(N[ok],9)
            a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=.2
            fi=lambda A,q: np.array([np.interp(q,a,A[:,c]) for c in range(3)])
            while t<a[-1]-co:
                n0=nrm(fi(N,t));n1=nrm(fi(N,t+co));L.append(ponto(fi(P,t)+n0*.02,fi(P,t+co)+n1*.02,n0,n1,r=rr,alto=.07,seg=4,lad=4));t+=passo
    add('linha_c',*junta(L),'linha')
    # ilhoses e cadarco
    ys=[79,83.5,88,92.5,97,101.5];IL={}
    for s in (1,-1):
        for i,y in enumerate(ys):
            P,N=acha([[s*(vao(y)+1.02),y]]);IL[(s,i)]=(P[0],nrm(N[0]))
            add('metal',*anel(P[0]+nrm(N[0])*.03,N[0],.36,.11,14,6),'bronze')
    cad=[]
    def traj(a,b,alt,n=14):
        (p,n0),(q,n1)=a,b;t=np.linspace(0,1,n)[:,None];c=p*(1-t)+q*t;N=nrm(n0*(1-t)+n1*t); return c+N*(np.sin(np.pi*t)**.7*alt-.10)+np.array([0,-1,0])*np.sin(np.pi*t)*.12
    for i in range(len(ys)-1):
        cad.append(tubo(traj(IL[(1,i)],IL[(-1,i+1)],.62),.155,8));cad.append(tubo(traj(IL[(-1,i)],IL[(1,i+1)],.40),.155,8))
    # pontas soltas com laco
    for s in (1,-1):
        p,n=IL[(s,len(ys)-1)];K=34;X=[p+n*.05];d=nrm(n*.9+np.array([-s*.9,.15,0]))
        for k in range(1,K):
            q=X[-1]+d*.34; P,N=acha([[q[0],q[1]]],(tm,tc)); mn=P[0,2]+.16
            d=nrm(d+np.array([0,-.20,-.10])+np.array([math.sin(k*.5+s)*.05,0,0])); 
            if mn>0 and q[2]<mn: q[2]=mn; d=nrm(d+np.array([0,0,.10]))
            X.append(q)
        X=np.array(X);cad.append(tubo(X,np.r_[np.full(K-3,.15),.17,.15,.05],8))
    add('cadarco',*junta(cad),'cordao')
    # ---------- tira atravessada
    S=np.linspace(0,1,120);cx=-15.0+29.5*S;cy=109.5-39.*S
    d2=nrm(np.array([29.5,-39.]));lat=np.array([-d2[1],d2[0]]);Lw=np.linspace(-1,1,11);larg=2.05
    G=[];GN=[]
    for w in Lw:
        P,N=acha(np.c_[cx+lat[0]*w*larg,cy+lat[1]*w*larg],(tm,tc));G.append(P);GN.append(N)
    G=np.array(G);zz=G[...,2];zz[zz<-5]=np.nan
    # tira e rigida: usa o maximo suavizado na largura e ao longo
    from scipy.ndimage import gaussian_filter,maximum_filter1d
    base=np.nanmax(zz,0);ok=~np.isnan(base);base=np.interp(S,S[ok],base[ok]);base=gaussian_filter(maximum_filter1d(base,7),3.0)
    lad=np.array([np.nanmean(zz[:3],0),np.nanmean(zz[-3:],0)]);tilt=gaussian_filter(np.nan_to_num((lad[1]-lad[0])*.5),4)
    cc=np.stack([cx,cy,base+.12],1);tg=nrm(np.gradient(cc,axis=0));lv=np.tile(np.r_[lat,0.],(120,1));lv[:,2]=np.clip(tilt/larg,-.6,.6);lv=nrm(lv-(lv*tg).sum(1,keepdims=True)*tg);nv_=np.cross(lv,tg);nv_*=np.sign(nv_[:,2:3])
    prof=[];th=.40
    for a in np.linspace(-1,1,13): prof.append((a*larg,th-(.10*abs(a)**8)-.035*math.exp(-((abs(a)-.80)/.06)**2)))
    prof=[(-larg*1.02,0.)]+[(-larg*1.03,th*.6)]+prof+[(larg*1.03,th*.6)]+[(larg*1.02,0.)]
    prof=np.array(prof);V=cc[:,None]+lv[:,None]*prof[None,:,:1]+nv_[:,None]*prof[None,:,1:2];M=len(prof)
    I,J=np.meshgrid(np.arange(M-1),np.arange(119));o=(J*M+I).ravel();F=np.concatenate([np.stack([o,o+1,o+M+1],1),np.stack([o,o+M+1,o+M],1)]);V=V.reshape(-1,3);Nn=normais(V,F)
    if (Nn*np.repeat(nv_,M,0)).sum(1).mean()<0: F=F[:,::-1];Nn=-Nn
    sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cc,axis=0),axis=1))]
    U=np.stack([np.tile(prof[:,0]*.01,120),np.repeat(sl*.01,M)],1);add('tira',V,Nn,U,F,'couro2')
    L=[]
    f3=lambda A,q: np.array([np.interp(q,sl,A[:,c]) for c in range(3)])
    for w in (-.80,.80):
        t=.3
        while t<sl[-1]-.5:
            a=f3(cc,t)+f3(lv,t)*w*larg+f3(nv_,t)*(th-.01);b=f3(cc,t+.42)+f3(lv,t+.42)*w*larg+f3(nv_,t+.42)*(th-.01);L.append(ponto(a,b,nrm(f3(nv_,t)),nrm(f3(nv_,t+.42)),r=.038,alto=.055,seg=4,lad=4));t+=.66
    add('linha_c',*junta(L),'linha')
    # furos e fivela de ferro
    ib=sl[-1]*.40;c=f3(cc,ib)+f3(nv_,ib)*(th+.16);t=nrm(f3(tg,ib));l=nrm(f3(lv,ib));n=nrm(f3(nv_,ib))
    def q(a,b,h=0): return c+t*a+l*b+n*h
    w=larg+.62;h=1.75
    cant=[q(-h,-w),q(-h,w),q(h,w),q(h,-w),q(-h,-w)];pts=[]
    for i in range(4):
        a,b=cant[i],cant[i+1];
        for s in np.linspace(.10,.90,6): pts.append(a*(1-s)+b*s)
    pts.append(pts[0]);cs=CubicSpline(np.arange(len(pts)),np.array(pts),bc_type='periodic');pp=cs(np.linspace(0,len(pts)-1,49))
    vv,nn,uu,ff=tubo(pp,.27,10);add('metal',vv,nn,uu,ff,'ferro')
    add('metal',*tubo(np.array([q(-h,-w*.95),q(-h,w*.95)]),.20,8),'ferro')
    pino=np.array([q(-h-.2,0,.18),q(-h*.3,0,.42),q(h*.5,0,.42),q(h+.25,0,.24)]);add('metal',*tubo(CubicSpline(np.arange(4),pino)(np.linspace(0,3,16)),np.r_[np.full(13,.17),.15,.12,.06],8),'ferro')
    for k in range(1,6):
        s=ib+1.1+k*2.3
        if s<sl[-1]: cc_=f3(cc,s)+f3(nv_,s)*(th-.02);add('metal',*anel(cc_,f3(nv_,s),.24,.05,12,5),'furo')
    # presilha de couro
    s=ib+4.4;cen=f3(cc,s);t_=nrm(f3(tg,s));l_=nrm(f3(lv,s));n_=nrm(f3(nv_,s));pl=[cen+l_*a+n_*b for a,b in [(-larg-.35,0),(-larg-.30,.55),(-larg*.6,.78),(0,.80),(larg*.6,.78),(larg+.30,.55),(larg+.35,0)]]
    pl=CubicSpline(np.arange(7),np.array(pl))(np.linspace(0,6,26));tt=np.gradient(pl,axis=0);nn=nrm(np.cross(np.tile(t_,(26,1)),tt));nn*=np.sign((nn@n_).mean())
    V=[];NN=[]
    for a,b in ((-.55,-.05),(-.55,.16),(-.4,.22),(.4,.22),(.55,.16),(.55,-.05)): V.append(pl+t_*a+nn*b)
    V=np.stack(V,1).reshape(-1,3);I,J=np.meshgrid(np.arange(5),np.arange(25));o=(J*6+I).ravel();F=np.concatenate([np.stack([o,o+1,o+7],1),np.stack([o,o+7,o+6],1)]);N2=normais(V,F)
    if (N2@n_).mean()<0: F=F[:,::-1];N2=-N2
    add('tira',V,N2,np.stack([np.tile(np.arange(6)*.003,26),np.repeat(np.arange(26)*.002,6)],1),F,'couro2')
    # ---------- broches na capa e corrente
    br=[]
    for u,vv0 in ((.030,.13),(.970,.13)):
        p=W.capa.p(np.array([u]),np.array([vv0]))[0];n=W.capa.n(np.array([u]),np.array([vv0]))[0]*W.sc; n=nrm(n+np.array([0,.05,.25]))
        c=p+n*.30;x=nrm(np.cross([0,1,0],n));y=np.cross(n,x);NR=21;NA=60;Rr=2.15
        r=np.linspace(0,1,NR);a=np.linspace(0,2*np.pi,NA+1);RR,AA=np.meshgrid(r,a,indexing='ij')
        X_=RR*np.cos(AA);Y_=RR*np.sin(AA)
        # relevo: lua crescente e pegada, aro trancado
        ss=lambda e0,e1,t: np.clip((t-e0)/(e1-e0),0,1)**2*(3-2*np.clip((t-e0)/(e1-e0),0,1))
        aro=ss(.76,.80,RR)*(.17+.06*np.sin(AA*22+RR*26))*(1-ss(.96,1.,RR));
        pata=ss(.25,.19,np.hypot(X_*1.0,(Y_+.16)*1.25))
        for k,(px,py,pr) in enumerate([(-.34,.14,.115),(-.13,.33,.125),(.13,.33,.125),(.34,.14,.115)]): pata=np.maximum(pata,ss(pr+.03,pr-.03,np.hypot(X_-px,(Y_-py)*.8)))
        hgt=.30*np.sqrt(np.clip(1-(RR*.98)**2,0,1))*.35+aro+pata*.15+.02*np.sin(X_*30+np.sin(Y_*23))*.4
        V=c+(x[None,None]*X_[...,None]+y[None,None]*Y_[...,None])*Rr+n*(hgt[...,None]*1.15)
        V[-1]=c+(x*X_[-1][:,None]+y*Y_[-1][:,None])*Rr-n*.25
        V=V.reshape(-1,3);I,J=np.meshgrid(np.arange(NA),np.arange(NR-1));o=(J*(NA+1)+I).ravel();F=np.concatenate([np.stack([o,o+1,o+NA+2],1),np.stack([o,o+NA+2,o+NA+1],1)]);N2=normais(V,F)
        if (N2@n).mean()<0: F=F[:,::-1];N2=-N2
        add('metal',V,N2,np.stack([X_.ravel()*.02,Y_.ravel()*.02],1),F,'bronze');br.append((c,n,x))
    a=br[0][0]+br[0][2]*np.sign(-br[0][0][0])*1.9+br[0][1]*.25;b=br[1][0]+br[1][2]*np.sign(-br[1][0][0])*1.9+br[1][1]*.25
    nl=19;t=np.linspace(0,1,nl*6);cat=a*(1-t)[:,None]+b*t[:,None];cat[:,1]-=4.6*(1-(2*t-1)**2)
    P,N=acha(cat[:,:2],(tm,tc));cat[:,2]=np.maximum(cat[:,2],P[:,2]+.42);from scipy.ndimage import gaussian_filter1d
    cat[:,2]=gaussian_filter1d(cat[:,2],6,mode='nearest')
    al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cat,axis=0),axis=1))];nl=int(al[-1]/.78);
    for i in range(nl):
        s=(i+.5)*al[-1]/nl;c=np.array([np.interp(s,al,cat[:,k]) for k in range(3)]);d=nrm(np.array([np.interp(s+.1,al,cat[:,k])-np.interp(s-.1,al,cat[:,k]) for k in range(3)]))
        e=nrm(np.cross(d,[0,0,1.]));g=np.cross(d,e);ax=nrm(e if i%2 else g+e*.15)
        tt=np.linspace(0,2*np.pi,13);o=np.cross(ax,d);p=c+d*(np.cos(tt)*.60)[:,None]+o*(np.sin(tt)*.36)[:,None];add('metal',*tubo(p,.105,5),'bronze')
    pickle.dump(PART,open(MESA+'/build/vestuario.pkl','wb'))
    tot=0
    for k,l in PART.items(): n=sum(len(x[3]) for x in l);tot+=n;print(k,n,'t')
    print('total',tot)
