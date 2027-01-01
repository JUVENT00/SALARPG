# Junta o lobo inteiro: malha solida + fios, com luz pre-calculada (sombra suave da lareira, vela e janela, e oclusao)
import sys
from caminhos import MESA,REPO
import numpy as np, math, pickle, json, time, os
import trimesh, fast_simplification as fs
from trimesh.ray.ray_pyembree import RayMeshIntersector
from scipy.spatial import cKDTree
import lobo_cabeca as L, lobo_corpo as C
import pelo
from pelo import nrm, normais, PRETO, CREME, BRANCO, CINZA, CINZAE, s2l, fb
OUT=MESA+'/out/';t0=time.time()
rng=np.random.default_rng(2)
sc=C.CESC;CB=C.CABECA
H=np.load(MESA+'/build/cabeca_raw.npz');D=np.load(MESA+'/build/corpo_raw.npz');V=pickle.load(open(MESA+'/build/vestuario.pkl','rb'))
SALA=pickle.load(open(MESA+'/build/sala.pkl','rb'));_L=SALA['LUZ'];pc=lambda w: np.array([-(w[2]+.76)*100,w[1]*100,(w[0]+.86)*100]);tc=lambda q: np.array([q[2]*100,q[1]*100,q[0]*100])
LUZ={'fogo':(pc(_L['fogo']['c']),tc(_L['fogo']['s'])),'vela':(pc(_L['velas'][1]),np.array([2.4,3.2,2.4])),'janela':(pc(_L['janela']['c']),tc(_L['janela']['s']))}
CAM={'t':{'la':0,'malha':1,'linho':2,'couro':3,'couro2':4,'remendo':5,'linha':6,'cordao':6,'bronze':7,'ferro':7,'furo':10,'unha':8,'nariz':9,'pele':10}}
def simp(v,f,alvo):
    a,b=v.astype(np.float32),f.astype(np.int32)
    for _ in range(8):
        if len(b)<=alvo*1.04: break
        a,b=fs.simplify(a,b,target_count=int(alvo),agg=5.0)
    return a.astype(float),b
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- ossos
OS=['raiz','peito','pescoco','cabeca','orelhaE','orelhaD']+['dedoE%d'%i for i in range(5)]+['dedoD%d'%i for i in range(5)]
PIV=[[0,80,-6],[0,92,-6],[0,111,-6],list(CB+np.array([0,-3.,-7.5])*sc),list(CB+L.EB*sc),list(CB+L.EB*[-1,1,1]*sc)]
EIX=[[1,0,0]]*6
for m in range(2):
    for k in range(5):
        p=C.DED[k,0];c=math.cos(C.MDIR[m]);s=math.sin(C.MDIR[m]);l=-p[1] if m==0 else p[1]
        PIV.append([C.PUN[m,0]+p[0]*s+l*c,C.TAMPO+p[2],C.PUN[m,2]+p[0]*c-l*s]); d=C.DED[k,1]-C.DED[k,0];dl=-d[1] if m==0 else d[1]
        fw=nrm(np.array([d[0]*s+dl*c,0,d[0]*c-dl*s]));EIX.append(list(np.cross([0,1,0],fw)))
def osso_cabeca(P):
    q=(P-CB)/sc; a=np.array([0,-1.,-8.]);b=np.array([0,-15.,-13.]);t=((q-a)@(b-a))/((b-a)@(b-a))
    # so conta como pescoco o que ta atras/baixo
    n=len(P);o=np.zeros((n,3));w1=ss(.02,.62,t)*ss(3.,-1.,q[:,2]); alto=t>.62
    o[:,0]=3;o[:,1]=2;o[:,2]=w1
    w2=ss(.62,1.05,t); o[alto,0]=2;o[alto,1]=1;o[alto,2]=w2[alto]
    ax=L.head_aux(q);ev=ax[:,3];de=ax[:,7];or_=(de<1.6)&(ev>.0)&(q[:,1]>5.0)
    o[or_,0]=3;o[or_,1]=np.where(q[or_,0]>0,4,5);o[or_,2]=ss(.02,.30,ev[or_]);return o
