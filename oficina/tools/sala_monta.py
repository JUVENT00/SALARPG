import sys,warnings; warnings.filterwarnings("ignore"); from caminhos import MESA,REPO
from sala import *
import sala as S
import time;t0=time.time()
LUZ=dict(fogo=dict(c=[0.,.52,-3.86],s=[.27,.30,.13]),janela=dict(c=[-2.97,1.80,.85],s=[.03,.52,.55]),velas=[])
# ============ mesa
TP=Image.open(MESA+'/tex/rock_wall_10/Displacement.jpg').convert('L').resize((1024,1024));DISP=np.asarray(TP,float)/255;DISP=gaussian_filter(DISP,1.2,mode='wrap');DISP=(DISP-DISP.mean())/DISP.std()
def disp(u,v): return map_coordinates(DISP,[((1-v)%1)*1023,(u%1)*1023],order=1,mode='wrap')
nb=5;larg=2*MX/nb;topoP=[]
for k in range(nb):
    x0=-MX+k*larg;gap=.0022;w=larg-gap*2;h=.072;nz=64;zz=np.linspace(-MZ,MZ,nz)
    fim=.006*math.sin(k*2.3);z_=np.linspace(-MZ+.012*abs(math.sin(k*3.1)),MZ-.012*abs(math.cos(k*2.2)),nz)
    r=.0075;pf=[]
    ex=.018 if k in(0,nb-1) else .006      # borda de fora bem gasta
    re=ex if k==0 else .0022;rd=ex if k==nb-1 else .0022
    for a in np.linspace(180,90,5): pf.append((re+re*math.cos(math.radians(a)),h-re+re*math.sin(math.radians(a))))
    for a in np.linspace(90,0,5): pf.append((w-rd+rd*math.cos(math.radians(a)),h-rd+rd*math.sin(math.radians(a))))
    topo0,topo1=4,5
    pf+= [(w,h*.5),(w,0.004),(w*.5,0),(0,.004),(0,h*.5),(0,h-re)];pf=np.array(pf);m=len(pf)
    V=np.zeros((nz,m,3));V[...,0]=x0+gap+pf[None,:,0];V[...,1]=MY-.072+pf[None,:,1];V[...,2]=z_[:,None]
    # irregular: dentes na borda de fora
    if k in(0,nb-1):
        sg=-1 if k==0 else 1;Q=np.stack([z_*3.1,np.full(nz,k*5.),np.zeros(nz)],1);den=.0055*fb(Q,70)+.006*np.clip(fb(Q*3.,71)-.25,0,1);ins=(pf[:,0]<re*1.05) if k==0 else (pf[:,0]>w-rd*1.05);V[:,ins,0]-=sg*np.abs(den)[:,None]
    V=V.reshape(-1,3);F=grade(m,nz);N=normais(V,F);cen=np.repeat(np.stack([np.full(nz,x0+larg/2),np.full(nz,MY-.036),z_],1),m,0);F=orienta(V,F,nrm(V-cen));N=normais(V,F);N=N.reshape(nz,m,3);N[:,0]=N[:,-1]=nrm(N[:,0]+N[:,-1]);N=N.reshape(-1,3)
    fj=F.min(1)%m;isT=np.array([(set(t%m)<= {topo0,topo1}) for t in F]);per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pf,axis=0),axis=1))]
    U=np.stack([V[:,2]/2.,np.tile(per,nz)/2.+k*.2],1);f2=F[~isT];us=np.unique(f2);mp=-np.ones(len(V),int);mp[us]=np.arange(len(us));
    # a fresta entre as tábuas é funda e escura, senão parece um cabo de vassoura largado na mesa
    fu=np.clip(1-(h-pf[:,1])/.0022*.90,.05,1)**1.3;fu[np.where(pf[:,0]<w/2)[0]]=1 if k==0 else fu[pf[:,0]<w/2];fu[np.where(pf[:,0]>=w/2)[0]]=1 if k==nb-1 else fu[pf[:,0]>=w/2]
    add(V[us],N[us],U[us],mp[f2],CARV,np.array([.40,.245,.115])*np.tile(fu,nz)[us][:,None],grupo='mesa')
    topoP.append((x0+gap+re,x0+gap+w-rd))
# tampo: um plano por tabua, com textura unica
for k,(a,b) in enumerate(topoP): PLANO.append(dict(nome='tampo',o=[a,MY,-MZ],u=[0,0,2*MZ],v=[b-a,0,0],n=[0,1,0],uv0=[0,(a+MX)/(2*MX)],uv1=[1,(b+MX)/(2*MX)],cam=-1))
# saia, travessas e pes
for s in (1,-1): viga([s*.50,MY-.135,-MZ+.16],[s*.50,MY-.135,MZ-.16],.035,.115,CARV,(.30,.18,.085),2.,seed=3+s,tosco=.003,grupo='mesa')
for z in (-MZ+.18,MZ-.18): viga([-.50,MY-.135,z],[.50,MY-.135,z],.035,.115,CARV,(.30,.18,.085),2.,seed=z,tosco=.003,grupo='mesa')
@njit(parallel=True,cache=True)
def pe(P):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x=abs(P[i,0]);y=P[i,1];z=P[i,2];n=1.6*vnoise(P[i,0]*.09,y*.06,z*.09,81)+.6*vnoise(P[i,0]*.3,y*.1,z*.3,82)
        d=cap(x,y,z,0,16,0,0,46,0,9.5,7.0);d=smin(d,cap(x,y,z,0,44,0,34,65,0,6.0,4.2),5.);d=smin(d,cap(x,y,z,0,14,0,36,3.5,0,7.0,5.0),6.);d=smin(d,cap(x,y,z,0,12,0,9,3.,17,5.5,3.6),5.);d=smin(d,cap(x,y,z,0,12,0,9,3.,-17,5.5,3.6),5.);o[i]=(d+n)*.85
    return o
