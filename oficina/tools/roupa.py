# Roupa: simulacao de pano no Blender (m). Camisa (mangas), capa de la, gola-capuz; colete de couro por casca.
import sys
from caminhos import MESA,REPO
import bpy, numpy as np, math, time, mathutils
from prev import reset, mesh
import lobo_corpo as C
from sdf import *
M=0.01
def limpa():
    s=reset(); s.gravity=(0,-9.81,0); s.unit_settings.scale_length=1; return s
def decima(o,r):
    m=o.modifiers.new('d','DECIMATE');m.ratio=r; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
def colisor(o,th=.006,fr=12):
    o.modifiers.new('col','COLLISION'); c=o.collision; c.thickness_outer=th;c.thickness_inner=.02;c.cloth_friction=fr;c.damping=.3
def grade(nu,nv,fn,fecha=False):
    V=[];U=[];F=[]
    for j in range(nv):
        for i in range(nu):
            p,uv=fn(i/(nu if fecha else nu-1),j/(nv-1));V.append(p);U.append(uv)
    for j in range(nv-1):
        for i in range(nu if fecha else nu-1):
            a=j*nu+i;b=j*nu+(i+1)%nu;F.append((a,b,b+nu,a+nu))
    return np.array(V),np.array(F),np.array(U)
def simula(o,pin,frames,mass=.25,bend=.8,tens=18,self_=True,dist=.004,shrink=0,pressao=None,qual=8,damp=1.0,final=True):
    s=bpy.context.scene
    g=o.vertex_groups.new(name='pin')
    for i,w in pin.items(): g.add([int(i)],float(w),'REPLACE')
    m=o.modifiers.new('cloth','CLOTH');k=m.settings;k.quality=qual;k.mass=mass;k.air_damping=damp
    k.tension_stiffness=tens;k.compression_stiffness=tens;k.shear_stiffness=tens*.4;k.bending_stiffness=bend
    k.tension_damping=8;k.compression_damping=8;k.shear_damping=6;k.bending_damping=.6
    k.vertex_group_mass='pin';k.shrink_min=shrink
    c=m.collision_settings;c.collision_quality=2;c.distance_min=dist;c.use_self_collision=self_;c.self_distance_min=dist;c.self_friction=6;c.friction=12
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    t=time.time()
    for f in range(1,frames+1):
        s.frame_set(f)
        if f in(2,5) or f%15==0: print(f'   {o.name} q{f} {time.time()-t:.0f}s',flush=True)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh()
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);e.to_mesh_clear()
    print(o.name,'simulado',frames,'quadros',f'{time.time()-t:.1f}s',flush=True)
    return v.reshape(-1,3)