def osso_mao(P):
    n=len(P);o=np.zeros((n,3));m=(P[:,0]<4).astype(int);c=np.cos(C.MDIR)[m];s=np.sin(C.MDIR)[m];px=P[:,0]-C.PUN[m,0];pz=P[:,2]-C.PUN[m,2]
    a=px*s+pz*c;l=px*c-pz*s;b=np.where(m==0,-l,l);h=P[:,1]-C.TAMPO;Lc=np.stack([a,b,h],1);bd=np.full(n,1e9);tt=np.zeros(n);q=np.zeros(n,int)
    for k in range(5):
        for j in range(3):
            p=C.DED[k,j];r=C.DED[k,j+1];d=r-p;u=np.clip(((Lc-p)@d)/(d@d),0,1);dd=np.linalg.norm(Lc-p-d*u[:,None],axis=1);w=dd<bd;bd[w]=dd[w];tt[w]=(j+u[w])/3;q[w]=k
    o[:,1]=6+m*5+q;o[:,2]=ss(.02,.26,tt)*(bd<3.2);return o
def osso_roupa(P):
    o=np.zeros((len(P),3));o[:,1]=1;o[:,2]=ss(70,97,P[:,1])*(1-ss(23,33,np.abs(P[:,0]))*ss(104,86,P[:,1]));return o
# ---------- malha solida
MV=[];MN=[];MU=[];MF=[];MC=[];ML=[];MO=[];MM=[];off=0
def poe(v,n,u,f,cor,cam,osso,met=0.):
    global off
    k=len(v);MV.append(v);MN.append(n);MU.append(u);MF.append(f+off);MC.append(np.broadcast_to(cor,(k,3)).copy());ML.append(np.full(k,cam));MO.append(osso);MM.append(np.broadcast_to(met,(k,)).copy());off+=k
