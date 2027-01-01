# Passa a sala do RPG pra arquivo de jogo: malha, mapa de luz em 16 canais e o que cada cadeira enxerga
import sys; sys.path.insert(0,'/home/claude/mesa/tools')
import numpy as np, pickle, json, os
from PIL import Image
from scipy.ndimage import distance_transform_edt
B_='/home/claude/mesa/build/';D=pickle.load(open(B_+'mesa.pkl','rb'));PART,PLANO=D['PART'],D['PLANO'];L=np.load(B_+'luz_mesa.npz');J=json.load(open(B_+'luz_mesa.json'));OUT='/home/claude/mesa/out_mesa/'
rng=np.random.default_rng(0);nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9);u8=lambda a:np.clip(np.round(np.asarray(a)*255),0,255).astype(np.uint8)
P=np.concatenate([p['P'] for p in PART]);N=np.concatenate([p['N'] for p in PART]);C=np.concatenate([p['C'] for p in PART]);Br=np.concatenate([p['B'] for p in PART]);La=np.concatenate([p['L'] for p in PART]);gp=np.concatenate([np.full(len(p['P']),p['g'],dtype='<U12') for p in PART])
U=[];F=[];o=0
for p in PART: u=p['U'];U.append(u-np.floor(u.min(0)) if p['L'][0] not in(9,10,11,12,13,14,15,16) else u);F.append(p['F']+o);o+=len(p['P'])
U=np.concatenate(U);F=np.concatenate(F);Ev,Et,TX=L['Ev'].copy(),L['Et'],L['TX'];T=[c['t'] for c in J['can']]
esc=np.array([14. if t=='fogo' else 1.1 if t=='jan' else 45. for t in T]);cod=lambda E,d=True:np.clip(np.floor((np.clip(E/esc,0,1)**.25)*255+(rng.random(E.shape) if d else .5)),0,255).astype(np.uint8)
Ev[gp=='lenha',:2]*=.045;lam=gp=='lamp';Ev[lam]=np.minimum(Ev[lam],6.)
_d=np.linalg.norm((P-[0,.50,-3.98])*[.9,.8,1.3],axis=1);_t=np.clip((_d-.22)/.62,0,1);_t=_t*_t*(3-2*_t);_m=(gp=='lareira')&(P[:,2]<-3.62);C=C.copy();C[_m]*=(.16+.84*_t[_m])[:,None]
lz=cod(Ev,False);cen=P[F].mean(1);cel=(np.clip(((cen[:,0]+3)/6*3).astype(int),0,2))*4+np.clip(((cen[:,2]+4.3)/8*4).astype(int),0,3)
# miudeza longe ou escondida fica por ultimo em cada grupo, pra qualidade baixa nem desenhar
miu=np.isin(gp[F[:,0]],['broto','ramo','noz']).astype(int);o=np.lexsort((miu,cel));F=F[o];cel=cel[o];miu=miu[o];gr=[]
for c in np.unique(cel): i=np.where(cel==c)[0];q=P[F[i]].reshape(-1,3);gr.append(dict(i0=int(i[0]*3),n=int(len(i)*3),m=int((miu[i]==0).sum()*3),min=q.min(0).round(3).tolist(),max=q.max(0).round(3).tolist()))
lo=P.min(0)-.01;hi=P.max(0)+.01;qp=np.zeros((len(P),4),np.uint16);qp[:,:3]=np.round((P-lo)/(hi-lo)*65535);nl=np.zeros((len(P),4),np.int8);nl[:,:3]=np.round(nrm(N)*127);nl[:,3]=La
um=U.min(0);ue=np.ptp(U,axis=0);qu=np.round((U-um)/ue*65535).astype(np.uint16);print('uv alcance',ue)
MET,LAT,ARM=7,13,12;metal=((La==MET)&(gp!='garrafa'))|(La==LAT);tipo=Br*.5;tipo=np.where(metal,1.,tipo);tipo=np.where((La==MET)&(gp=='garrafa'),.75,tipo);cm=np.zeros((len(P),4),np.uint8);cm[:,:3]=u8(np.sqrt(np.clip(C,0,1)));cm[:,3]=u8(tipo)
S={'pos':qp,'nor':nl,'uv':qu,'cor':cm,'l0':lz[:,:4],'l1':lz[:,4:8],'l2':lz[:,8:12],'l3':lz[:,12:16]}
for k,a in S.items(): np.ascontiguousarray(a).tofile(OUT+f's_{k}.bin')
F.astype(np.uint32).tofile(OUT+'s_idx.bin')
AT=1024;H=848;M=np.zeros((H,AT,16),np.uint8);ok=TX[:,1]<H;M[TX[ok,1],TX[ok,0]]=cod(Et[ok]);full=np.zeros((H,AT),bool);full[TX[ok,1],TX[ok,0]]=1;_,ix=distance_transform_edt(~full,return_indices=True);M=M[ix[0],ix[1]]
Image.fromarray(np.concatenate([M[...,c] for c in range(16)],0),'L').save(OUT+'luz.webp',quality=80,method=6);print('luz.webp',os.path.getsize(OUT+'luz.webp')//1024,'KB')
pl=[]
for p,lm in zip(PLANO,J['lm']): q={k:p[k] for k in('nome','o','u','v','n','cam') if k in p};q['lm']=[lm[0],lm[1]*AT/H,lm[2],lm[3]*AT/H];q['cor']=p.get('cor',[1,1,1]);q['esc']=p.get('esc',1);q['uv']=[p.get('uv0',[0,0]),p.get('uv1',[1,1])];pl.append(q)
COR=dict(fogo=np.array([1.,.43,.145]),jan=np.array([.36,.52,1.]),vela=np.array([1.,.57,.225]),lamp=np.array([1.,.50,.17]));INT=dict(fogo=32.,jan=6.4,vela=1.45,lamp=2.0)
def harm(im):
    h,w=im.shape[:2];y,x=np.mgrid[0:h,0:w];th=(y+.5)/h*np.pi;ph=((x+.5)/w-.5)*2*np.pi;X,Y,Z=np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph);dw=np.sin(th)*(np.pi/h)*(2*np.pi/w)
    bas=[(.282095*np.ones_like(X),.282095*3.141593),(.488603*Y,.488603*2.094395),(.488603*Z,.488603*2.094395),(.488603*X,.488603*2.094395),(1.092548*X*Y,1.092548*.785398),(1.092548*Y*Z,1.092548*.785398),(.315392*(3*Z*Z-1),.315392*.785398),(1.092548*X*Z,1.092548*.785398),(.546274*(X*X-Y*Y),.546274*.785398)];return np.array([(im*(b*dw)[...,None]).sum((0,1))*k/np.pi for b,k in bas])
