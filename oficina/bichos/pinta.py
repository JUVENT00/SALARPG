# Retoques: pele de sapo com verruga e mancha, ouro batido na coroa, breu dentro do capuz do mestre, olho aceso
import sys; sys.path.insert(0,'/home/claude/mesa/tools')
import numpy as np
from scipy.spatial import cKDTree
from pelo import fb
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def caroco(P,N,sem,r0,r1,sep,q=None):
    """bolinhas espalhadas: altura (0..1), empurrão da normal e sorte de cada uma"""
    rg=np.random.default_rng(sem);c=P if q is None else P[q];k=rg.choice(len(c),min(len(c),60000),replace=False);X=c[k];ok=np.ones(len(X),bool);t=cKDTree(X);viz=t.query_ball_point(X,sep)
    for i in range(len(X)):
        if ok[i]: v=np.array(viz[i]);v=v[v>i];ok[v]=False
    X=X[ok];R=rg.uniform(r0,r1,len(X))*rg.uniform(.6,1.,len(X));S=rg.random(len(X));d,i=cKDTree(X).query(P,k=3);h=np.zeros(len(P));g=np.zeros_like(P);s=np.zeros(len(P))
    for j in range(3): r=R[i[:,j]];u=d[:,j]/r;a=np.exp(-u**2*1.6)*(u<2.2);m=a>h;h=np.where(m,a,h);g=np.where(m[:,None],(P-X[i[:,j]])/r[:,None]*a[:,None]*2.2,g);s=np.where(m,S[i[:,j]],s)
    return h,g,s
def sapo(d):
    P,N,c=d['P'],d['N'],d['cor'].copy();rug=d['rug'];verde=(c[:,1]>c[:,0]*1.25)&(c[:,1]>c[:,2]*1.1)&(d['mat']=='Material.021');barr=(~verde)&(d['mat']=='Material.021')&(c.min(1)>.35)
    q=np.where(verde)[0];h,g,s=caroco(P[q],N[q],5,.0055,.0125,.0135);h2,g2,_=caroco(P[q],N[q],9,.0018,.0032,.0052);n1=fb(P[q]*9,3);n2=fb(P[q]*24,4);alto=np.clip(N[q][:,1]*.5+.5,0,1)
    k=c[q];man=ss(.05,.38,n1+.35*n2)[:,None];k=k*(1-.62*man*(.35+.65*alto[:,None]))*(1+.16*n2)[:,None];k=k*(1-.30*np.exp(-((h-.28)/.16)**2))[:,None]+np.array([.10,.13,.02])*(h**2*(.25+.75*s))[:,None];k=k*np.array([1.05,1.,.72]);c[q]=np.clip(k,0,1);N=N.copy();N[q]=nrm(N[q]+g*.85+g2*.30+0);rug[q]=np.clip(.40-.10*h+.10*n2,.24,.7)
    q=np.where(barr)[0];h2,g2,_=caroco(P[q],N[q],12,.0030,.0052,.0074);n1=fb(P[q]*14,6);c[q]*=(1-.16*np.exp(-((h2-.25)/.2)**2)+.10*n1)[:,None]*np.array([1.,.97,.86]);N[q]=nrm(N[q]+g2*.35);rug[q]=.45
    q=np.where(d['mat']=='Material.019')[0];h3,g3,_=caroco(P[q],N[q],15,.006,.011,.010);n1=fb(P[q]*30,8);c[q]=np.array([.86,.55,.17])*(1-.25*np.clip(n1,0,1))[:,None];N[q]=nrm(N[q]-g3*.20+.05*np.stack([fb(P[q]*60,20+i) for i in range(3)],1));d['met'][q]=1;rug[q]=np.clip(.33+.14*n1,.2,.6)
    q=np.where(d['mat']=='Material.018')[0];c[q]=[.05,.55,.12];rug[q]=.12
    verm=(c[:,0]>c[:,1]*2.2)&(d['mat']=='Material.021');q=np.where(verm)[0];n1=fb(P[q]*np.array([22,6,22]),11);f=np.sin(P[q]@np.array([900.,1400,700]))*.5+.5;c[q]*=(1+.25*n1-.14*f)[:,None];N[q]=nrm(N[q]+.10*np.stack([fb(P[q]*40,30+i) for i in range(3)],1));rug[q]=.85
    return c,N,rug