# pele da cabeca
hv,hf=H['v'],H['f'];hn=normais(hv,hf);v,f=simp(hv,hf,17000)
# tira o que a gola esconde
keep=(v[f].mean(1)[:,1]>-14.2);f=f[keep];us=np.unique(f);mp=-np.ones(len(v),int);mp[us]=np.arange(len(us));v=v[us];f=mp[f]
_,ix=cKDTree(hv).query(v,k=4,workers=2);n=nrm(hn[ix].sum(1))
_,le,_,cb,ct,k,Q,sx=pelo.campos(v,None);aux=L.head_aux(v);op,lip,ew,ev,eu,dn,re,de=aux.T
col=cb*.42*(1-.35*np.clip(k,0,1))[:,None]
an=np.exp(-(np.maximum(op-.12,0)/.26)**2)[:,None];col=col*(1-an)+PRETO*.55*an
bl=np.clip(lip*1.7-.1,0,1)[:,None];col=col*(1-bl)+(PRETO*.5+np.array([.012,.004,.004]))*bl
dent=((re<L.ER+.22)&(op<.12))[:,None];col=np.where(dent,np.array([.030,.014,.012]),col)
ea=((ev>.1)&(de<.4))[:,None];fr=ea[:,0]&((n*np.array([math.sin(math.radians(30)),0,math.cos(math.radians(30))])*np.stack([sx,np.ones(len(v)),np.ones(len(v))],1)).sum(1)>.15)
col=np.where(fr[:,None],np.array([.13,.070,.055]),col)
ms=np.zeros(len(v));ms=np.maximum(an[:,0]*.85,bl[:,0]*.8)  # molhado
P=v*sc+CB;poe(P,n,np.stack([P[:,0]*.05+P[:,2]*.03,P[:,1]*.05],1),f,col,10,osso_cabeca(P),0.);MOL=[(off-len(v),ms)]
# nariz
v,f=simp(H['nv'],H['nf'],5200);_,ix=cKDTree(H['nv']).query(v,k=3);nn=normais(H['nv'],H['nf']);n=nrm(nn[ix].sum(1));P=v*sc+CB;o=np.zeros((len(v),3));o[:,0]=3
cn=np.tile([.021,.017,.018],(len(v),1));_q=np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],1)
def _seg(p,a,b): a=np.array(a);b=np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None];return np.linalg.norm(p-a-(b-a)*t,axis=1)
_dn=np.minimum(np.minimum(_seg(_q,(.66,-.62,15.3),(.58,-.66,14.0))-.30,_seg(_q,(.82,-.74,15.5),(1.28,-.96,15.0))-.18),_seg(_q,(1.28,-.96,15.0),(1.66,-.94,14.35))-.10);_su=_seg(_q,(0,-.05,15.7),(0,-4.,14.7))-.07
dz=np.maximum(np.exp(-(np.clip(_dn,0,None)/.10)**2)*(v[:,2]<15.62),.75*np.exp(-(np.clip(_su,0,None)/.07)**2))[:,None];cn=cn*(1-.86*dz)
poe(P,n,np.stack([v[:,0]*.17+(15.6-v[:,2])*.17*np.sign(v[:,0])*np.clip(np.abs(v[:,0])-.3,0,1),v[:,1]*.17-(15.6-v[:,2])*.17*np.clip(v[:,1]+1.0,0,1)],1),f,cn,9,o,.0)
# maos
v,f=simp(D['v'],D['f'],13000);hn2=normais(D['v'],D['f']);_,ix=cKDTree(D['v']).query(v,k=3,workers=2);n=nrm(hn2[ix].sum(1))
h=v[:,1]-C.TAMPO;pal=ss(.3,-.5,n[:,1])*(h<3.2);c1=np.tile([.060,.050,.043],(len(v),1))*(.8+.4*ss(-.5,.5,fb(v*.5,3)))[:,None];c1=c1*(1-pal[:,None])+np.array([.030,.022,.020])*pal[:,None]
poe(v,n,np.stack([v[:,0]*.06,v[:,2]*.06],1),f,c1,10,osso_mao(v))
# garras: escuras, mais claras na ponta, sujeira na raiz
gv,gf,gu,gi=D['gv'],D['gf'],D['gu'],D['gi'];gn=normais(gv,gf);t=gu[:,1];c1=np.array([.030,.024,.020])*(1-t)[:,None]+np.array([.115,.085,.058])*(t**1.6)[:,None]
suj=np.exp(-((t-.14)/.13)**2)[:,None];c1=c1*(1-.55*suj)+np.array([.040,.026,.015])*.55*suj
o=np.zeros((len(gv),3));o[:,1]=6+gi;o[:,2]=1;poe(gv,gn,np.stack([gu[:,0]*.6+gi*.13,t*.35+gi*.37],1),gf,c1,8,o)
# tronco por baixo da gola (pra nao ter buraco escuro)
tv,tf=simp(D['bv'],D['bf'],9000);q=tv[tf].mean(1);tf=tf[(q[:,1]>93)&(q[:,1]<121)&(np.abs(q[:,0])<23)];us=np.unique(tf);mp=-np.ones(len(tv),int);mp[us]=np.arange(len(us));tv=tv[us];tf=mp[tf];tn=normais(tv,tf);o=np.zeros((len(tv),3));o[:,1]=1;o[:,2]=ss(70,97,tv[:,1]);poe(tv-tn*.25,tn,np.stack([tv[:,0]*.034,tv[:,1]*.034],1),tf,np.array([.16,.125,.085]),2,o)
# roupas
TIN={'la':np.array([.060,.078,.045]),'malha':np.array([.120,.082,.054]),'linho':np.array([.400,.330,.235]),'couro':np.array([.130,.062,.030]),'couro2':np.array([.062,.034,.019]),'remendo':np.array([.190,.115,.066]),'linha':np.array([.360,.280,.170]),'cordao':np.array([.110,.068,.036]),'bronze':np.array([.50,.285,.105]),'ferro':np.array([.20,.19,.18]),'furo':np.array([.008,.006,.005])}
ESC={'la':3.4,'malha':5.5,'linho':3.4,'couro':2.7,'couro2':3.,'remendo':5.,'linha':6.,'cordao':6.,'bronze':14.,'ferro':14.,'furo':5.}
capaP=np.concatenate([x[0] for x in V['capa']])
for nome,l in V.items():
    for (P,N,U,F,mt,ex) in l:
        P=np.asarray(P);us=np.unique(F);mp=-np.ones(len(P),int);mp[us]=np.arange(len(us));F=mp[F];P=P[us];N=nrm(N[us]);U=U[us];ex=None if ex is None else ex[us]
        c=np.tile(TIN[mt],(len(P),1));g=fb(P*.16,5);g2=fb(P*.6,6)
        if mt=='la':
            vv=ex[:,1] if ex is not None else .5; suj=np.clip(ss(.70,1.0,vv)*.75+g*.7-.05,0,1);c=c*(1+.35*g)[:,None];c=c*(1-suj[:,None]*.6)+np.array([.060,.044,.028])*suj[:,None]*.6
            sol=ss(.55,.95,N[:,1]);c=c*(1+.40*sol)[:,None]+np.array([.012,.010,.004])*sol[:,None]
        elif mt=='linho': suj=np.clip(.35+g*1.1+.25*g2,0,1);c=c*(1-suj[:,None]*.42)+np.array([.16,.115,.07])*suj[:,None]*.42
        elif mt in('couro','couro2'):
            gasto=np.clip(g2*1.3+.10,0,1)*.55;c=c*(1+.45*g)[:,None];c=c*(1-gasto[:,None]*.45)+np.array([.245,.150,.085])*gasto[:,None]*.45
            if nome=='colete':
                from couro import vao as _v
                e=np.abs(P[:,0])-np.array([_v(y) for y in P[:,1]]);b=np.exp(-((e-.10)/.28)**2);c=c*(1-b[:,None]*.6)+np.array([.30,.185,.105])*b[:,None]*.6
                c*= (1-.45*np.exp(-((e-1.45)/.22)**2))[:,None]
        elif mt=='linha': c=c*rng.uniform(.72,1.15)*(1+.3*g)[:,None]
        elif mt=='malha': c=c*(1+.4*g)[:,None]
        elif mt in('bronze','ferro'): c=c*(1+.35*g2)[:,None]
        met=1. if mt in('bronze','ferro') else 0.
        poe(P,N,U*ESC[mt],F,c,CAM['t'][mt],osso_roupa(P),met)