pv,pf_=polygonize(pe,(-46,-4,-26),(46,71,26),1.2);pv,pf_=simp(pv,pf_,2600)
for z in (-1.55,0.,1.55):
    a,b,U,F=caixa_uv(pv*.01,pf_,normais(pv,pf_),.95);add(a+[0,0,z],b,U[:,::-1]+z*.2,F,CARV,(.17,.095,.048),grupo='pe')
# ============ cadeiras
K=np.load(MESA+'/build/cadeiras.npz');LUG=[]
def cadeira(v,f,alvo,pos,ry,esp,seed,cor):
    hn=normais(v,f);a,b=simp(v,f,alvo);from scipy.spatial import cKDTree;_,ix=cKDTree(v).query(a,k=3);n=nrm(hn[ix].sum(1))
    if esp: a=a*[-1,1,1];n=n*[-1,1,1];b=b[:,::-1]
    P,N,U,F=caixa_uv(a,b,n,85.);U=U[:,::-1];c,k=math.cos(ry),math.sin(ry);R=np.array([[c,0,k],[0,1,0],[-k,0,c]]);co=np.array(cor)*(1+.55*fb(P*.05+seed,44)+.35*fb(P*.3+seed,45))[:,None]
    # gasto: quinas claras, fundo do entalhe escuro
    cur=np.zeros(len(a));e=np.concatenate([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);dd=((a[e[:,1]]-a[e[:,0]])*n[e[:,0]]).sum(1);cn=np.zeros(len(a));np.add.at(cur,e[:,0],dd);np.add.at(cn,e[:,0],1);cur=cur/np.maximum(cn,1);_,jx=cKDTree(a).query(P);cu=np.clip(-cur[jx]*4.5,-1,1)
    co=co*(1+1.25*np.clip(cu,0,1)-.72*np.clip(-cu,0,1))[:,None]
    add(P@R.T*.01+pos,N@R.T,U+seed*.21,F,CARV,np.clip(co,0,1),grupo='cadeira' if seed!=99 else 'trono')
    # mudinha: brota no alto de uma coluna e na travessa
    r=np.random.default_rng(seed+900);alt=v[:,1].max()
    for q in range(2 if seed!=99 else 4):
        cand=np.where((a[:,1]>alt-22)&(n[:,1]>.55))[0];i=cand[r.integers(len(cand))];p=a[i]@R.T*.01+pos;d=(n[i]*.6+np.array([0,.9,.15]))@R.T;broto(p-nrm(d)*.004,d,r.uniform(.9,1.45),r.integers(5,9),seed*7+q)
    i=np.where((a[:,1]>70)&(a[:,1]<96)&(np.abs(a[:,0])>20)&(n[:,2]>.2))[0]
    if len(i): i=i[r.integers(len(i))];p=a[i]@R.T*.01+pos;d=(n[i]+np.array([0,.6,0]))@R.T;broto(p-nrm(d)*.003,d,r.uniform(.6,.9),4,seed*7+5)
i=0
for s in (-1,1):
    for z in ZC:
        j=(i*3+ (1 if s>0 else 0))%4;perto=(s<0);puxa=.0 if (s<0 and z==-.76) else rng.uniform(-.02,.05);ry=(math.pi/2 if s<0 else -math.pi/2)+(0 if (s<0 and z==-.76) else rng.uniform(-.07,.07))
        cadeira(K[f'v{j}'],K[f'f{j}'],9000 if perto else 5200,np.array([s*(XC+puxa),0,z]),ry,bool(i%2),i,(.205,.108,.052));LUG.append(dict(lado=s,z=z));i+=1
cadeira(K['vm'],K['fm'],9000,np.array([0,0,-MZ-.30]),0.,False,99,(.155,.082,.040))
print('cadeiras',f'{time.time()-t0:.0f}s',flush=True)
# ============ velas: castical torneado + vela derretida
@njit(parallel=True,cache=True)
def cera(P,h,sem):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x=P[i,0];y=P[i,1];z=P[i,2];a=math.atan2(z,x);r=math.sqrt(x*x+z*z)
        bd=h+.35*vnoise(math.cos(a)*1.3,math.sin(a)*1.3,1.,sem)          # borda torta
        d=max(r-1.22-.05*vnoise(x,y*.4,z,sem+1),y-bd);d=max(d,-y);d=smax(d,-(L3(x,(y-h-.15)*1.3,z)-.95),.22)
        for k in range(8):
            ak=k*.785+1.1*_h(k,sem);ln=(.25+.75*_h(k+20,sem))*h*.9;cx=math.cos(ak)*1.24;cz=math.sin(ak)*1.24;rr=.17+.13*_h(k+40,sem)
            d=smin(d,cap(x,y,z,cx,h-.1,cz,cx*1.03,h-ln,cz*1.03,rr*.8,rr),.16);d=smin(d,L3(x-cx*1.05,(y-h+ln)*.8,z-cz*1.05)-rr*1.28,.14)
        d=smin(d,max(r-1.75-.35*vnoise(math.cos(a)*2,math.sin(a)*2,3.,sem+3),abs(y-.14)-.12),.35)
        o[i]=d*.85
    return o
@njit(inline='always')
def _h(k,s): return (math.sin(k*12.9898+s*78.233)*43758.5453)%1.0
CAS_=gltf('brass_candleholders',['Vert.005'])['Vert.005']
hold=np.asarray(CAS_.vertices);hh=hold[:,1].max()
def castical(x,z,i,acesa):
    alt=[.172,.150,.190,.160][i%4];hv=[8.4,5.6,7.0,9.4][(i*3+1)%4] if not acesa else 9.6
    perf=[(.052,0),(.054,.004),(.050,.009),(.036,.013),(.018,.020),(.0125,.032),(.0165,.040),(.0165,.046),(.011,.056),(.0105,alt-.040),(.015,alt-.030),(.0175,alt-.024),(.012,alt-.017),(.020,alt-.009),(.030,alt-.004),(.033,alt),(.031,alt+.003),(.020,alt+.001),(0.001,alt)]
    giro(perf,(x,MY,z),MET,(.40,.235,.090) if i%2 else (.34,.19,.072),26,.14,g='castical')
    v,f=polygonize(lambda P: cera(P,hv,i*5),(-2.6,-.3,-2.6),(2.6,hv+1.0,2.6),.10 if acesa else .16,verbose=False);v,f=simp(v,f,4200 if acesa else 1000);N=normais(v,f);P=v*.01+[x,MY+alt,z];t=np.clip(v[:,1]/hv,0,1)
    add(P,N,np.stack([np.arctan2(v[:,2],v[:,0])*.3,v[:,1]*.08],1),f,CER,np.array([.62,.50,.32])*(.72+.35*t)[:,None],grupo='vela',brasa=(.0 if not acesa else .0))
    y=MY+alt+hv*.01;pv=[(x,y-.006,z),(x+.0006,y+.001,z),(x+.0018,y+.007,z+.0008),(x+.0036,y+.0105,z+.0015)];tubo(np.array(pv),[.0011,.0010,.0009,.0007],5,CAS,(.012,.010,.009),esc=.1,g='vela')
    return [x+.003,y+.026,z+.001]
i=0
for s in (-1,1):
    for z in ZC: LUZ['velas'].append(castical(s*.245,z+(.43 if s<0 else .20),i,(s<0 and z==-.76) or (s>0 and z==0.)));i+=1
LUZ['velas'].append(castical(.24,-MZ+.30,10,False))
# ============ lareira
ZF=-3.64;FW=1.16;OX=.60;YM=1.42
arco=lambda x: .96-.17*np.clip(np.abs(x)/OX,0,1)**2.2
def painel(P0,U0,V0,nu,nv,prof,cor,fura=None,g='lareira',esc=1.8,off=(0,0),forca=.032):
    """painel de pedra com relevo de verdade"""
    a=np.linspace(0,1,nu);b=np.linspace(0,1,nv);A,B=np.meshgrid(a,b);P0,U0,V0=[np.array(q,float) for q in (P0,U0,V0)];n=nrm(np.cross(U0,V0));u=A.ravel();v=B.ravel();P=P0+U0*u[:,None]+V0*v[:,None];lu=np.linalg.norm(U0);lv=np.linalg.norm(V0);uv=np.stack([u*lu/esc+off[0],v*lv/esc+off[1]],1)
    d=disp(uv[:,0],uv[:,1])*forca+.02*fb(P*1.1,53);P=P+n*d[:,None];F=grade(nu,nv)
    if fura is not None: F=F[~fura(P[F].mean(1))]
    F=orienta(P,F,np.tile(n,(len(P),1)));N=normais(P,F);us=np.unique(F);mp=-np.ones(len(P),int);mp[us]=np.arange(len(us));P,N,uv=P[us],N[us],uv[us];F=mp[F];c=np.array(cor)*(1+.35*fb(P*1.7,54))[:,None];c=c*(1-.62*np.exp(-np.clip(P[:,1]-.78,0,9)/.34)*np.exp(-(P[:,0]/.55)**2)*(P[:,2]>-3.95))[:,None];add(P,N,uv,F,PED,np.clip(c,0,1),grupo=g)
cp=(.215,.185,.155)
painel([-FW,0,ZF],[2*FW,0,0],[0,YM,0],84,50,0,cp,lambda c: (np.abs(c[:,0])<OX+.05)&(c[:,1]<arco(c[:,0])+.05))
painel([-FW,0,SZ0],[0,0,ZF-SZ0],[0,YM,0],28,58,0,cp,off=(.3,0));painel([FW,0,ZF],[0,0,SZ0-ZF],[0,YM,0],28,58,0,cp,off=(.6,0))
T=.84;ZT_=-3.90
painel([-FW*.97,YM+.17,ZF-.05],[2*FW*.97,0,0],[0,SY-YM-.17,0],58,38,0,cp,off=(.15,.55))
for q in PART[-1:]:
    t=np.clip((q['P'][:,1]-YM-.17)/(SY-YM-.17),0,1);q['P'][:,0]*=1-(1-T/FW)*t**.8;q['P'][:,2]+=(ZT_-ZF)*t**.8;q['N']=normais(q['P'],q['F'])
for s in (1,-1):
    p0=[s*FW*.97,YM+.17,SZ0 if s<0 else ZF-.05];painel(p0,[0,0,(ZF-.05-SZ0)*(1 if s<0 else -1)],[0,SY-YM-.17,0],22,48,0,cp,off=(.4,.2));q=PART[-1];t=np.clip((q['P'][:,1]-YM-.17)/(SY-YM-.17),0,1);f_=(q['P'][:,2]-SZ0)/(ZF-.05-SZ0);q['P'][:,0]*=1-(1-T/FW)*t**.8;q['P'][:,2]+=f_*(ZT_-ZF)*t**.8;q['N']=normais(q['P'],q['F'])
# boca: lados, teto em arco e fundo, com fuligem
c=[(-OX,.10)]+[(-OX,y) for y in np.linspace(.18,float(arco(OX)),8)]+[(x,float(arco(x))) for x in np.linspace(-OX,OX,19)[1:-1]]+[(OX,y) for y in np.linspace(float(arco(OX)),.10,9)];c=np.array(c);nz=12;zz=np.linspace(ZF+.02,-4.22,nz);fl=np.linspace(1.,.86,nz)
V=np.stack([np.stack([c[:,0]*fl[k],.10+(c[:,1]-.10)*(1+.10*(1-fl[k])*3),np.full(len(c),zz[k])],1) for k in range(nz)]).reshape(-1,3);F=grade(len(c),nz);cen=np.array([0,.45,-3.95]);N=nrm((cen-V)*[1,1,0]);F=orienta(V,F,N);per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];U=np.stack([np.tile(per,nz)/1.4,np.repeat(zz,len(c))/1.4],1);V=V+N*(disp(U[:,0],U[:,1])*.022)[:,None];N2=normais(V,F);fz=np.clip((V[:,2]-ZF)/(-4.22-ZF),0,1);add(V,N2,U,F,PED,np.array([.085,.066,.052])*(1-.55*fz)[:,None],grupo='lareira')
painel([-OX*1.0,.10,-4.20],[2*OX,0,0],[0,1.0,0],40,32,0,(.030,.024,.020),esc=1.4,forca=.022)
# pedras do arco e das ombreiras
for k in range(11):
    x=(k-5)*.122;y=float(arco(min(abs(x),OX)))+.085;a=-x*.62;pedra([x*1.02,y,ZF+.035],[.064,.098,.075],[[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]],seed=k)
