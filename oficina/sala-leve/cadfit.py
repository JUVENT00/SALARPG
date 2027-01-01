import numpy as np, pickle, math, json
from scipy.spatial import cKDTree; from scipy.optimize import minimize
K=np.load('/home/claude/mesa/build/cadeiras.npz');D=pickle.load(open('/home/claude/mesa/build/sala.pkl','rb'));C=[p for p in D['PART'] if p['g']=='cadeira'];ZC=[-1.52,-.76,0.,.76,1.52];i=0;R_=[]
for s in (-1,1):
    for z in ZC:
        j=(i*3+(1 if s>0 else 0))%4;v=K[f'v{j}'].copy()
        if i%2: v[:,0]*=-1
        t=cKDTree(v);P=C[i]['P'][::9]
        def f(x):
            ry=(math.pi/2 if s<0 else -math.pi/2)+x[0];c,k=math.cos(ry),math.sin(ry);R=np.array([[c,0,k],[0,1,0],[-k,0,c]]);q=(P-[s*(.86+x[1]),0,z])@R*100;return t.query(q)[0].mean()
        b=min((minimize(f,[a,.015],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-4)) for a in (-.05,0,.05)),key=lambda r:r.fun);R_.append(dict(lado=s,z=z,ry=round(float(b.x[0]),4),x=round(float(s*(.86+b.x[1])),4),motivo=j));print(i,R_[-1],'erro cm',round(b.fun,4));i+=1
json.dump(R_,open('/home/claude/mesa/build/cadfit.json','w'))
q=[K[f'v{j}'] for j in range(4)]+[K['vm']]
for a in q: 
    m=(np.abs(a[:,0])<8)&(a[:,2]>-10)&(a[:,2]<10);m2=(np.abs(a[:,0])<6)&(a[:,1]>60)&(a[:,1]<90);print('assento y',a[m&(a[:,1]>35)][:,1].max().round(1),'encosto z frente',a[m2][:,2].max().round(1),'topo',a[:,1].max().round(1),'larg',np.ptp(a[:,0]).round(1))