Mv=np.concatenate(MV);Mn=nrm(np.concatenate(MN));Mu=np.concatenate(MU);Mf=np.concatenate(MF);Mc=np.clip(np.concatenate(MC),0,1);Ml=np.concatenate(ML);Mo=np.concatenate(MO);Mm=np.concatenate(MM)
def _R(ax,g):
    a=math.radians(g);c,k=math.cos(a),math.sin(a);return np.array({'x':[[1,0,0],[0,c,-k],[0,k,c]],'y':[[c,0,k],[0,1,0],[-k,0,c]],'z':[[c,-k,0],[k,c,0],[0,0,1]]}[ax])
def _T(R,p): M=np.eye(4);M[:3,:3]=R;M[:3,3]=np.array(p)-R@np.array(p);return M
PO=[np.eye(4) for _ in OS];PO[2]=_T(_R('y',-8),PIV[2]);PO[3]=PO[2]@_T(_R('y',-19)@_R('x',4.5)@_R('z',3.5),PIV[3]);PO[4]=PO[3]@_T(_R('y',6)@_R('z',-3),PIV[4]);PO[5]=PO[3]@_T(_R('y',-16)@_R('z',5),PIV[5]);PO=np.array(PO)
def posa(P,o):
    a=o[:,0].astype(int);b=o[:,1].astype(int);w=o[:,2:3];q=np.c_[P,np.ones(len(P))];return np.einsum('nij,nj->ni',PO[a][:,:3],q)*(1-w)+np.einsum('nij,nj->ni',PO[b][:,:3],q)*w