pr=np.load(B_+'prov.npy');SH=[]   # [lugar][canal][9][rgb], ja com a cor e a forca da luz
for p in range(len(pr)): SH.append([np.round(harm(pr[p][:,:,c]*COR[T[c]]*INT[T[c]]*(.5 if T[c]=='fogo' else 1.)),5).tolist() for c in range(16)])
pa=np.load(B_+'pano_mesa.npy');im=np.zeros(pa.shape[:2]+(3,))
for c in range(16): im+=pa[:,:,c]*COR[T[c]]*INT[T[c]]*(.5 if T[c]=='fogo' else .55 if T[c]=='vela' else 1.)
h,w=im.shape[:2];y,x=np.mgrid[0:h,0:w];th=(y+.5)/h*np.pi;ph=((x+.5)/w-.5)*2*np.pi;d=np.stack([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)],-1);X,Y,Z=d[...,0],d[...,1],d[...,2];ce=np.array([0,1.22,0.])
def brilha(p,rad,cor): v=np.array(p)-ce;r=np.linalg.norm(v);a=np.arccos(np.clip(d@(v/r),-1,1));im[:]+=np.exp(-(a/(rad/r))**2)[...,None]*np.array(cor)
brilha([0,.52,-3.86],.28,COR['fogo']*9)
for q in D['LUZ']['lampioes']: brilha(q,.07,COR['lamp']*14)
W0,W1,H0,H1=D['JAN'];t=(-3.05-ce[0])/np.where(np.abs(X)<1e-6,1e-6,X);yy=ce[1]+Y*t;zz=ce[2]+Z*t;j=(t>0)&(yy>H0+.03)&(yy<H1-.03)&(zz>W0+.03)&(zz<W1-.03);im[j]=np.array([.20,.30,.62])*1.5
mx=np.maximum(im.max(-1,keepdims=True),1e-6);e=np.ceil(np.log2(mx));rg=np.clip(im/2.**e*255,0,255);Image.fromarray(np.dstack([rg,np.clip(e+128,0,255)]).astype(np.uint8),'RGBA').save(OUT+'pano.png');print('pano',os.path.getsize(OUT+'pano.png')//1024,'KB')
cad=json.load(open(B_+'cadfit.json'));S={k:dict(n=a.shape[1],t=a.dtype.name) for k,a in S.items()}
json.dump(dict(solido=dict(v=len(P),i=int(F.size),min=lo.tolist(),max=hi.tolist(),umin=um.tolist(),uext=ue.tolist(),grupos=gr,fluxos=S),planos=pl,luz=dict(esc=esc.tolist(),can=J['can'],cor={k:v.tolist() for k,v in COR.items()},int=INT),prov=dict(p=json.load(open(B_+'prov.json')),sh=SH),velas=[[round(a,4) for a in v] for v in D['LUZ']['velas']],lampioes=D['LUZ']['lampioes'],cad=cad,jan=D['JAN']),open(OUT+'sala.json','w'));print(len(P),'v',len(F),'t',len(gr),'grupos',os.path.getsize(OUT+'sala.json')//1024,'KB json')