def mestre(d):
    P,N,c=d['P'],d['N'],d['cor'].copy();rug=d['rug'];e=((P[:,0]+.004)/.128)**2+((P[:,1]-1.378)/.150)**2;den=(1-ss(.80,1.12,e))*(1-ss(.035,.105,P[:,2]))*(P[:,1]>1.2);roxo=(c[:,2]>c[:,1]*1.6)&(c[:,0]>c[:,1]*1.25);n1=fb(P*np.array([26,9,26]),3)
    c=np.where(roxo[:,None],c*np.array([1.55,1.25,1.75]),c*1.35);c*=(1+.30*n1)[:,None];f=np.sin(P@np.array([1500.,900,1100]))*np.sin(P@np.array([-700.,1600,900]));c*=(1+.10*f)[:,None];c=c*(1-den)[:,None];N=nrm(N+.10*np.stack([fb(P*34,10+i) for i in range(3)],1)*(1-den)[:,None]);rug[:]=np.where(d['mat']=='defaultMat',.92,.55);d['breu']=den;return c,N,rug
def lobo(d):
    c=d['cor'].copy();P=d['P'];n1=fb(P*np.array([30,8,30]),3);azul=(c[:,2]>c[:,0]*1.12)&(c.min(1)>.08);k=c[azul];l=k.mean(1,keepdims=True);c[azul]=(l+(k-l)*.45)*np.array([1.03,1.,.98])*(.86+.25*n1[azul])[:,None];return c,d['N'],d['rug']
def lobox(d):
    c=d['cor'].copy();l=c@np.array([.3,.55,.15]);c=np.clip(l[:,None]+(c-l[:,None])*1.35,0,1);c=c**1.18;return c,d['N'],np.clip(d['rug'],.45,1)
def corvo(d):
    c=d['cor'].copy();P=d['P'];e=np.zeros(len(P))
    for s in (1,-1): e=np.maximum(e,1-ss(.55,1.15,((P[:,0]-s*.042)/.024)**2+((P[:,1]-1.101)/.0105)**2))
    e*=P[:,2]>.05;c=c*(1-e)[:,None]+np.array([.75,.10,.02])*e[:,None];d['rug']=np.where(e>.5,.12,d['rug']);d['brilha']=e*.35;return c,d['N'],d['rug']
def panda(d):
    c=d['cor'].copy();P=d['P'];br=c.min(1)>.55;q=np.where(br)[0];n=fb(P[q]*np.array([46,15,46]),4);c[q]*=(.80+.16*n)[:,None]*np.array([1.,.965,.90]);N=d['N'].copy();N[q]=nrm(N[q]+.16*np.stack([fb(P[q]*np.array([60,20,60]),20+i) for i in range(3)],1));return c,N,np.where(br,.9,d['rug'])
def raposa(d):
    c=d['cor'].copy();P=d['P'];N=d['N'].copy();pe=(d['mat']=='T_Body');q=np.where(pe)[0];n=fb(P[q]*np.array([60,18,60]),4);n2=fb(P[q]*np.array([130,40,130]),5);c[q]*=(.90+.14*n+.09*n2)[:,None];N[q]=nrm(N[q]+.13*np.stack([fb(P[q]*np.array([90,28,90]),20+i) for i in range(3)],1));return c,N,d['rug']

def tartaruga(d):
    q=d['mat']=='conta';rug=d['rug'];P=d['P'];rug[q]=np.clip(.36+.12*fb(P[q]*60,7),.24,.6);return d['cor'],d['N'],rug