def gira(N,o):
    a=o[:,0].astype(int);b=o[:,1].astype(int);w=o[:,2:3];return nrm(np.einsum('nij,nj->ni',PO[a][:,:3,:3],N)*(1-w)+np.einsum('nij,nj->ni',PO[b][:,:3,:3],N)*w)
Mv=posa(Mv,Mo);Mn=gira(Mn,Mo)
mol=np.zeros(len(Mv))
for a,b in MOL: mol[a:a+len(b)]=b
print('solido',len(Mv),'v',len(Mf),'t',f'{time.time()-t0:.0f}s',flush=True)
# ---------- luz pre-calculada
mesa=trimesh.creation.box((500,4,124));mesa.apply_translation((0,C.TAMPO-2.0,24+62))
_sv=np.concatenate([p['P'] for p in SALA['PART']]);_o=0;_sf=[]
for p in SALA['PART']: _sf.append((p['F'] if p['g'] not in('trono','escudo') else p['F'][:0])+_o);_o+=len(p['P'])
_sv=np.stack([-(_sv[:,2]+.76)*100,_sv[:,1]*100,(_sv[:,0]+.86)*100],1);enc=trimesh.Trimesh(_sv,np.concatenate(_sf),process=False)      # a sala toda faz sombra nele
olhos=[trimesh.creation.icosphere(3,L.ER*sc) for _ in range(2)]
OP=[(PO[3]@np.r_[L.EYE*[q,1,1]*sc+CB,1.])[:3] for q in (1,-1)]
for q,o in zip(OP,olhos): o.apply_translation(q)
bv,bf=simp(D['bv'],D['bf'],9000)
occ=trimesh.util.concatenate([trimesh.Trimesh(Mv,Mf,process=False),trimesh.Trimesh(bv,bf,process=False),mesa,enc]+olhos)
from embreex import rtcore_scene as _rt
from embreex.mesh_construction import TriangleMesh as _TM
_S=_rt.EmbreeScene();_TM(_S,np.asarray(occ.vertices,np.float32),np.asarray(occ.faces,np.int32))
def livre(P,Dr,tm=70.):
    return _S.run(P.astype(np.float32),Dr.astype(np.float32),np.broadcast_to(np.float32(tm),(len(P),)).astype(np.float32).copy(),query='OCCLUDED')<0
def hemis(n):
    i=np.arange(n)+.5;r=np.sqrt(i/n);a=i*2.399963;return np.stack([r*np.cos(a),r*np.sin(a),np.sqrt(1-r*r)],1)
def base(N):
    s=np.where(N[:,2:3]>=0,1.,-1.);a=-1/(s+N[:,2:3]);b=N[:,0:1]*N[:,1:2]*a
    return np.concatenate([1+s*N[:,0:1]**2*a,s*b,-s*N[:,0:1]],1),np.concatenate([b,s+N[:,1:2]**2*a,-N[:,1:2]],1)
def luz(P,N,eps=.12,nao=40,nl=14,Pl=None):
    n=len(P);X,Y=base(N);hd=hemis(nao);O=P+N*eps;ac=np.zeros(n);bn=np.zeros((n,3))
    for d in hd:
        w=X*d[0]+Y*d[1]+N*d[2];l=livre(O,w);ac+=l;bn+=w*l[:,None]
    ac/=nao;bn=nrm(bn+N*1e-3);r=[ac]
    Q=O if Pl is None else Pl
    for nome,(c,s) in LUZ.items():
        u=np.zeros(n)
        for i in range(nl):
            a=c+s*rng.uniform(-1,1,(n,3));dd=a-Q;dl_=np.linalg.norm(dd,axis=1);u+=livre(Q,dd/dl_[:,None],dl_-(.6 if nome!='janela' else 9.))
        r.append(u/nl)
    return np.stack(r,1),bn
