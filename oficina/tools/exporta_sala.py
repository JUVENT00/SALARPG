import sys
from caminhos import MESA,REPO
import numpy as np, pickle, json, math, os
from PIL import Image
D=pickle.load(open(MESA+'/build/sala.pkl','rb'));PART,PLANO=D['PART'],D['PLANO'];L=np.load(MESA+'/build/luz.npz');J=json.load(open(MESA+'/build/luz.json'));OUT=MESA+'/out_sala/';os.makedirs(OUT,exist_ok=True);A=REPO+'/assets/'
rng=np.random.default_rng(0);nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
u8=lambda a: np.clip(np.round(np.asarray(a)*255),0,255).astype(np.uint8)
P=np.concatenate([p['P'] for p in PART]);N=np.concatenate([p['N'] for p in PART]);C=np.concatenate([p['C'] for p in PART]);B=np.concatenate([p['B'] for p in PART]);La=np.concatenate([p['L'] for p in PART])
U=[];F=[];o=0;G=[]
# uv: traz pra perto de zero por peca (repete igual) e guarda em 16 bits com passo fixo
for p in PART: u=p['U'];U.append(u-np.floor(u.min(0)) if p['L'][0] not in(9,10,11,12,13,14,15) else u);F.append(p['F']+o);G+= [p['g']]*len(p['F']);o+=len(p['P'])
U=np.concatenate(U);F=np.concatenate(F);G=np.array(G);Ev,Et,TX=L['Ev'],L['Et'],L['TX']
# escala por canal: guarda a raiz quarta
esc=[]
for c in range(16):
    t=J['can'][c]['t'];esc.append(14. if t=='fogo' else 1.1 if t=='jan' else 45.)
esc=np.array(esc);cod=lambda E,d=True: np.clip(np.floor((np.clip(E/esc,0,1)**.25)*255+(rng.random(E.shape) if d else .5)),0,255).astype(np.uint8)
gp=np.concatenate([np.full(len(p['P']),p['g'],dtype='<U12') for p in PART]);Ev=Ev.copy();Ev[gp=='lenha',:2]*=.045
# fuligem dentro da lareira
_d=np.linalg.norm((P-[0,.50,-3.98])*[.9,.8,1.3],axis=1);_t=np.clip((_d-.22)/.62,0,1);_t=_t*_t*(3-2*_t);_m=(gp=='lareira')&(P[:,2]<-3.62);C=C.copy();C[_m]*=(.16+.84*_t[_m])[:,None]
lz=cod(Ev,False)
# grupos no espaco pra nao desenhar o que ta fora da tela
cen=P[F].mean(1);cel=(np.clip(((cen[:,0]+3)/6*3).astype(int),0,2))*4+np.clip(((cen[:,2]+4.3)/8*4).astype(int),0,3);fol=(G=='x');o=np.argsort(cel,kind='stable');F=F[o];cel=cel[o];gr=[]
for c in np.unique(cel): i=np.where(cel==c)[0];q=P[F[i]].reshape(-1,3);gr.append(dict(i0=int(i[0]*3),n=int(len(i)*3),min=q.min(0).round(3).tolist(),max=q.max(0).round(3).tolist()))
lo=P.min(0)-.01;hi=P.max(0)+.01;qp=np.zeros((len(P),4),np.uint16);qp[:,:3]=np.round((P-lo)/(hi-lo)*65535);nl=np.zeros((len(P),4),np.int8);nl[:,:3]=np.round(nrm(N)*127);nl[:,3]=La
um=U.min(0);ue=np.ptp(U,axis=0);qu=np.round((U-um)/ue*65535).astype(np.uint16);print('uv alcance',ue)
# tipo: 255 metal, 191 vidro, senao brasa*.5
gp=np.concatenate([np.full(len(p['P']),p['g'],dtype='<U12') for p in PART]);tipo=B*.5;tipo=np.where((La==7)&(gp!='garrafa')|(La==13),1.,tipo);tipo=np.where((La==7)&(gp=='garrafa'),.75,tipo)
cm=np.zeros((len(P),4),np.uint8);cm[:,:3]=u8(np.sqrt(np.clip(C,0,1)));cm[:,3]=u8(tipo)
S={'pos':qp,'nor':nl,'uv':qu,'cor':cm,'l0':lz[:,:4],'l1':lz[:,4:8],'l2':lz[:,8:12],'l3':lz[:,12:16]}
for k,a in S.items(): np.ascontiguousarray(a).tofile(OUT+f's_{k}.bin')
F.astype(np.uint32).tofile(OUT+'s_idx.bin')
# atlas de luz dos planos
AT=1024;H=848;M=np.zeros((H,AT,16),np.uint8);ok=TX[:,1]<H;M[TX[ok,1],TX[ok,0]]=cod(Et[ok]);full=np.zeros((H,AT),bool);full[TX[ok,1],TX[ok,0]]=1
from scipy.ndimage import distance_transform_edt
_,ix=distance_transform_edt(~full,return_indices=True);M=M[ix[0],ix[1]]
im=np.concatenate([M[...,c] for c in range(16)],0);Image.fromarray(im,'L').save(A+'luz.webp',quality=82,method=6);print('luz.webp',os.path.getsize(A+'luz.webp')//1024,'KB',im.shape)
pl=[]
for p,lm in zip(PLANO,J['lm']): q={k:p[k] for k in('nome','o','u','v','n','cam') if k in p};q['lm']=[lm[0],lm[1]*AT/H,lm[2],lm[3]*AT/H];q['cor']=p.get('cor',[1,1,1]);q['esc']=p.get('esc',1);q['uv']=[p.get('uv0',[0,0]),p.get('uv1',[1,1])];pl.append(q)
# panorama e luz ambiente do lobo, com as cores de cada luz
COR=dict(fogo=np.array([1.,.43,.145]),jan=np.array([.36,.52,1.]),vela=np.array([1.,.57,.225]));INT=dict(fogo=32.,jan=6.4,vela=1.45);W=[]
ac=[0,1,2,3,4,5,6]
pa=np.load(MESA+'/build/pano.npy');im=np.zeros(pa.shape[:2]+(3,))
for c in ac: t=J['can'][c]['t'];f=.5 if t!='jan' else 1.;im+=pa[:,:,c]*COR[t]*INT[t]*f
h,w=im.shape[:2];y,x=np.mgrid[0:h,0:w];th=(y+.5)/h*np.pi;ph=((x+.5)/w-.5)*2*np.pi;d=np.stack([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)],-1);dw=np.sin(th)*(np.pi/h)*(2*np.pi/w)
X,Y,Z=d[...,0],d[...,1],d[...,2];bas=[(.282095*np.ones_like(X),.282095*3.141593),(.488603*Y,.488603*2.094395),(.488603*Z,.488603*2.094395),(.488603*X,.488603*2.094395),(1.092548*X*Y,1.092548*.785398),(1.092548*Y*Z,1.092548*.785398),(.315392*(3*Z*Z-1),.315392*.785398),(1.092548*X*Z,1.092548*.785398),(.546274*(X*X-Y*Y),.546274*.785398)]
sh=[((im*(b*dw)[...,None]).sum((0,1))*k/np.pi).round(5).tolist() for b,k in bas];print('SH0',sh[0])
# chamas e janela aparecem no reflexo
ce=np.array([-.60,1.27,-.80])
def brilha(p,rad,cor):
    v=np.array(p)-ce;r=np.linalg.norm(v);a=np.arccos(np.clip(d@(v/r),-1,1));im[:]+=np.exp(-(a/(rad/r))**2)[...,None]*np.array(cor)
