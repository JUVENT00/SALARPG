# miniatura de mesa: pega o monstro pronto, põe numa base de pedra esculpida, enxuga a malha e assa cor, relevo e sombra numa textura só
import sys; sys.path.insert(0,'/home/claude/bichos')
from assa import *
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
D='/home/claude/arte/'
def quadro(g,ia,t):
    """põe o boneco na pose do instante t da animação"""
    an=g.j['animations'][ia];N=g.j['nodes']
    for c in an['channels']:
        s=an['samplers'][c['sampler']];n=c['target'].get('node');p=c['target']['path']
        if n is None or p=='weights': continue
        T=g.ac(s['input']).ravel().astype(float);V=g.ac(s['output']).astype(float);cub=s.get('interpolation')=='CUBICSPLINE'
        if cub: V=V.reshape(len(T),3,-1)[:,1]
        i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-1));j=min(i+1,len(T)-1);f=0 if T[j]==T[i] else np.clip((t-T[i])/(T[j]-T[i]),0,1);a,b=V[i],V[j]
        if p=='rotation':
            if a@b<0: b=-b
            v=a*(1-f)+b*f;v/=np.linalg.norm(v)
        else: v=a*(1-f)+b*f
        x=N[n]
        if 'matrix' in x:
            m=np.array(x.pop('matrix'),float).reshape(4,4).T;sc=np.linalg.norm(m[:3,:3],axis=0);x['translation']=m[:3,3].tolist();x['scale']=sc.tolist();from scipy.spatial.transform import Rotation as Ro;x['rotation']=Ro.from_matrix(m[:3,:3]/sc).as_quat().tolist()
        x[p]=v.tolist()
    g.M=[None]*len(N)
    for i in range(len(N)): g.mundo(i)
def hash2(p): q=np.sin(np.stack([p[...,0]*127.1+p[...,1]*311.7,p[...,0]*269.5+p[...,1]*183.3],-1))*43758.5453;return q-np.floor(q)
def pedras(x,z,esc,sem):
    """piso de pedra: devolve a distância até a borda da pedra e o número dela"""
    p=np.stack([x,z],-1)*esc+sem;i=np.floor(p);f=p-i;d1=np.full(x.shape,9.);d2=d1.copy();qual=np.zeros(x.shape)
    for a in (-1,0,1):
        for b in (-1,0,1):
            o=hash2(i+[a,b])*.72+.14+[a,b]-f;d=np.linalg.norm(o,axis=-1);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));d1=np.where(m,d,d1);h=hash2(i+[a,b]+7.7)[...,0];qual=np.where(m,h,qual)
    return d2-d1,qual
def fbm2(x,z,f,sem=0.):
    r=0;a=.5
    for k in range(4):
        p=np.stack([x,z],-1)*f*2**k+sem+k*9.1;i=np.floor(p);u=p-i;u=u*u*(3-2*u);g=lambda a_,b_:hash2(i+[a_,b_])[...,0];r=r+a*((g(0,0)*(1-u[...,0])+g(1,0)*u[...,0])*(1-u[...,1])+(g(0,1)*(1-u[...,0])+g(1,1)*u[...,0])*u[...,1]);a*=.5
    return r/.9375