vis,bn=luz(Mv,Mn,eps=.10)
print('luz solido',f'{time.time()-t0:.0f}s',flush=True)
# ---------- fios
fa=[]
def resamp(X,K=6):
    k=X.shape[1];a=np.linspace(0,k-1,K);i=np.minimum(a.astype(int),k-2);t=(a-i)[None,:,None];return X[:,i]*(1-t)+X[:,i+1]*t
def pega(nome,esc=None):
    h=dict(np.load(MESA+f'/build/{nome}.npz'))
    if esc: h['X']=h['X']*sc+CB;h['larg']=h['larg']*sc;h['le']=h['le']*sc
    return h
def grupo(h,osf,alvo,zona):
    n=len(h['X']);X=resamp(h['X']);N=h['N'];sel=np.arange(n)
    if n>alvo: sel=sel[:alvo]      # ja vem em ordem aleatoria
    f=math.sqrt(n/max(1,len(sel)))
    return dict(X=X[sel],N=N[sel],cb=h['cb'][sel],ct=h['ct'][sel],k=h['k'][sel],larg=h['larg'][sel]*min(f,1.5),le=h['le'][sel],oss=osf(h['X'][sel,0]),z=np.full(len(sel),zona))
hc=pega('pelo_cabeca',True);vi=hc['X'][:,0,1]>CB[1]-11.6*sc
for q in hc: hc[q]=hc[q][vi]
G=[grupo(hc,osso_cabeca,62000,0),grupo(pega('pelo_maos'),osso_mao,24500,1),grupo(pega('pelo_peito'),osso_roupa,4200,2)]
# fiapos da roupa, bigodes, cilios
def solto(L_,osf,zona):
    X=resamp(np.array([a for a,_,_ in L_]));n=len(X);c=np.array([c for *_,c in L_]);w=np.array([b for _,b,_ in L_]);d=nrm(X[:,1]-X[:,0]);N=nrm(np.cross(d,rng.normal(size=(n,3))))
    return dict(X=X,N=N,cb=c,ct=c*1.1,k=np.zeros(n),larg=w,le=np.linalg.norm(np.diff(X,axis=1),axis=2).sum(1),oss=osf(X[:,0]),z=np.full(n,zona))
fi=np.load(MESA+'/build/fiapos.npy',allow_pickle=True);G.append(solto([(a,b*1.3,c) for a,b,c in fi],osso_roupa,3))
big=[]
for s in (1,-1):
    for r in range(4):
        for c in range(6):
            p=np.array([2.6,-1.3-.55*r,12.6-.62*c-.2*r]);q=p.copy()
            for _ in range(14):
                sd=L.head_field(q[None])[0];g=pelo.grad(q[None],L.head_field)[0];q=q-g*sd*.8
            n=pelo.grad(q[None],L.head_field)[0];co=rng.uniform(4.2,8.0)*(1-.06*r);d=nrm(n*.62+np.array([.35,-.22-.05*r+rng.normal(0,.05),-.62+rng.normal(0,.08)]));Xs=[q-n*.05]
            for i in range(1,7): d=nrm(d+np.array([-.02,-.05,-.075]));Xs.append(Xs[-1]+d*co/6)
            Xs=np.array(Xs)*[s,1,1]*sc+CB;big.append((Xs,.052,(PRETO*1.5 if rng.random()<.45 else BRANCO)))
    # sobrancelha comprida
    for i in range(5):
        q=np.array([2.6+.5*i*.5,4.0,2.9-.25*i]); 
        for _ in range(14): sd=L.head_field(q[None])[0];g=pelo.grad(q[None],L.head_field)[0];q=q-g*sd*.8
        d=nrm(np.array([.35+.1*i,.75,.25]));Xs=[q];co=rng.uniform(2.6,4.2)
        for _ in range(6): d=nrm(d+np.array([.05,-.10,-.10]));Xs.append(Xs[-1]+d*co/6)
        big.append((np.array(Xs)*[s,1,1]*sc+CB,.045,PRETO*1.4))
    # cilios
    e=L.EYE;cy,sy=math.cos(L.EYAW),math.sin(L.EYAW);cr,sr=math.cos(L.EROLL),math.sin(L.EROLL);cp,sp=math.cos(L.EPIT),math.sin(L.EPIT)
    def mundo(X_,Y_,Z_):
        a=cr*X_-sr*Y_;b=sr*X_+cr*Y_;Y2=cp*b-sp*Z_;Z2=sp*b+cp*Z_;return np.array([cy*a+sy*Z2,Y2,-sy*a+cy*Z2])
    for i in range(46):
        hx=rng.uniform(-.75,.98);yu=.70*(1-abs(hx)**2.3)*(1-.16*hx)+.10;x=hx*1.46;r=L.ER+.24;z=math.sqrt(max(.05,r*r-x*x-yu*yu));p0=mundo(x,yu,z)+e;d=nrm(mundo(x*.35,.35,z*.9));Xs=[p0];co=rng.uniform(.55,1.05)*(.7+.5*max(0,hx))
        for _ in range(6): d=nrm(d+mundo(0,.10,-.03)*.8);Xs.append(Xs[-1]+d*co/6)
        big.append((np.array(Xs)*[s,1,1]*sc+CB,.040,PRETO*.6))