K=J['can'];brilha([0,.52,-3.86],.26,COR['fogo']*9);brilha(np.array(K[3]['p'])+[0,.005,0],.022,COR['vela']*60);brilha(np.array(K[5]['p'])+[0,.005,0],.022,COR['vela']*60)
W0,W1,H0,H1=D['JAN'];t=(-3.05-ce[0])/np.where(np.abs(X)<1e-6,1e-6,X);yy=ce[1]+Y*t;zz=ce[2]+Z*t;j=(t>0)&(yy>H0+.03)&(yy<H1-.03)&(zz>W0+.03)&(zz<W1-.03)&(np.abs(zz-(W0+W1)/2)>.025)&(np.abs(yy-H0-(H1-H0)*.36)>.02)&(np.abs(yy-H0-(H1-H0)*.70)>.02);im[j]=np.array([.20,.30,.62])*1.5
mx=np.maximum(im.max(-1,keepdims=True),1e-6);e=np.ceil(np.log2(mx));rg=np.clip(im/2.**e*255,0,255);Image.fromarray(np.dstack([rg,np.clip(e+128,0,255)]).astype(np.uint8),'RGBA').save(A+'pano.png');print('pano',os.path.getsize(A+'pano.png')//1024,'KB')
S={k:dict(n=a.shape[1],t=a.dtype.name) for k,a in S.items()}
json.dump(dict(solido=dict(v=len(P),i=int(F.size),min=lo.tolist(),max=hi.tolist(),umin=um.tolist(),uext=ue.tolist(),grupos=gr,fluxos=S),planos=pl,luz=dict(esc=esc.tolist(),can=J['can'],cor={k:v.tolist() for k,v in COR.items()},int=INT,sh=sh),velas=D['LUZ']['velas'],lug=D['LUG'],jan=D['JAN']),open(OUT+'sala.json','w'));print(len(P),'v',len(F),'t',len(gr),'grupos')