for s in (1,-1):
    for k in range(5): pedra([s*(OX+.078+.016*(k%2)),.185+k*.150,ZF+.03],[.088+.018*(k%2),.078,.082],seed=20+k+s*9)
# soleira
pedra([0,.045,-3.42],[1.34,.058,.36],seed=61,cor=(.17,.145,.12),n=20,esc=1.6)
pedra([0,.03,-3.92],[.60,.075,.34],seed=62,cor=(.045,.036,.030),n=16,esc=1.4)
# manta de madeira bruta
viga([-1.38,YM+.085,ZF+.075],[1.38,YM+.085,ZF+.075],.36,.18,VIG,(.20,.145,.095),2.,seed=9,tosco=.022)
for s in (1,-1): viga([s*.98,YM-.24,ZF+.02],[s*.98,YM+.02,ZF+.16],.12,.13,VIG,(.17,.12,.08),2.,seed=12+s,tosco=.012,up=(0,0,1))
# lenha em brasa
def tora(p0,p1,r,seed,br=1.):
    p0,p1=np.array(p0),np.array(p1);L=np.linalg.norm(p1-p0);n=22;s=np.linspace(0,1,n);e=nrm(np.cross(p1-p0,[0,1,0.]));P=p0+(p1-p0)*s[:,None]+np.array([0,1,0])*(.012*np.sin(s*5+seed))[:,None]+e*(.010*np.sin(s*7+seed*2))[:,None];nu=19;k0=len(PART);tubo(P,np.r_[r*.82,np.full(n-2,r),r*.80],nu-1,CAS,(.040,.030,.025),esc=.45,g='lenha');q=PART[k0];V=q['P'];N=q['N'];d=.20*r*fb(V*26+seed,55)+.16*r*np.abs(fb(V*60+seed,56));q['P']=V-N*d[:,None];q['N']=normais(q['P'],q['F']);ra=fb(V*17+seed*2,57);b=np.clip((ra-.10)*2.4,0,1)*br*np.clip(1.25-np.abs(s.repeat(nu)-.5)*1.1,0,1);b=np.maximum(b,np.clip(-N[:,1]*.9,0,1)*br*.75*np.clip(ra+.55,0,1));q['B']=np.clip(b,0,1);q['C']=np.clip(np.array([.040,.030,.025])*(1+ra)[:,None]+np.array([.10,.095,.09])*np.clip(fb(V*9+seed,58)-.22,0,1)[:,None]*1.2,0,1)
    for z_,sg in ((0,-1),(n-1,1)):
        ring=q['P'][z_*nu:(z_+1)*nu-1];c_=ring.mean(0);VV=np.concatenate([[c_],ring]);t=nrm(p1-p0)*sg;m=len(ring);Ft=np.array([(0,1+i,1+(i+1)%m) for i in range(m)]);NN=np.tile(t,(m+1,1));add(VV,NN,(VV-c_)[:,[1,2]]*6+.5,orienta(VV,Ft,NN),CAS,(.055,.035,.022),brasa=np.r_[.55,np.full(m,.15)]*br,grupo='lenha')