G.append(solto(big,osso_cabeca,4))
F={k:np.concatenate([g[k] for g in G]) for k in G[0]};n=len(F['X']);F['X']=posa(F['X'].reshape(-1,3),np.repeat(F['oss'],6,0)).reshape(-1,6,3);F['N']=gira(F['N'],F['oss']);print('fios',n,flush=True)
mid=F['X'][:,2];pt=F['X'][:,4];nf=F['N'];el=(F['le']*.30)[:,None]
va,_=luz(F['X'][:,0]+nf*np.minimum(el,.8),nf,eps=.16,nao=26,nl=8);vb,_=luz(pt+nf*.25,nf,eps=.1,nao=4,nl=8)
print('luz fios',f'{time.time()-t0:.0f}s',flush=True)
# ordem: 4 levas aleatorias (pra baixar qualidade sem buraco), cada uma em ordem espacial pra comprimir
leva=rng.choice(4,n,p=[.30,.20,.25,.25]);esp=F['z']>=3;leva[esp]=0
q=((F['X'][:,0]-F['X'][:,0].min(0))/np.ptp(F['X'][:,0],axis=0)*1023).astype(np.int64)
def sp(x):
    x=x&1023;x=(x|(x<<16))&0x30000ff;x=(x|(x<<8))&0x300f00f;x=(x|(x<<4))&0x30c30c3;x=(x|(x<<2))&0x9249249;return x
