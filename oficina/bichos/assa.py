# Do bicho sentado (pesado) pro bicho do jogo: malha enxuta, uma textura só, luz e sombra próprias pré-calculadas
import sys; sys.path.insert(0,'/home/claude/bichos')
from rig import *; import config, json, os, subprocess, time, xatlas
from numba import njit, prange
import cena
DESTINO='/home/claude/bichos/build/'
@njit(cache=True)
def rasteriza(U,F,S,mar):
    T=np.full((S,S),-1,np.int32);B=np.zeros((S,S,2),np.float32);Q=np.full((S,S),-9.,np.float32)
    for t in range(len(F)):
        x0,y0=U[F[t,0]]*S-.5;x1,y1=U[F[t,1]]*S-.5;x2,y2=U[F[t,2]]*S-.5;d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-9: continue
        h0=abs(d)/max(1e-9,math.hypot(x2-x1,y2-y1));h1=abs(d)/max(1e-9,math.hypot(x2-x0,y2-y0));h2=abs(d)/max(1e-9,math.hypot(x1-x0,y1-y0))
        for y in range(max(0,int(math.floor(min(y0,y1,y2)-mar))),min(S-1,int(math.ceil(max(y0,y1,y2)+mar)))+1):
            for x in range(max(0,int(math.floor(min(x0,x1,x2)-mar))),min(S-1,int(math.ceil(max(x0,x1,x2)+mar)))+1):
                u=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/d;v=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/d;w=1-u-v;q=min(w*h0,u*h1,v*h2)
                if q>-mar and q>Q[y,x]: Q[y,x]=q;T[y,x]=t;B[y,x,0]=u;B[y,x,1]=v
    return T,B,Q
def bruto(rt,V,F,O,D):
    """primeiro toque: triangulo, baricentricas e distancia"""
    n=len(O);T=np.full(n,-1);b=np.zeros((n,2));t=np.full(n,9.)
    for a in range(0,n,400000):
        tr,ry=rt.intersects_id(O[a:a+400000],D[a:a+400000],multiple_hits=False,return_locations=False)[:2]
        if not len(tr): continue
        i=ry+a;P=V[F[tr]];e1=P[:,1]-P[:,0];e2=P[:,2]-P[:,0];n_=np.cross(e1,e2);dn=(n_*D[i]).sum(1);dn=np.where(abs(dn)<1e-18,1e-18,dn);k=((P[:,0]-O[i])*n_).sum(1)/dn;h=O[i]+D[i]*k[:,None]-P[:,0];nn=np.maximum((n_*n_).sum(1),1e-18);T[i]=tr;b[i,0]=(np.cross(h,e2)*n_).sum(1)/nn;b[i,1]=(np.cross(e1,h)*n_).sum(1)/nn;t[i]=k
    return T,np.clip(b,0,1),t
def junta_osso(W):
    M=np.zeros((len(W),9));q=lambda *k:sum(W[:,IO[a]] for a in k);M[:,0]=q('quadril','coxaE','canelaE','peE','coxaD','canelaD','peD','rabo');M[:,1]=q('peito');M[:,2]=q('cabeca')
    for i,k in enumerate(('bracoE','anteE','maoE','bracoD','anteD','maoD')): M[:,3+i]=q(k)
    return M
def caixa_de_cena(n):
    v,f=(cena._tv,cena._tf) if n=='mestre' else (cena._cv,cena._cf);a,b=cena.MT
    # mesa de ponta a ponta pros lados
    a=a.copy();a[:,0]*=2.4
    return np.concatenate([v,a]),np.concatenate([f,b+len(v)])