tora([-.36,.155,-3.86],[.30,.165,-3.98],.060,1);tora([-.28,.160,-4.02],[.38,.150,-3.84],.055,2);tora([-.20,.255,-3.90],[.24,.265,-3.98],.050,3,1.2);tora([-.06,.330,-4.00],[.13,.200,-3.76],.038,4,.9);tora([-.48,.13,-3.78],[-.30,.14,-4.05],.035,5,.3)
for k in range(64):
    p=[np.clip(rng.normal(0,.17),-.33,.33),.112+abs(rng.normal(0,.016)),-3.93+rng.normal(0,.065)];k0=len(PART);e_=np.array([.019,.013,.016])*rng.uniform(.55,1.5)
    pedra(p,e_,seed=100+k,cor=(.022,.018,.016),n=7,g='lenha');q=PART[k0];V=q['P'];c_=np.array(p);r_=V-c_;u_=nrm(r_/e_);qb=np.abs(fb(V*62+k*3.7,61))*.85+np.abs(fb(V*150+k,62))*.45
    q['P']=c_+r_*(1.12-qb)[:,None];q['N']=normais(q['P'],q['F']);q['C']=np.clip(np.array([.022,.018,.016])*(1+1.2*fb(V*80+k,63))[:,None],.004,1);q['B'][:]=np.clip(rng.uniform(-.25,1.1)+.9*qb-.15,0,1)*math.exp(-(p[0]/.24)**2)