mor=sp(q[:,0])|(sp(q[:,1])<<1)|(sp(q[:,2])<<2);o=np.lexsort((mor,leva));cont=[int((leva==i).sum()) for i in range(4)]
# ---------- grava cru
os.makedirs(OUT,exist_ok=True);meta={}
def u8(a): return np.clip(np.round(np.asarray(a)*255),0,255).astype(np.uint8)
def i8(a): return np.clip(np.round(np.asarray(a)*127),-127,127).astype(np.int8)
lo=Mv.min(0)-.5;hi=Mv.max(0)+.5;qp=np.zeros((len(Mv),4),np.uint16);qp[:,:3]=np.round((Mv-lo)/(hi-lo)*65535)
umin=Mu.min(0);uext=np.ptp(Mu,axis=0);qu=np.round((Mu-umin)/uext*65535).astype(np.uint16)
nl=np.zeros((len(Mv),4),np.int8);nl[:,:3]=i8(Mn);nl[:,3]=Ml
cm=np.zeros((len(Mv),4),np.uint8);cm[:,:3]=u8(np.sqrt(Mc));cm[:,3]=u8(np.where(Mm>0,.75+.25*Mm,mol*.5))   # >=.75 metal; senao molhado*.5
vs=u8(vis);bo=np.zeros((len(Mv),4),np.uint8);bo[:,:2]=Mo[:,:2];bo[:,2]=u8(Mo[:,2])
bnq=np.zeros((len(Mv),4),np.int8);bnq[:,:3]=i8(bn)
S={'pos':qp,'nor':nl,'uv':qu,'cor':cm,'vis':vs,'osso':bo,'dob':bnq}
for k,a in S.items(): a.tofile(OUT+f's_{k}.bin')
Mf.astype(np.uint32).tofile(OUT+'s_idx.bin')
meta['solido']=dict(v=len(Mv),i=int(Mf.size),min=lo.tolist(),max=hi.tolist(),umin=umin.tolist(),uext=uext.tolist(),fluxos={k:dict(n=a.shape[1],t=a.dtype.name) for k,a in S.items()})
X=F['X'][o];flo=X[:,0].min(0)-.2;fhi=X[:,0].max(0)+.2;r=np.zeros((n,4),np.uint16);r[:,:3]=np.round((X[:,0]-flo)/(fhi-flo)*65535);r0=flo+r[:,:3]/65535*(fhi-flo)
dmax=np.abs(np.diff(X,axis=1)).max();es=dmax/127*1.001;dl=np.zeros((n,16),np.int8);cur=r0.copy()
for i in range(5):
    d=np.clip(np.round((X[:,i+1]-cur)/es),-127,127).astype(np.int8);dl[:,i*3:i*3+3]=d;cur=cur+d*es
dl[:,15]=F['z'][o]
c=np.zeros((n,8),np.uint8);c[:,:3]=u8(np.sqrt(np.clip(F['cb'][o],0,1)));c[:,3]=u8(np.clip(F['k'][o],0,1));c[:,4:7]=u8(np.sqrt(np.clip(F['ct'][o],0,1)));c[:,7]=np.clip(np.round(F['larg'][o]/.15*255),1,255)
nn=np.zeros((n,4),np.int8);nn[:,:3]=i8(nrm(F['N'][o]));nn[:,3]=i8(np.clip(F['le'][o]/8,0,1))
b=np.zeros((n,4),np.uint8);b[:,:2]=F['oss'][o,:2];b[:,2]=u8(F['oss'][o,2])
w=np.concatenate([u8(va[o]),u8(vb[o])],1)
S={'raiz':r,'passo':dl,'cor':c,'nor':nn,'osso':b,'vis':w}
for k,a in S.items(): a.tofile(OUT+f'f_{k}.bin')
meta['fios']=dict(n=n,levas=cont,min=flo.tolist(),max=fhi.tolist(),passo=float(es),larg=.15,comp=8.0,fluxos={k:dict(n=a.shape[1],t=a.dtype.name) for k,a in S.items()})
_os=lambda PIV: [dict(nome=a,piv=[round(float(x),4) for x in p],eixo=[round(float(x),4) for x in e]) for a,p,e in zip(OS,PIV,EIX)]
_B=_R('y',math.degrees(L.EYAW))@_R('x',math.degrees(L.EPIT))@_R('z',math.degrees(L.EROLL));BS=[PO[3][:3,:3]@np.diag([q,1,1])@_B for q in (1,-1)]
meta['olho']=dict(raio=L.ER*sc,pos=[p.tolist() for p in OP],base=[b.T.ravel().tolist() for b in BS])
PIV=[(PO[PAI] @np.r_[p,1.])[:3].tolist() for p,PAI in zip(PIV,[0,0,0,2,3,3]+[0]*10)]
meta['luz']={k:dict(pos=a[0].tolist()) for k,a in LUZ.items()}
meta['ossos']=_os(PIV);json.dump(meta,open(OUT+'lobo.json','w'))
print('levas',cont,'pronto',f'{time.time()-t0:.0f}s')