def faz(n,S=1024,total=None,foto=True):
    c=config.C[n];t0=time.time();m=limpo(n);m=pesos(m,c['J'],c);p=senta(m,c);V,F,N,W=p['V'],p['F'],p['N'],p['W'];cn=caixa_de_cena(n)
    # casca leve das contas do colar: nao faz sombra nem entra na conta, so recebe a textura
    nomes=[x['nome'] for x in p['mats']];kb=nomes.index('contaB') if 'contaB' in nomes else -1;ka=nomes.index('conta') if 'conta' in nomes else -1;Fb=F[m['K']==kb];m['K']=m['K'][m['K']!=kb] if kb>=0 else m['K'];F=p['F'][p['K']!=kb] if kb>=0 else F;p['F']=F;p['K']=m['K']
    # o que ninguem enxerga sentado, sai (a cadeira nao conta: na vitrine o bicho gira)
    v=visivel(V,F,64,lim=1);F=F[v];K=m['K'][v];print(n,'faces',len(v),'->',len(F),f'{time.time()-t0:.0f}s',confere(p),flush=True);p=dict(p);p['F']=F;p['K']=K
    # ---- regioes e corte
    g=solda(V,2e-6);ng=g.max()+1;cont=np.bincount(g,minlength=ng);Vg=np.stack([np.bincount(g,V[:,i],ng) for i in range(3)],1)/cont[:,None];fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);Ng=np.zeros((ng,3));np.add.at(Ng,g,N);Ng/=np.maximum(np.linalg.norm(Ng,axis=1,keepdims=True),1e-9);M=junta_osso(W);Mg=np.stack([np.bincount(g,M[:,i],ng) for i in range(9)],1)/cont[:,None];Fg=g[F[K!=ka]];ok=(Fg[:,0]!=Fg[:,1])&(Fg[:,1]!=Fg[:,2])&(Fg[:,0]!=Fg[:,2]);Fg=Fg[ok]
    mf=Mg[Fg].mean(1);r=np.where(mf[:,2]>.5,0,np.where(mf[:,5]+mf[:,8]>.5,1,np.where((mf[:,0]>.6),3,2)));tot=total or c.get('tri',5200);parte=c.get('parte',[.46,.16,.29,.09]);ar=[int((r==k).sum()) for k in range(4)];alvo=[min(int(tot*parte[k]),ar[k]) for k in range(4)];sobra=tot-sum(alvo)
    for k in (0,2,1): a=min(sobra,ar[k]-alvo[k]);alvo[k]+=a;sobra-=a
    o=np.argsort(r,kind='stable');Fg=np.concatenate([Fg[o],g[Fb]]) if kb>=0 else Fg[o];r=np.r_[r[o],np.full(len(Fb),4)] if kb>=0 else r[o];alvo.append(len(Fb));d=f'/home/claude/bichos/build/tmp_{n}';os.makedirs(d,exist_ok=True);Vg.astype(np.float32).tofile(d+'/p.bin');Ng.astype(np.float32).tofile(d+'/n.bin');Fg.astype(np.uint32).tofile(d+'/i.bin');J=[];i0=0
    for k in range(5):
        q=int((r==k).sum())
        if q: J.append(dict(k=k,i0=i0*3,ni=q*3,alvo=int(alvo[k]),pn=[.010,.008,.010,.006,.01][k],erro=.05))
        i0+=q
    json.dump(J,open(d+'/r.json','w'));x=subprocess.run(['node','/home/claude/bichos/reduz.mjs',d],capture_output=True,text=True);assert x.returncode==0,x.stderr[:600]
    R=json.load(open(d+'/r2.json'));I=np.fromfile(d+'/i2.bin',np.uint32).astype(int);print('  corte',[(q['k'],q['ni']//3,round(q['e']*1000,1)) for q in R],'mm',f'{time.time()-t0:.0f}s',flush=True)
    # ---- desdobra
    at=xatlas.Atlas();peso=c.get('peso',[1.55,1.3,1.0,.62])+[.82];P2=[];partes=[]
    for q in R:
        f=I[q['i0']:q['i0']+q['ni']].reshape(-1,3);u,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3).astype(np.uint32);at.add_mesh((Vg[u]*peso[q['k']]).astype(np.float32),f,Ng[u].astype(np.float32));partes.append(u)
    co=xatlas.ChartOptions();co.max_cost=2.4;co.normal_deviation_weight=1.6;co.roundness_weight=.02;co.normal_seam_weight=2.;co.max_iterations=2;po=xatlas.PackOptions();po.resolution=S;po.padding=5;po.bilinear=True;po.bruteForce=True;at.generate(chart_options=co,pack_options=po);vi=[];fi=[];uv=[];o=0
    for i,u in enumerate(partes): a,b,e=at[i];vi.append(u[a]);fi.append(b.astype(int)+o);uv.append(e);o+=len(a)
    vi=np.concatenate(vi);fi=np.concatenate(fi);uv=np.concatenate(uv).astype(np.float64);LV=Vg[vi];LN=Ng[vi];print('  atlas',at.width,at.height,'cartas',at.chart_count,'uso',round(at.utilization,2),'v',len(LV),'t',len(fi),f'{time.time()-t0:.0f}s',flush=True)
    # normal do vertice: a do original, mas nunca virada contra a face
    fl=np.cross(LV[fi[:,1]]-LV[fi[:,0]],LV[fi[:,2]]-LV[fi[:,0]]);an=np.zeros_like(LN);[np.add.at(an,fi[:,k],fl) for k in range(3)];g2=solda(LV,2e-6);A2=np.zeros((g2.max()+1,3));np.add.at(A2,g2,an);an=A2[g2];an/=np.maximum(np.linalg.norm(an,axis=1,keepdims=True),1e-12);s=np.sign((an*LN).sum(1));s[s==0]=1;LN=LN*s[:,None];LN=LN*.7+an*.3;LN/=np.linalg.norm(LN,axis=1,keepdims=True)
    # ---- assa
    SS=S*2;T,Bc,Q=rasteriza(uv,fi,SS,2.4);yy,xx=np.where(T>=0);tr=T[yy,xx];b=Bc[yy,xx];w=np.clip(np.stack([1-b.sum(1),b[:,0],b[:,1]],1),0,1);w/=w.sum(1,keepdims=True);P=(LV[fi[tr]]*w[...,None]).sum(1);Nn=(LN[fi[tr]]*w[...,None]).sum(1);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);rt=RayMeshIntersector(trimesh.Trimesh(V,F,process=False))
    hn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);hn/=np.maximum(np.linalg.norm(hn,axis=1,keepdims=True),1e-15);bt=np.full(len(P),-1);bb=np.zeros((len(P),2));bd=np.full(len(P),9.);dm=.018
    for sg in (1,-1):
        D=Nn*sg;O=P-D*2e-4;TT,B2,t=bruto(rt,V,F,O,D);al=np.where(TT>=0,np.abs((hn[TT]*Nn).sum(1)),0);t=np.abs(t)+np.where(al<.25,.01,0);q=(TT>=0)&(t<dm)&(t<bd);bt[q]=TT[q];bb[q]=B2[q];bd[q]=t[q]
    falta=np.where(bt<0)[0]
    if len(falta):
        ra=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);rg=np.random.default_rng(1);k=rg.choice(len(F),400000,p=ra/ra.sum());q=rg.random((len(k),2));z=q.sum(1)>1;q[z]=1-q[z];X=V[F[k,0]]*(1-q.sum(1))[:,None]+V[F[k,1]]*q[:,:1]+V[F[k,2]]*q[:,1:];dd,ii=cKDTree(X).query(P[falta],k=8);al=np.abs((hn[k[ii]]*Nn[falta][:,None]).sum(-1));j=(dd+np.where(al<.3,.02,0)).argmin(1);ii=ii[np.arange(len(falta)),j];bt[falta]=k[ii];bb[falta]=q[ii]
    cor,em=amostra(p,bt,bb[:,0],bb[:,1]);cor=cor[:,:3];w3=np.stack([1-bb.sum(1),bb[:,0],bb[:,1]],1);H=(V[F[bt]]*w3[...,None]).sum(1);ns=(N[F[bt]]*w3[...,None]).sum(1);ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-9);ns*=np.sign((ns*Nn).sum(1,keepdims=True)+1e-9);rug=np.full(len(bt),.75);met=np.zeros(len(bt));uh=(p['U'][F[bt]]*w3[...,None]).sum(1)
    G=p['glb']
    for k in np.unique(K[bt]):
        q=K[bt]==k;mt=p['mats'][k];j=G.j['materials'][k] if k<len(G.j.get('materials',[])) else {};pb=j.get('pbrMetallicRoughness',{});ru,me=pb.get('roughnessFactor',1.),pb.get('metallicFactor',1.)
        if 'metallicRoughnessTexture' in pb: a=pega(G.fig(pb['metallicRoughnessTexture']['index']),uh[q]);rug[q]=a[:,1]*ru;met[q]=a[:,2]*me
        else: rug[q]=max(ru,.35);met[q]=me if me<.999 else 0
        if mt['nr'] is not None:
            f=F[bt[q]];e1=V[f[:,1]]-V[f[:,0]];e2=V[f[:,2]]-V[f[:,0]];u1=p['U'][f[:,1]]-p['U'][f[:,0]];u2=p['U'][f[:,2]]-p['U'][f[:,0]];nn=ns[q];c1=np.cross(e2,nn);c2=np.cross(nn,e1);Tg=c1*u1[:,:1]+c2*u2[:,:1];Bg=-(c1*u1[:,1:]+c2*u2[:,1:]);sg=np.sign((np.cross(e1,e2)*nn).sum(1,keepdims=True)+1e-20);z=sg/np.sqrt(np.maximum(np.maximum((Tg**2).sum(1),(Bg**2).sum(1)),1e-20))[:,None];a=pega(mt['nr'],uh[q])[:,:3]*2-1;fo=c.get('relevo',1.);x=Tg*z*a[:,:1]*fo+Bg*z*a[:,1:2]*fo+nn*np.maximum(a[:,2:3],.2);ns[q]=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    dd_={}
    if 'pinta' in c: dd_=dict(P=H,N=ns,cor=cor,rug=rug,met=met,mat=np.array([p['mats'][k]['nome'] for k in range(len(p['mats']))])[K[bt]],W=W,F=F,bt=bt,w=w3);cor,ns,rug=c['pinta'](dd_)
    if 'brilha' in dd_: em=em+dd_['brilha'][:,None]
    # sombra curta nas dobras
    red=(yy%2==0)&(xx%2==0);ri=np.where(red)[0];nd=40;D=esfera(nd*2);oc=np.zeros(len(ri));pe=np.zeros(len(ri))
    for d_ in D:
        co_=(ns[ri]*.3+Nn[ri]*.7)@d_;i=np.where(co_>.05)[0];TT=rt.intersects_id(H[ri][i]+Nn[ri][i]*.0015,np.tile(d_,(len(i),1)),multiple_hits=False,return_locations=True);h=np.full(len(i),9.);h[TT[1]]=np.linalg.norm(TT[2]-H[ri][i][TT[1]],axis=1);oc[i]+=co_[i]*np.clip(h/.055,0,1);pe[i]+=co_[i]
    ao=oc/np.maximum(pe,1e-6);AO=np.ones((SS//2,SS//2));AO[yy[ri]//2,xx[ri]//2]=ao;ms=np.zeros_like(AO);ms[yy[ri]//2,xx[ri]//2]=1;ao=np.ones(len(bt))
    from scipy.ndimage import gaussian_filter,map_coordinates
    AO=gaussian_filter(AO*ms,.9)/np.maximum(gaussian_filter(ms,.9),1e-4);ao=np.clip(map_coordinates(AO,[yy/2-.25,xx/2-.25],order=1,mode='nearest'),0,1);print('  assado',f'{time.time()-t0:.0f}s','sem toque',len(falta),'sombra media',round(ao.mean(),2),flush=True)
    gn=c.get('ganho',1.);cor=np.clip(cor*gn,0,1);L=cor@[.2126,.7152,.0722];sat=c.get('sat',1.06);cor=np.clip(L[:,None]+(cor-L[:,None])*sat,0,1);cor=.010+cor*.66;cor=cor if 'breu' not in dd_ else cor*(1-dd_['breu'])[:,None]+.0004;cor*=(.30+.70*ao**1.15)[:,None]
    # normal no espaco da textura
    f=fi[tr];e1=LV[f[:,1]]-LV[f[:,0]];e2=LV[f[:,2]]-LV[f[:,0]];u1=uv[f[:,1]]-uv[f[:,0]];u2=uv[f[:,2]]-uv[f[:,0]];c1=np.cross(e2,Nn);c2=np.cross(Nn,e1);Tg=c1*u1[:,:1]+c2*u2[:,:1];Bg=c1*u1[:,1:]+c2*u2[:,1:];sg=np.sign((np.cross(e1,e2)*Nn).sum(1,keepdims=True)+1e-20);z=sg/np.sqrt(np.maximum(np.maximum((Tg**2).sum(1),(Bg**2).sum(1)),1e-24))[:,None];Tg*=z;Bg*=z;cz=(ns*Nn).sum(1);a11=(Tg*Tg).sum(1);a12=(Tg*Bg).sum(1);a22=(Bg*Bg).sum(1);b1=(ns*Tg).sum(1);b2=(ns*Bg).sum(1);de=a11*a22-a12**2;de=np.where(np.abs(de)<1e-6,1e-6,de);nx=(b1*a22-b2*a12)/de;ny=(b2*a11-b1*a12)/de;cz=np.maximum(cz,.15);l=np.sqrt(nx**2+ny**2+cz**2);nx/=l;ny/=l
    cod=np.where(met>.5,np.clip(rug,.05,.98)*.5,.5+np.clip(rug,.05,1)*.5);X=np.zeros((SS,SS,7));ms=np.zeros((SS,SS));X[yy,xx,:3]=l2s(cor);X[yy,xx,3]=nx*.5+.5;X[yy,xx,4]=ny*.5+.5;X[yy,xx,5]=cod;X[yy,xx,6]=np.clip(em@[.3,.5,.2],0,1);ms[yy,xx]=1
    X=X.reshape(S,2,S,2,7);mq=ms.reshape(S,2,S,2,1);X=(X*mq).sum((1,3))/np.maximum(mq.sum((1,3)),1e-9);mk=mq.sum((1,3))[...,0]>0
    from scipy.ndimage import distance_transform_edt
    ix=distance_transform_edt(~mk,return_distances=False,return_indices=True);X=X[ix[0],ix[1]];u8=lambda a:np.clip(np.round(a*255),0,255).astype(np.uint8);dst=DESTINO+n;os.makedirs(dst,exist_ok=True);Image.fromarray(u8(X[...,:3])).save(dst+'/c.png');Image.fromarray(u8(X[...,3:6])).save(dst+'/n.png')
    # ---- luz que chega em cada ponto, de qualquer lado (9 numeros), com cadeira e mesa fazendo sombra
    rc=RayMeshIntersector(trimesh.Trimesh(np.concatenate([V,cn[0]]),np.concatenate([F,cn[1]+len(V)]),process=False));D=esfera(160);vis=np.zeros((len(LV),len(D)),np.float32);O=LV+LN*.0035
    for j,d_ in enumerate(D): vis[:,j]=~rc.intersects_any(O,np.tile(d_,(len(O),1)))
    x,y,z=D.T;Y=np.stack([np.ones(len(D)),y,z,x,x*y,y*z,3*z*z-1,x*z,x*x-y*y],1);we=np.maximum(LN@D.T,0)+.05;A=np.einsum('vd,di,dj->vij',we,Y,Y)+np.eye(9)*we.sum(1)[:,None,None]*.006;rhs=np.einsum('vd,vd,di->vi',we,vis,Y);sh=np.linalg.solve(A,rhs[...,None])[...,0]
    vs=np.zeros_like(vis)
    for j,d_ in enumerate(D): vs[:,j]=~rt.intersects_any(O,np.tile(d_,(len(O),1)))
    wa=np.maximum(LN@D.T,0);ab=(vs*wa).sum(1)/wa.sum(1);print('  luz',f'{time.time()-t0:.0f}s','coef max',np.abs(sh).max(0).round(2).tolist(),'aberto',round(ab.mean(),2),flush=True)
    # ---- sombra na mesa: aberta pro alto, e da vela de cada lado
    gx,gz=np.meshgrid(np.linspace(-.42,.42,64),np.linspace(.20,.68,40));PT=np.stack([gx.ravel(),np.full(gx.size,cena.MT[0][:,1].max()+.0012),gz.ravel()],1);rs=RayMeshIntersector(trimesh.Trimesh(V,F,process=False));R3=[];D2=esfera(220);D2=D2[D2[:,1]>.02];ac=np.zeros(len(PT))
    for d_ in D2: ac+=d_[1]*~rs.intersects_any(PT,np.tile(d_,(len(PT),1)))
    R3.append(ac/D2[:,1].sum());rg=np.random.default_rng(3)
    for vx in (np.array([-.431,1.035,.618]),np.array([.201,1.045,.612])):
        ac=np.zeros(len(PT))
        for _ in range(20): q=vx+rg.normal(0,.011,3);ac+=~rs.intersects_any(PT,q-PT)   # so ate a vela
        R3.append(ac/20)
    som=np.stack(R3,-1).reshape(40,64,3)
    olh=[]
    for e in c.get('olhos',[]):
        for s_ in ((1,) if e.get('so') else (1,-1)):
            nn_=nz(np.array(e.get('n',(0,0,1)),float)*[s_,1,1]);ce=np.array([e['c'][0]*s_,e['c'][1],0.]);lat=nz(np.cross([0,1,0],nn_));up=np.cross(nn_,lat);rx,ry=e['r']
            alvo=ce+[0,0,.9];TT,_,t=bruto(rt,V,F,alvo[None],np.array([[0,0,-1.]]));z=alvo[2]-t[0];ce[2]=z;rel=H-ce;a=(rel@lat)/rx;b_=(rel@up)/ry;pr=rel@nn_;rr=np.hypot(a,b_);q=(rr>1.12)&(rr<1.7)&(b_>-.2)&(np.abs(pr)<max(rx,ry)*1.3)&((ns@nn_)>.1);cl=np.median(cor[q],0) if q.sum()>20 else np.array([.1,.08,.06]);olh.append(dict(c=ce.round(4).tolist(),n=nn_.round(4).tolist(),r=[rx,ry],cor=np.round(cl,4).tolist()));print('  olho',n,ce.round(3),'palpebra',cl.round(3),q.sum())
    # ---- grava cru
    M2=Mg[vi];ix=np.argsort(-M2,1)[:,:4];wt=np.take_along_axis(M2,ix,1);wt/=wt.sum(1,keepdims=True);wq=np.round(wt*255).astype(int);wq[:,0]+=255-wq.sum(1);lo,hi=LV.min(0)-.002,LV.max(0)+.002;emi=map_coordinates(X[...,6],[uv[:,1]*S-.5,uv[:,0]*S-.5],order=1,mode='nearest')
    S_={'pos':(np.c_[np.round((LV-lo)/(hi-lo)*65535),np.round(np.clip(ab,0,1)*65535)].astype(np.uint16)),'nor':np.c_[np.round(LN*127),np.round(emi*127)].astype(np.int8),'uv':np.round(np.clip(uv,0,1)*65535).astype(np.uint16),'osso':ix.astype(np.uint8),'peso':wq.astype(np.uint8),'v0':np.round(np.clip(sh[:,:4]/1.6,-1,1)*127).astype(np.int8),'v1':np.round(np.clip(sh[:,4:8]/1.6,-1,1)*127).astype(np.int8),'v2':np.c_[np.round(np.clip(sh[:,8:9]/1.6,-1,1)*127),np.zeros((len(LV),3))].astype(np.int8)}
    for k,a in S_.items(): np.ascontiguousarray(a).tofile(f'{dst}/s_{k}.bin')
    fi.astype(np.uint32).tofile(dst+'/s_idx.bin');u8(som).tofile(dst+'/sombra.bin');jt={k:p['junta'][k].round(4).tolist() for k in('quadril','peito','cabeca','bracoE','anteE','maoE','bracoD','anteD','maoD')};jt.update(pontaE=p['ponta']['maoE'].round(4).tolist(),pontaD=p['ponta']['maoD'].round(4).tolist(),topo=[0,float(V[:,1].max().round(4)),float(V[V[:,1].argmax(),2].round(4))])
    json.dump(dict(solido=dict(v=len(LV),i=int(fi.size),min=lo.round(5).tolist(),max=hi.round(5).tolist(),fluxos={k:dict(n=a.shape[1],t=a.dtype.name) for k,a in S_.items()},junta=jt,olhos=olh,**({'brasa':c['brasa']} if 'brasa' in c else {}),sombra=dict(x=[-.42,.42],z=[.20,.68],w=64,h=40))),open(f'{dst}/{n}.json','w'));np.savez_compressed(dst+'/leve.npz',V=LV,N=LN,F=fi,U=uv);print('  pronto',n,len(LV),'v',len(fi),'t',f'{time.time()-t0:.0f}s',flush=True);return LV,LN,fi,uv,X
def leve(n):
    d=np.load(DESTINO+n+'/leve.npz');im=np.asarray(Image.open(DESTINO+n+'/c.png').convert('RGBA'));return dict(V=d['V'],N=d['N'],F=d['F'],U=d['U'],C=np.ones_like(d['V']),K=np.zeros(len(d['F']),int),P=np.zeros(len(d['F']),int),mats=[dict(nome='x',cor=im,f=np.ones(4),alfa='OPAQUE',corte=.5,nr=None,em=None,fe=np.zeros(3),set=0)])
if __name__=='__main__':
    for n in sys.argv[1:]: faz(n)