# grade de ferro na frente (cachorros)
for s in (1,-1): tubo([[s*.34,.11,-3.70],[s*.34,.30,-3.69],[s*.345,.37,-3.685],[s*.34,.40,-3.68]],[.012,.011,.016,.010],8,MET,(.075,.070,.066),esc=.2,g='lareira');tubo([[s*.34,.145,-3.70],[s*.335,.14,-3.85],[s*.33,.135,-4.05]],[.011,.011,.011],6,MET,(.06,.055,.05),esc=.2,g='lareira')
print('lareira',f'{time.time()-t0:.0f}s',flush=True)
# ============ paredes, piso e teto (planos)
W0,W1,H0,H1=.25,1.45,1.22,2.36    # janela em z e y
def plano(nome,o,u,v,n,esc,cam,cor,rug=1.): PLANO.append(dict(nome=nome,o=o,u=u,v=v,n=n,esc=esc,cam=cam,cor=cor))
plano('piso',[-SX,0,SZ0],[2*SX,0,0],[0,0,SZ1-SZ0],[0,1,0],2.4,PIS,(.120,.085,.060))
plano('teto',[-SX,SY,SZ0],[2*SX,0,0],[0,0,SZ1-SZ0],[0,-1,0],2.4,PIS,(.075,.052,.036))
plano('fundo',[-SX,0,SZ0],[2*SX,0,0],[0,SY,0],[0,0,1],2.3,REB,(.235,.178,.122));plano('porta',[-SX,0,SZ1],[2*SX,0,0],[0,SY,0],[0,0,-1],2.3,REB,(.235,.178,.122))
plano('dir',[SX,0,SZ0],[0,0,SZ1-SZ0],[0,SY,0],[-1,0,0],2.3,REB,(.235,.178,.122))
for (a,b,c,d) in ((SZ0,W0,0,SY),(W1,SZ1,0,SY),(W0,W1,0,H0),(W0,W1,H1,SY)): plano('esq',[-SX,c,a],[0,0,b-a],[0,d-c,0],[1,0,0],2.3,REB,(.235,.178,.122))
vg=(.165,.118,.080)
for z in (SZ0+.09,-2.35,W0-.09,W1+.09,SZ1-.09): viga([-SX+.03,0,z],[-SX+.03,SY,z],.17,.13,VIG,vg,2.,seed=z*3,up=(1,0,0))
for z in (SZ0+.09,-2.2,-.3,1.7,SZ1-.09): viga([SX-.03,0,z],[SX-.03,SY,z],.17,.13,VIG,vg,2.,seed=z*3+1,up=(1,0,0))
for x in (-SX+.09,-1.62,1.62,SX-.09): viga([x,0,SZ0+.03],[x,SY,SZ0+.03],.17,.13,VIG,vg,2.,seed=x*3+5,up=(0,0,1));viga([x,0,SZ1-.03],[x,SY,SZ1-.03],.17,.13,VIG,vg,2.,seed=x*3+6,up=(0,0,1))
for y in (.98,SY-.10):
    viga([-SX+.03,y,SZ0],[-SX+.03,y,W0-.05 if 1.1<y<2.4 else SZ1],.12,.15,VIG,vg,2.,seed=y*7);viga([SX-.03,y,SZ0],[SX-.03,y,SZ1],.12,.15,VIG,vg,2.,seed=y*7+1);viga([-SX,y,SZ1-.03],[SX,y,SZ1-.03],.12,.15,VIG,vg,2.,seed=y*7+3)
    for s in (1,-1): viga([s*SX,y,SZ0+.03],[s*(FW+.02),y,SZ0+.03],.12,.15,VIG,vg,2.,seed=y*7+2+s)
# lambri escuro embaixo na parede do lobo
for k in range(41):
    z=SZ0+.18+k*.19
    if z<SZ1-.2: viga([-SX+.015,.02,z],[-SX+.015,.93,z],.176,.022,VIG,np.array((.115,.080,.055))*rng.uniform(.8,1.2),2.,seed=k*1.7,up=(1,0,0),tosco=.003,nv=5,grupo='lambri')