def base(R,alt,tema,sem):
    """base redonda esculpida: pedra, terra ou raiz em cima e um aro torneado em volta"""
    nt=220;perf=[(0,1.)]+[(r,1.) for r in np.linspace(.03,.90,64)];aro=[(.915,.86),(.925,.83),(.94,.97),(.955,1.02),(.975,1.0),(.99,.9),(.985,.78),(.972,.72),(.975,.64),(.992,.58),(1.0,.44),(1.0,.2),(.99,.05),(.975,0.)];P=perf+aro;th=np.arange(nt)/nt*2*np.pi;V=[];C=[];M=[]
    for k,(r,h) in enumerate(P):
        x=np.cos(th)*r*R;z=np.sin(th)*r*R;y=np.full(nt,h*alt)
        if r<=.90 and k<len(perf):
            b,q=pedras(x/R,z/R,3.1,sem);rel=np.clip(b/.16,0,1)**.5;fb_=fbm2(x/R,z/R,6.,sem);me=np.clip((r-.80)/.1,0,1)
            if tema=='pedra': y+=alt*(.34*rel+.20*(q-.5)+.18*(fb_-.5)-.22)*(1-me*.8);cc=np.stack([.20+.09*q,.185+.075*q,.17+.06*q],-1)*(.45+.75*rel[:,None])*(.7+.6*fb_[:,None]);mg=np.clip((fb_-.52)*5,0,1)*(1-rel*.6);cc=cc*(1-mg[:,None]*.7)+np.array([.055,.085,.02])*mg[:,None]*.7
            elif tema=='terra': y+=alt*(.75*(fb_-.5)+.15*(q-.5))*(1-me*.8);cc=np.array([.13,.082,.045])*(.5+1.1*fb_[:,None]);mg=np.clip((fbm2(x/R,z/R,4.,sem+3)-.47)*6,0,1);cc=cc*(1-mg[:,None]*.85)+np.array([.065,.10,.022])*mg[:,None]*(.5+fb_[:,None])*.85
            else: y+=alt*(.30*rel+.25*(fb_-.5)-.15)*(1-me*.8);cc=np.stack([.16+.05*q,.15+.05*q,.16+.06*q],-1)*(.4+.8*rel[:,None])*(.7+.6*fb_[:,None])
            M+= [0]*nt
        else: cc=np.tile([.085,.052,.03],(nt,1))*(.75+.5*fbm2(th*3,np.full(nt,h*3.),3.,sem)[:,None]);M+=[1 if r>.95 or h<.9 else 0]*nt
        V.append(np.stack([x,y,z],1));C.append(cc)
    V=np.concatenate(V);C=np.concatenate(C);F=[]
    for k in range(len(P)-1):
        a=k*nt+np.arange(nt);b=k*nt+(np.arange(nt)+1)%nt;c=a+nt;d=b+nt
        if k: F+=[np.stack([a,b,c],1),np.stack([b,d,c],1)]
        else: F.append(np.stack([a,d,c],1))
    F=np.concatenate(F);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,i],n) for i in range(3)];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15);s=np.sign((N[F[:,0]]*n).sum(1));
    if np.median(N[:nt*40,1])<0: N=-N;F=F[:,::-1]
    return V,N,C,F