def quad2tri(F): return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
if __name__=='__main__':
    D=np.load(MESA+'/build/corpo_raw.npz'); out={}
    which=sys.argv[1].split(',') if len(sys.argv)>1 else ['mangas','capa','gola']
    try: out=dict(np.load(MESA+'/build/roupa_raw.npz'))
    except Exception: pass
    def corpo():
        o=mesh('corpo',D['bv']*M,D['bf']);decima(o,.055);return o
    # ------- mangas
    if 'mangas' in which:
        for m in range(2):
            s=limpa();b=corpo();colisor(b,.004,10)
            sg=1 if m==0 else -1
            sh=C.OMBRO*[sg,1,1];el=C.COT[m];wr=C.PUN[m]
            # eixo do braco: ombro->cotovelo->48% do antebraco
            P=[sh+np.array([-sg*2.,3.0,0]),sh*.75+el*.25+np.array([sg*1.5,0,0]),sh*.35+el*.65+np.array([sg*1.8,0,0]),el+np.array([sg*.8,-.2,-1.0]),el*.72+wr*.28+np.array([0,.2,0]),el*.50+wr*.50+np.array([0,.2,0])]
            P=np.array(P);R=np.array([10.2,9.2,8.0,7.6,6.7,5.9])
            from scipy.interpolate import CubicSpline
            L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];cs=CubicSpline(L_/L_[-1],P);cr=CubicSpline(L_/L_[-1],R)
            Ltot=L_[-1]; nu=56;nv=74
            # referencial paralelo
            ts=np.linspace(0,1,nv);pc=cs(ts);tg=cs(ts,1);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
            n=np.cross(tg[0],[0,0,1.]);n/=np.linalg.norm(n);Ns=[n]
            for i in range(1,nv):
                n=Ns[-1]-tg[i]*(Ns[-1]@tg[i]);Ns.append(n/np.linalg.norm(n))
            Ns=np.array(Ns);Bs=np.cross(tg,Ns)
            rng=np.random.default_rng(5+m)
            V=[];U=[]
            for j in range(nv):
                for i in range(nu):
                    a=2*math.pi*i/nu; r=cr(ts[j])*(1+.035*math.sin(ts[j]*46+2*math.sin(a*2+m)+a)+.02*math.sin(ts[j]*85+a*3))
                    V.append(pc[j]+Ns[j]*math.cos(a)*r+Bs[j]*math.sin(a)*r);U.append((a*cr(ts[j])*M,ts[j]*Ltot*1.10*M))
            V=np.array(V);F=np.array([(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)])
            V[:,1]=np.maximum(V[:,1],C.TAMPO+.5)
            o=mesh('manga%d'%m,V*M,F)
            # tampo da mesa como colisor
            bpy.ops.mesh.primitive_cube_add(size=1,location=(0,C.TAMPO*M-.05,.62));t=bpy.context.object;t.scale=(1.6,.1,.80);colisor(t,.003,10)
            pin={i:1. for i in range(nu)};pin.update({(nv-1)*nu+i:1. for i in range(nu)});pin.update({(nv-2)*nu+i:.9 for i in range(nu)})
            v=simula(o,pin,40,mass=.12,bend=.25,tens=12,dist=.004,shrink=-.10,qual=6)
            out['manga%d_v'%m]=v/M;out['manga%d_f'%m]=F;out['manga%d_u'%m]=np.array(U)
            np.savez(MESA+'/build/roupa_raw.npz',**out)
    if 'capa' in which:
        s=limpa();b=corpo();colisor(b,.016,18)
        for m in range(2):
            o=mesh('mg%d'%m,out['manga%d_v'%m]*M,out['manga%d_f'%m].astype(int));decima(o,.3);colisor(o,.006,18)
        nu=112;nv=46;r0=11.4;Lc=49.
        half=math.radians(158)
        def fn(u,v):
            a=(u*2-1)*half        # 0 = costas
            # aumenta o pano na barra (godê)
            r=r0+ (r0*.15+Lc*.80)*v**.92
            y=118.5-5*math.cos(a*.5)**2*0 - v*Lc*.50 - (1-math.cos(a))*3.2*(1-v*.5)
            rip=1+.045*v*math.sin(a*11)+.02*v*math.sin(a*23+1)
            x=math.sin(a)*r*1.18*rip; z=-math.cos(a)*r*.96*rip-3.5
            return (x,y,z),((a*(r0+Lc*v*.92))*M,v*Lc*M)
        V,F,U=grade(nu,nv,fn)
        o=mesh('capa',V*M,F)
        pin={i:1. for i in range(nu)};pin.update({nu+i:.6 for i in range(nu)})
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,C.TAMPO*M-.05,.62));t=bpy.context.object;t.scale=(1.6,.1,.80);colisor(t,.004,10)
        v=simula(o,pin,70,mass=.42,bend=2.6,tens=18,dist=.007,qual=6,damp=1.6)
        out['capa_v']=v/M;out['capa_f']=F;out['capa_u']=U;out['capa_n']=np.array([nu,nv])
        np.savez(MESA+'/build/roupa_raw.npz',**out)
    if 'gola' in which:
        s=limpa();b=corpo();colisor(b,.016,20)
        o=mesh('cp',out['capa_v']*M,out['capa_f'].astype(int));decima(o,.35);colisor(o,.010,25)
        nu=100;nv=32
        def fn(u,v):
            a=u*2*math.pi   # 0 = costas
            fr=(1-math.cos(a))*.5   # 1 na frente
            H=21+8*(1-fr)
            r=13.6+1.5*math.sin(v*math.pi)+ v*5.6
            y=112.5+H*(1-v)*.95 - fr*3.0
            rip=1+.05*math.sin(a*7+v*5)+.03*math.sin(a*13-v*9)
            return (math.sin(a)*r*1.05*rip,y,-math.cos(a)*r*.98*rip-3.0+fr*1.5),(a*15*M,v*H*M)
        V,F,U=grade(nu,nv,fn,True)
        o=mesh('gola',V*M,F)
        pin={(nv-1)*nu+i:.35 for i in range(nu)}
        v=simula(o,pin,50,mass=.38,bend=2.2,tens=14,dist=.009,qual=5,damp=1.6)
        out['gola_v']=v/M;out['gola_f']=F;out['gola_u']=U;out['gola_n']=np.array([nu,nv])
        np.savez(MESA+'/build/roupa_raw.npz',**out)