# escoras em diagonal
for (a,b,sd) in (((-SX+.03,1.05,-2.35),(-SX+.03,SY-.1,-3.55),1),((-SX+.03,1.05,W1+.2),(-SX+.03,SY-.1,2.75),2)): viga(a,b,.11,.12,VIG,vg,2.,seed=sd*5+2,up=(1,0,0))
for z in (-3.15,-1.55,.05,1.65,3.1): viga([-SX,SY-.11,z],[SX,SY-.11,z],.22,.20,VIG,(.150,.105,.070),2.,seed=z*2+1,tosco=.022)
# ============ janela
for (a,b,w,h) in (([-SX+.02,H0-.03,W0-.06],[-SX+.02,H0-.03,W1+.06],.20,.07),([-SX-.02,H1+.02,W0-.06],[-SX-.02,H1+.02,W1+.06],.13,.08),([-SX-.02,H0,W0+.015],[-SX-.02,H1,W0+.015],.13,.06),([-SX-.02,H0,W1-.015],[-SX-.02,H1,W1-.015],.13,.06)): viga(a,b,w,h,VIG,(.20,.14,.09),1.6,seed=a[1]*9+a[2],up=(0,1,0) if a[2]!=b[2] else (0,0,1),tosco=.006,grupo='janela')
for z in (W0+(W1-W0)*.5,): viga([-SX-.05,H0,z],[-SX-.05,H1,z],.045,.045,VIG,(.18,.125,.08),1.6,seed=4,up=(1,0,0),tosco=.003,grupo='janela')
for y in (H0+(H1-H0)*.36,H0+(H1-H0)*.70): viga([-SX-.05,y,W0],[-SX-.05,y,W1],.040,.040,VIG,(.18,.125,.08),1.6,seed=y,tosco=.003,grupo='janela')
# ============ prateleiras e tralha
def prat(y,z0,z1,d=.23):
    viga([-SX+.03+d/2+.02,y,z0],[-SX+.03+d/2+.02,y,z1],d,.034,VIG,(.185,.125,.080),2.,seed=y*11,tosco=.004,grupo='prat')
    for z in np.linspace(z0+.14,z1-.14,3):
        P=np.array([[-SX+.08,y-.17,z],[-SX+.12,y-.10,z+.005],[-SX+.18,y-.045,z],[-SX+.24,y-.022,z]]);tubo(P,[.013,.012,.011,.009],7,CAS,(.10,.075,.055),g='prat')
prat(1.50,-2.24,.06);prat(1.99,-2.24,.06)
B=gltf('book_encyclopedia_set_01');capas=[k for k in B if not k.endswith('_1')]
def livros(z,y,n,x=-SX+.135,inc=True,sem=0):
    r=np.random.default_rng(sem)
    for k in range(n):
        a=capas[r.integers(len(capas))];m=B[a];p=B[a+'_1'];w=np.ptp(m.vertices[:,0]);s=r.uniform(.72,.98);lean=(r.uniform(.05,.16) if (inc and k==n-1) else r.uniform(-.015,.015));M=TRS([x,y,z+w*s*.5],math.pi/2,s,0,-lean);tn=np.array([(.125,.058,.028),(.040,.060,.036),(.170,.100,.036),(.032,.036,.062),(.120,.026,.022),(.085,.066,.046),(.060,.030,.020)][r.integers(7)])*r.uniform(.8,1.3)
        peca(m,M,LIV,150,tn,'livro',plano=12);peca(p,M,LIV,40,(.42,.34,.22),'livro',plano=20);z+=w*s+.0015+(0.022 if lean>.04 else 0)
    return z
z=livros(-2.16,1.517,9,sem=1);z=livros(-1.20,1.517,7,sem=2);livros(-2.02,2.007,6,sem=3);livros(-.62,2.007,8,sem=4)
# pilha deitada
for k in range(4): a=capas[(k*5)%len(capas)];m=B[a];w=np.ptp(m.vertices[:,0]);M=TRS([-SX+.155,1.517+.012+k*.027,-1.62+.01*k],.3*k+.2,.86,0,math.pi/2);M[1,3]=1.517+ .013+ k*.0265;peca(m,M,LIV,150,[(.11,.05,.025),(.035,.055,.035),(.13,.03,.025),(.15,.09,.035)][k],'livro',plano=12);peca(B[a+'_1'],M,LIV,40,(.42,.34,.22),'livro',plano=20)
# garrafas: perfil proprio, vidro escuro
def garrafa(x,y,z,h,r,cor,t=0):
    pf=[(0.001,0),(r*.96,0),(r,.006),(r,h*.55),(r*.97,h*.60),(r*.62,h*.70),(r*.36,h*.77),(r*.33,h*.92),(r*.40,h*.925),(r*.40,h*.955),(r*.34,h*.96),(r*.30,h*.97)];giro(pf,(x,y,z),MET,cor,20,.5,g='garrafa');giro([(0.0005,h*.955),(r*.27,h*.955),(r*.29,h*1.03),(r*.25,h*1.045),(0.0005,h*1.045)],(x,y,z),CER,(.26,.15,.075),12,.2,g='garrafa')
for (zz,h,r,c) in ((-.58,.27,.037,(.020,.045,.018)),(-.48,.22,.043,(.060,.030,.010)),(-.37,.30,.035,(.012,.030,.026)),(-.10,.19,.050,(.050,.022,.008))): garrafa(-SX+.15+rng.uniform(-.02,.02),1.517,zz,h,r,c)
for (zz,h,r,c) in ((-1.10,.16,.045,(.030,.020,.050)),(-1.00,.21,.032,(.055,.050,.012))): garrafa(-SX+.15,2.007,zz,h,r,c)
def jarro(c,e=1.,cor=(.20,.088,.045),ry=0.):
    pf=[(0.001,0),(.046,0),(.050,.006),(.066,.040),(.074,.080),(.070,.118),(.054,.150),(.040,.170),(.037,.186),(.043,.204),(.050,.214),(.047,.215),(.038,.200),(.033,.184),(0.001,.170)];pf=[(a*e,b*e) for a,b in pf];giro(pf,c,REB,cor,30,.45,g='jarro',ruido=.018)
    t=np.linspace(0,1,13);x=.046+.052*np.sin(np.pi*t)**.8;y=.198-.120*t;q=np.stack([x*e,y*e,0*t],1);k,h=math.cos(ry),math.sin(ry);q=q@np.array([[k,0,h],[0,1,0],[-h,0,k]]).T+np.array(c);tubo(q,np.full(13,.0078*e)*(1+.25*np.cos(t*6.28)),9,REB,np.array(cor)*.95,esc=.45,g='jarro')