def faz(n,c,S=512):
    t0=time.time();g=Glb(f"{D}glb/{c.get('m',n)}.glb")
    if 'an' in c: quadro(g,c['an'],c.get('t',0))
    m=g.junta(c.get('fora',()));m=normal(m,c.get('giro',0.))
    if 'so' in c:
        q=np.array([any(s in x for s in c['so']) for x in m['nomes']])[m['P']];u,inv=np.unique(m['F'][q],return_inverse=True);m['F']=inv.reshape(-1,3);m['K']=m['K'][q];m['P']=m['P'][q]
        for a in 'VNUC': m[a]=m[a][u]
        m=normal(m)
    if 'corta' in c:
        q=~c['corta'](m['V'])[m['F']].any(1);u,inv=np.unique(m['F'][q],return_inverse=True);m['F']=inv.reshape(-1,3);m['K']=m['K'][q];m['P']=m['P'][q]
        for a in 'VNUC': m[a]=m[a][u]
        m=normal(m)
    if c.get('cor'): # monstro sem textura: pinta pela altura e pela dobra
        m['C']=c['cor'](m['V'],m['N'])
        for x in m['mats']: x['cor']=None;x['f']=np.ones(4)
    V,N,F,K=m['V'],m['N'],m['F'],m['K'];v=visivel(V,F,64,lim=1);F,K=F[v],K[v];print(n,'faces',len(v),'->',len(F),'caixa',np.ptp(V,0).round(2),f'{time.time()-t0:.0f}s',flush=True)
    # tamanho real e base
    H=c['h'];V=V*H;pe=V[V[:,1]<H*.12];Rb=c.get('rb') or float(np.clip(np.percentile(np.linalg.norm(pe[:,[0,2]]-np.median(pe[:,[0,2]],0),axis=1),96)*1.12,.030,.092));ce=np.median(pe[:,[0,2]],0) if c.get('centra') else np.zeros(2);V[:,[0,2]]-=ce;ab=.0085;V[:,1]+=ab*c.get('sobe',.80)
    bV,bN,bC,bF=base(Rb,ab,c.get('tema','pedra'),float(sum(map(ord,n))%97));nv=len(V);mats=m['mats']+[dict(nome='base',cor=None,f=np.ones(4),alfa='OPAQUE',corte=.5,nr=None,em=None,fe=np.zeros(3),set=0,metal=0.)];kb=len(mats)-1
    V=np.concatenate([V,bV]);N=np.concatenate([N,bN]);U=np.concatenate([m['U'],np.zeros((len(bV),2))]);C=np.concatenate([m['C'],bC]);F=np.concatenate([F,bF+nv]);K=np.r_[K,np.full(len(bF),kb)];p=dict(V=V,N=N,U=U,C=C,F=F,K=K,mats=mats)
    # enxuga: o boneco e a base, cada um com a sua conta
    gs=solda(V,2e-7*50);ng=gs.max()+1;cont=np.bincount(gs,minlength=ng);Vg=np.stack([np.bincount(gs,V[:,i],ng) for i in range(3)],1)/cont[:,None];Ng=np.zeros((ng,3));np.add.at(Ng,gs,N);Ng/=np.maximum(np.linalg.norm(Ng,axis=1,keepdims=True),1e-9);Fg=gs[F];ok=(Fg[:,0]!=Fg[:,1])&(Fg[:,1]!=Fg[:,2])&(Fg[:,0]!=Fg[:,2]);Fg=Fg[ok];kk=(K[ok]==kb).astype(int);o=np.argsort(kk,kind='stable');Fg=Fg[o];kk=kk[o];d=f'{D}minis/tmp_{n}';os.makedirs(d,exist_ok=True);esc=1/H;(Vg*esc).astype(np.float32).tofile(d+'/p.bin');Ng.astype(np.float32).tofile(d+'/n.bin');Fg.astype(np.uint32).tofile(d+'/i.bin');n0=int((kk==0).sum());J=[dict(k=0,i0=0,ni=n0*3,alvo=min(c.get('tri',2600),n0),pn=.012,erro=.08),dict(k=1,i0=n0*3,ni=(len(kk)-n0)*3,alvo=420,pn=.01,erro=.05)];json.dump(J,open(d+'/r.json','w'));x=subprocess.run(['node','/home/claude/bichos/reduz.mjs',d],capture_output=True,text=True);assert x.returncode==0,x.stderr[:600]
    R=json.load(open(d+'/r2.json'));I=np.fromfile(d+'/i2.bin',np.uint32).astype(int)
    at=xatlas.Atlas();partes=[]
    for q,pe_ in zip(R,(1.,c.get('pbase',.55))):
        f=I[q['i0']:q['i0']+q['ni']].reshape(-1,3);u,inv=np.unique(f,return_inverse=True);at.add_mesh((Vg[u]*esc*pe_).astype(np.float32),inv.reshape(-1,3).astype(np.uint32),Ng[u].astype(np.float32));partes.append(u)
    co=xatlas.ChartOptions();co.max_cost=2.6;co.normal_deviation_weight=1.5;co.roundness_weight=.02;co.normal_seam_weight=1.6;co.max_iterations=2;po=xatlas.PackOptions();po.resolution=S;po.padding=4;po.bilinear=True;po.bruteForce=True;at.generate(chart_options=co,pack_options=po);vi=[];fi=[];uv=[];eb=[];o=0
    for i,u in enumerate(partes): a,b,e=at[i];vi.append(u[a]);fi.append(b.astype(int)+o);uv.append(e);eb.append(np.full(len(a),i));o+=len(a)
    vi=np.concatenate(vi);fi=np.concatenate(fi);uv=np.concatenate(uv).astype(float);eb=np.concatenate(eb);LV=Vg[vi];LN=Ng[vi].copy();print('  atlas',at.width,at.height,'cartas',at.chart_count,'uso',round(at.utilization,2),'v',len(LV),'t',len(fi),[(q['ni']//3) for q in R],f'{time.time()-t0:.0f}s',flush=True)
    fl=np.cross(LV[fi[:,1]]-LV[fi[:,0]],LV[fi[:,2]]-LV[fi[:,0]]);an=np.zeros_like(LN);[np.add.at(an,fi[:,k],fl) for k in range(3)];g2=solda(LV,1e-5);A2=np.zeros((g2.max()+1,3));np.add.at(A2,g2,an);an=A2[g2];an/=np.maximum(np.linalg.norm(an,axis=1,keepdims=True),1e-15);s=np.sign((an*LN).sum(1));s[s==0]=1;LN=LN*s[:,None];LN=LN*.6+an*.4;LN/=np.maximum(np.linalg.norm(LN,axis=1,keepdims=True),1e-9)
    # assa
    SS=S*2;T,Bc,Q=rasteriza(uv,fi,SS,2.4);yy,xx=np.where(T>=0);tr=T[yy,xx];b=Bc[yy,xx];w=np.clip(np.stack([1-b.sum(1),b[:,0],b[:,1]],1),0,1);w/=w.sum(1,keepdims=True);P=(LV[fi[tr]]*w[...,None]).sum(1);Nn=(LN[fi[tr]]*w[...,None]).sum(1);Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9);tm=trimesh.Trimesh(V*esc,F,process=False);rt=RayMeshIntersector(tm);Ve=V*esc;Pe=P*esc
    hn=np.cross(Ve[F[:,1]]-Ve[F[:,0]],Ve[F[:,2]]-Ve[F[:,0]]);hn/=np.maximum(np.linalg.norm(hn,axis=1,keepdims=True),1e-15);bt=np.full(len(P),-1);bb=np.zeros((len(P),2));bd=np.full(len(P),9.);dm=.045
    for sg in (1,-1):
        D_=Nn*sg;O=Pe-D_*3e-4;TT,B2,t=bruto(rt,Ve,F,O,D_);al=np.where(TT>=0,np.abs((hn[TT]*Nn).sum(1)),0);t=np.abs(t)+np.where(al<.25,.02,0);q=(TT>=0)&(t<dm)&(t<bd);bt[q]=TT[q];bb[q]=B2[q];bd[q]=t[q]
    falta=np.where(bt<0)[0]
    if len(falta):
        ra=np.linalg.norm(np.cross(Ve[F[:,1]]-Ve[F[:,0]],Ve[F[:,2]]-Ve[F[:,0]]),axis=1);rg=np.random.default_rng(1);k=rg.choice(len(F),300000,p=ra/ra.sum());q=rg.random((len(k),2));z=q.sum(1)>1;q[z]=1-q[z];X=Ve[F[k,0]]*(1-q.sum(1))[:,None]+Ve[F[k,1]]*q[:,:1]+Ve[F[k,2]]*q[:,1:];dd,ii=cKDTree(X).query(Pe[falta]);bt[falta]=k[ii];bb[falta]=q[ii]
    cor,em=amostra(p,bt,bb[:,0],bb[:,1]);alfa=cor[:,3];cor=cor[:,:3];w3=np.stack([1-bb.sum(1),bb[:,0],bb[:,1]],1);Hh=(Ve[F[bt]]*w3[...,None]).sum(1);ns=(N[F[bt]]*w3[...,None]).sum(1);ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-9);ns*=np.sign((ns*Nn).sum(1,keepdims=True)+1e-9);rug=np.full(len(bt),.7);met=np.zeros(len(bt));uh=(U[F[bt]]*w3[...,None]).sum(1)
    for k in np.unique(K[bt]):
        q=K[bt]==k;mt=mats[k];j=g.j['materials'][k] if k<len(g.j.get('materials',[])) else {};pb=j.get('pbrMetallicRoughness',{});ru,me=pb.get('roughnessFactor',1.),pb.get('metallicFactor',1.)
        if k==kb: rug[q]=.82;continue
        if 'metallicRoughnessTexture' in pb and not c.get('cor'): a=pega(g.fig(pb['metallicRoughnessTexture']['index']),uh[q]);rug[q]=a[:,1]*ru;met[q]=a[:,2]*me
        else: rug[q]=c.get('rug',max(ru,.35)*.8);met[q]=me if me<.999 else 0
        if mt['nr'] is not None:
            f=F[bt[q]];e1=Ve[f[:,1]]-Ve[f[:,0]];e2=Ve[f[:,2]]-Ve[f[:,0]];u1=U[f[:,1]]-U[f[:,0]];u2=U[f[:,2]]-U[f[:,0]];nn=ns[q];c1=np.cross(e2,nn);c2=np.cross(nn,e1);Tg=c1*u1[:,:1]+c2*u2[:,:1];Bg=-(c1*u1[:,1:]+c2*u2[:,1:]);sg=np.sign((np.cross(e1,e2)*nn).sum(1,keepdims=True)+1e-20);z=sg/np.sqrt(np.maximum(np.maximum((Tg**2).sum(1),(Bg**2).sum(1)),1e-20))[:,None];a=pega(mt['nr'],uh[q])[:,:3]*2-1;x=Tg*z*a[:,:1]+Bg*z*a[:,1:2]+nn*np.maximum(a[:,2:3],.2);ns[q]=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    # sombra nas dobras
    red=(yy%2==0)&(xx%2==0);ri=np.where(red)[0];Di=esfera(96);oc=np.zeros(len(ri));pe_=np.zeros(len(ri))
    for d_ in Di:
        co_=Nn[ri]@d_;i=np.where(co_>.05)[0];TT=rt.intersects_id(Hh[ri][i]+Nn[ri][i]*.003,np.tile(d_,(len(i),1)),multiple_hits=False,return_locations=True);h=np.full(len(i),9.);h[TT[1]]=np.linalg.norm(TT[2]-Hh[ri][i][TT[1]],axis=1);oc[i]+=co_[i]*np.clip(h/.34,0,1)**.7;pe_[i]+=co_[i]
    ao=oc/np.maximum(pe_,1e-6);AO=np.ones((S,S));AO[yy[ri]//2,xx[ri]//2]=ao;ms=np.zeros_like(AO);ms[yy[ri]//2,xx[ri]//2]=1;AO=gaussian_filter(AO*ms,.8)/np.maximum(gaussian_filter(ms,.8),1e-4);ao=np.clip(map_coordinates(AO,[yy/2-.25,xx/2-.25],order=1,mode='nearest'),0,1)
    gn=c.get('ganho',1.);dk=K[bt]!=kb;cor=np.where(dk[:,None],np.clip(cor*gn,0,1),cor);L=cor@[.2126,.7152,.0722];sat=c.get('sat',1.1);cor=np.clip(L[:,None]+(cor-L[:,None])*sat,0,1);cor=.008+cor*.74;cor*=(.16+.84*ao**1.2)[:,None]
    # pincel seco: o que fica alto pega mais luz, como miniatura pintada à mão
    f=fi[tr];e1=LV[f[:,1]]-LV[f[:,0]];e2=LV[f[:,2]]-LV[f[:,0]];u1=uv[f[:,1]]-uv[f[:,0]];u2=uv[f[:,2]]-uv[f[:,0]];c1=np.cross(e2,Nn);c2=np.cross(Nn,e1);Tg=c1*u1[:,:1]+c2*u2[:,:1];Bg=c1*u1[:,1:]+c2*u2[:,1:];sg=np.sign((np.cross(e1,e2)*Nn).sum(1,keepdims=True)+1e-20);z=sg/np.sqrt(np.maximum(np.maximum((Tg**2).sum(1),(Bg**2).sum(1)),1e-30))[:,None];Tg*=z;Bg*=z;cz=(ns*Nn).sum(1);a11=(Tg*Tg).sum(1);a12=(Tg*Bg).sum(1);a22=(Bg*Bg).sum(1);b1=(ns*Tg).sum(1);b2=(ns*Bg).sum(1);de=a11*a22-a12**2;de=np.where(np.abs(de)<1e-6,1e-6,de);nx=(b1*a22-b2*a12)/de;ny=(b2*a11-b1*a12)/de;cz=np.maximum(cz,.15);l=np.sqrt(nx**2+ny**2+cz**2);nx/=l;ny/=l
    cod=np.where(met>.5,np.clip(rug,.05,.98)*.5,.5+np.clip(rug,.05,1)*.5);X=np.zeros((SS,SS,7));ms=np.zeros((SS,SS));X[yy,xx,:3]=l2s(cor);X[yy,xx,3]=nx*.5+.5;X[yy,xx,4]=ny*.5+.5;X[yy,xx,5]=cod;X[yy,xx,6]=np.clip(em@[.3,.5,.2]*c.get('brilho',1.),0,1);ms[yy,xx]=1
    X=X.reshape(S,2,S,2,7);mq=ms.reshape(S,2,S,2,1);X=(X*mq).sum((1,3))/np.maximum(mq.sum((1,3)),1e-9);mk=mq.sum((1,3))[...,0]>0;ix=distance_transform_edt(~mk,return_distances=False,return_indices=True);X=X[ix[0],ix[1]];u8=lambda a:np.clip(np.round(a*255),0,255).astype(np.uint8);dst=D+'minis/'+n;os.makedirs(dst,exist_ok=True);Af=np.zeros((SS,SS));Af[yy,xx]=np.where(np.array([x['alfa']!='OPAQUE' for x in mats])[K[bt]],alfa,1.);Af=(Af*ms).reshape(S,2,S,2).sum((1,3))/np.maximum(ms.reshape(S,2,S,2).sum((1,3)),1e-9);Af=Af[ix[0],ix[1]];tem=bool(c.get('alfa'));Image.fromarray(u8(np.dstack([X[...,:3],Af]) if tem else X[...,:3])).save(dst+'/c.png');Image.fromarray(u8(X[...,3:6])).save(dst+'/n.png')
    emi=map_coordinates(X[...,6],[uv[:,1]*S-.5,uv[:,0]*S-.5],order=1,mode='nearest');aro=(eb==1)&(np.linalg.norm(LV[:,[0,2]],axis=1)>Rb*.955);lo,hi=LV.min(0)-1e-4,LV.max(0)+1e-4
    np.c_[np.round((LV-lo)/(hi-lo)*65535),np.round(aro*65535.)].astype(np.uint16).tofile(dst+'/s_pos.bin');np.c_[np.round(LN*127),np.round(emi*127)].astype(np.int8).tofile(dst+'/s_nor.bin');np.round(np.clip(uv,0,1)*65535).astype(np.uint16).tofile(dst+'/s_uv.bin');fi.astype(np.uint32).tofile(dst+'/s_idx.bin')
    json.dump(dict(solido=dict(v=len(LV),i=int(fi.size),min=lo.round(5).tolist(),max=hi.round(5).tolist(),fluxos=dict(pos=dict(n=4,t='uint16'),nor=dict(n=4,t='int8'),uv=dict(n=2,t='uint16'))),rb=round(Rb,4),alfa=bool(c.get('alfa')),h=round(float(LV[:,1].max()),4)),open(f'{dst}/{n}.json','w'));print('  pronto',n,'base',round(Rb,3),'sem toque',len(falta),'sombra',round(ao.mean(),2),f'{time.time()-t0:.0f}s',flush=True)