jarro((-SX+.17,1.517,-.235),.95,ry=.9);jarro((-.95,YM+.178,ZF+.10),1.15,(.165,.082,.046),ry=2.6);jarro((-SX+.16,2.007,-.88),.62,(.12,.11,.10),ry=-.6)
G_=gltf('brass_goblets');peca(G_['brass_goblet_01'],TRS([-.335,MY,-1.075],.7,.62),LAT,1500,quad=(0,0));peca(G_['brass_goblet_03'],TRS([.35,MY,-.98],1.9,.62),LAT,1100,quad=(0,.5));peca(G_['brass_goblet_02'],TRS([.36,MY,.74],.2,.62),LAT,1100,quad=(.5,0));peca(G_['brass_goblet_02'],TRS([-.36,MY,.72],2.2,.62),LAT,1100,quad=(.5,0))
peca(G_['brass_goblet_03'],TRS([-SX+.16,2.007,-1.32],2.,.75),LAT,900,quad=(0,.5));peca(G_['brass_goblet_01'],TRS([-SX+.15,2.007,-1.45],1.,.75),LAT,900,quad=(0,0))
Tg=gltf('wooden_bowl_01');Tg=list(Tg.values())[0];peca(Tg,TRS([.03,MY+.001,.92],.4,.80),TIG,1700);peca(Tg,TRS([-SX+.17,2.007,-1.72],.4,.62),TIG,900)
# nozes na tigela
for k in range(12):
    a=k*2.4;rr=.016+.0185*math.sqrt(k);h_=rng.uniform(.9,1.15);pf=[(.0155*math.sin(t)*h_,.0155-.0165*math.cos(t)*(1+.10*(t>2.9))) for t in np.linspace(.02,3.12,11)];i0=len(PART);giro(pf,(0,0,0),CAS,(.235,.130,.058),14,.35,g='noz',ruido=.10);q_=PART[i0];A_=np.linalg.qr(rng.normal(size=(3,3)))[0];q_['P']=(q_['P']-[0,.0155,0])@A_.T;q_['N']=q_['N']@A_.T
    if np.linalg.det(A_)<0: q_['F']=q_['F'][:,::-1]
    q_['P']+=np.array([.03+math.cos(a)*rr,MY+.034+.019*(k>6)+.004*(k%3),.92+math.sin(a)*rr*.95])
# livros na mesa perto do mestre
for k,(a,ry,s) in enumerate(((3,.5,1.05),(7,.15,1.0))): m=B[capas[a]];M=TRS([.33,0,-1.30],ry,s,0,math.pi/2);M[1,3]=MY+.018+k*.034;peca(m,M,LIV,260,[(.115,.052,.026),(.036,.052,.038)][k],'livro',plano=10);peca(B[capas[a]+'_1'],M,LIV,50,(.42,.34,.22),'livro',plano=20)
# lampiao pendurado (apagado)
LN=gltf('wooden_lantern_01');peca(LN['Cube.001'],TRS([-SX+.30,1.72-.02,-2.62],.4,.95),CST,2200,(.25,.25,.25),'lamp')
tubo([[-SX+.05,2.22,-2.62],[-SX+.20,2.24,-2.62],[-SX+.30,2.215,-2.62],[-SX+.30,2.12,-2.62]],[.010,.009,.008,.006],7,MET,(.07,.065,.06),esc=.2,g='lamp')
# manta da lareira: velas apagadas, livros, galho seco
livros(0,0,0);r_=castical
for k,(x,h) in enumerate(((.42,0),(.58,1),(1.05,2))):
    alt=.05;v,f=polygonize(lambda P: cera(P,[9.,6.,7.5][k],70+k*3),(-2.8,-.3,-2.8),(2.8,11,2.8),.2,verbose=False);v,f=simp(v,f,700);add(v*.0125+[x,YM+.178,ZF+.10],normais(v,f),np.stack([np.arctan2(v[:,2],v[:,0])*.3,v[:,1]*.08],1),f,CER,np.array([.55,.44,.28])*(.7+.35*np.clip(v[:,1]/8,0,1))[:,None],grupo='vela')
# vaso com mudinha no peitoril
giro([(0.001,0),(.042,0),(.050,.012),(.058,.060),(.060,.085),(.066,.090),(.066,.100),(.057,.100),(.055,.088),(0.001,.084)],(-SX+.06,H0+.006,1.12),PED,(.27,.120,.062),22,.5,g='vaso',ruido=.02)
for k in range(5): a=k*1.256;broto([-SX+.06+math.cos(a)*.018,H0+.088,1.12+math.sin(a)*.018],[math.cos(a)*.45+.25,1,math.sin(a)*.45],rng.uniform(1.3,1.9),7,700+k)
# ramos vivos subindo pelas vigas
def trepa(pts,seed,dens=.045,raio=.011):
    from scipy.interpolate import CubicSpline
    r=np.random.default_rng(seed);p=np.array(pts,float);cs=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))],p);L=cs.x[-1];n=int(L/.03);s=np.linspace(0,L,n);P=cs(s);P=P+np.stack([fb(P*6+seed,61),fb(P*6+seed,62),fb(P*6+seed,63)],1)*.018;tubo(P,np.linspace(raio,raio*.3,n),7,CAS,(.10,.078,.052),esc=.5,g='ramo');x=.15
    while x<L:
        i=int(x/L*(n-1));d=nrm(r.normal(size=3)+np.array([.3 if pts[0][0]<0 else -.3,.15,0]));broto(P[i],d,r.uniform(.7,1.25),r.integers(3,7),seed*50+i,g='ramo');x+=dens*r.uniform(.6,2.2)*3
trepa([(-SX+.10,2.30,-2.44),(-SX+.13,2.62,-2.30),(-SX+.12,2.84,-1.85),(-SX+.14,2.90,-1.2),(-SX+.12,2.86,-.5),(-SX+.14,2.78,.1),(-SX+.12,2.55,.28)],5)
trepa([(-2.9,2.88,-1.52),(-2.3,2.78,-1.44),(-1.6,2.80,-1.46),(-.9,2.77,-1.45),(-.3,2.80,-1.46)],8);trepa([(-.9,1.62,-3.56),(-1.1,1.95,-3.60),(-1.02,2.35,-3.72),(-.90,2.7,-3.80)],9)
# ============ escudo do mestre
@njit(parallel=True,cache=True)
def esc(P,mot,sem):
    o=np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x=P[i,0];y=P[i,1];z=P[i,2];n=.35*vnoise(x*.12,y*.12,z*.1,sem)+.10*vnoise(x*1.2,y*.12,z,sem+1);tp=27.5+3.8*math.cos(x/17.*1.571)+.5*math.sin(x*.9)
        ext=max(max(y-tp,-y),abs(x)-16.8);b=math.exp(-((ext+1.3)/.55)**2)*.55+math.exp(-((ext+2.7)/.3)**2)*.22-.38*ss_(-2.9,-3.8,ext);mu=x/26.+.5;mv=(y-15.)/26.+.5;r=am_(mot,mu,mv) if (0<mu<1 and 0<mv<1) else 0.
        d=max(z-.75-b-r*.75-n*.35,-z-.85+n*.3);o[i]=smax(d,ext,.35)*.85
    return o
@njit(inline='always')
def ss_(a,b,x):
    t=clamp((x-a)/(b-a),0.,1.);return t*t*(3-2*t)
@njit(inline='always')
def am_(a,u,v):
    n=a.shape[0];x=clamp(u,0.,.9999)*(n-1);y=clamp(v,0.,.9999)*(n-1);i=int(x);j=int(y);fx=x-i;fy=y-j;return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
MO=np.load(MESA+'/build/motivos.npz');MO=[MO[k].astype(np.float64) for k in MO.files]
for k,(mot,px,pz,a) in enumerate(((1,-.315,-1.80,.50),(4,0,-1.715,0.),(2,.315,-1.80,-.50))):
    v,f=polygonize(lambda P: esc(P,MO[mot],90+k*7),(-18,-.8,-2.4),(18,33,3.2),.32,verbose=False);hn=normais(v,f);a_,b_=simp(v,f,4600);from scipy.spatial import cKDTree;_,ix=cKDTree(v).query(a_,k=3);n=nrm(hn[ix].sum(1));P,N,U,F=caixa_uv(a_,b_,n,70.);U=U[:,::-1];c_,s_=math.cos(a),math.sin(a);R=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);co=np.array([.170,.090,.043])*(1+.4*fb(P*.07+k,44)+1.15*np.clip((P[:,2]-1.0)*.75,-.62,1)*(N[:,2]>.15))[:,None];add(P@R.T*.01+[px,MY+.002,pz],N@R.T,U+k*.3,F,CARV,np.clip(co,0,1),grupo='escudo')
for s in (1,-1):
    for y in (.07,.21): giro([(.001,0),(.0085,0),(.0085,.035),(.001,.035)],(s*.157,MY+y,-1.706),MET,(.34,.20,.075),10,.1,g='escudo')
# ============ pergaminhos
def papel(c,w,h,ry,seed,lev=.02):
    nu,nv=22,18;a=np.linspace(-.5,.5,nu);b=np.linspace(-.5,.5,nv);A,B_=np.meshgrid(a,b);r=np.hypot(A*1.1,B_);y=lev*np.clip(np.abs(A)*2-.62,0,1)**2*4*(1+.5*np.sin(B_*5+seed))+lev*.35*np.clip(np.abs(B_)*2-.7,0,1)**2*4+.0014+.0012*np.sin(A*9+seed)*np.cos(B_*7);P=np.stack([A*w,y,B_*h],-1).reshape(-1,3);rg=.0025*fb(np.stack([A.ravel()*14,B_.ravel()*14,np.full(nu*nv,seed)],1),64);ed=np.clip(1-np.minimum(.5-np.abs(A.ravel()),.5-np.abs(B_.ravel()))/.05,0,1);P[:,0]+=rg*ed*3*np.sign(A.ravel());P[:,2]+=rg*ed*3*np.sign(B_.ravel());F=grade(nu,nv);N=normais(P,F);
    if N[:,1].mean()<0: F=F[:,::-1];N=-N
    k,s=math.cos(ry),math.sin(ry);R=np.array([[k,0,s],[0,1,0],[-s,0,k]]);U=np.stack([A.ravel()+.5,B_.ravel()+.5],1);P=P@R.T+np.array(c);N=N@R.T;add(P,N,U,F,PER,(.25,.25,.25),grupo='papel');add(P-N*.0006,-N,U,F[:,::-1],PER,(.2,.2,.2),grupo='papel')
papel([.02,MY,-.02],.44,.33,math.pi/2+.16,1,.016);papel([.16,MY+.0025,-.66],.21,.28,math.pi/2-.5,2,.012)
n=sum(len(p['F']) for p in PART);nv=sum(len(p['P']) for p in PART);print('sala',nv,'v',n,'t',f'{time.time()-t0:.0f}s')
from collections import Counter;c=Counter()
for p in PART: c[p['g']]+=len(p['F'])
print(dict(c));print(LUZ)
pickle.dump(dict(PART=PART,PLANO=PLANO,LUZ=LUZ,LUG=LUG,JAN=(W0,W1,H0,H1)),open(MESA+'/build/sala.pkl','wb'))
c=Counter()
for p in PART: c[p['g']]+=len(p['P'])
print('vertices',dict(c))
