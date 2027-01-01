import sys
from caminhos import MESA,REPO
import numpy as np, math, subprocess
from prev import *
import lobo_cabeca as L, pelo
def curvas(h,name='pelo'):
    X=h['X'];n,K,_=X.shape
    hc=bpy.data.hair_curves.new(name); hc.add_curves([K]*n)
    hc.attributes['position'].data.foreach_set('vector',X.astype(np.float32).ravel()) if 'position' in hc.attributes else None
    r=np.linspace(1,0,K)**.6; rad=(h['larg'][:,None]*.5*np.maximum(r,.12)[None]).astype(np.float32)
    a=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',rad.ravel())
    for nm,key in (('cb','cb'),('ct','ct')):
        a=hc.attributes.new(nm,'FLOAT_COLOR','CURVE'); c=np.ones((n,4),np.float32);c[:,:3]=h[key];a.data.foreach_set('color',c.ravel())
    a=hc.attributes.new('kk','FLOAT','CURVE');a.data.foreach_set('value',h['k'].astype(np.float32))
    o=bpy.data.objects.new(name,hc);bpy.context.scene.collection.objects.link(o)
    m=bpy.data.materials.new('pelo');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    N=nt.nodes.new;out=N('ShaderNodeOutputMaterial');hb=N('ShaderNodeBsdfHairPrincipled');hb.parametrization='COLOR'
    hb.inputs['Roughness'].default_value=.34;hb.inputs['Radial Roughness'].default_value=.42
    A=N('ShaderNodeAttribute');A.attribute_name='cb';B=N('ShaderNodeAttribute');B.attribute_name='ct';C=N('ShaderNodeAttribute');C.attribute_name='kk'
    hi=N('ShaderNodeHairInfo');mp=N('ShaderNodeMapRange');mp.inputs[1].default_value=.35;mp.inputs[2].default_value=.95
    mu=N('ShaderNodeMath');mu.operation='MULTIPLY';mx=N('ShaderNodeMix');mx.data_type='RGBA'
    L_=nt.links.new; L_(hi.outputs['Intercept'],mp.inputs[0]);L_(mp.outputs[0],mu.inputs[0]);L_(C.outputs['Fac'],mu.inputs[1]);L_(mu.outputs[0],mx.inputs[0])
    L_(A.outputs['Color'],mx.inputs[6]);L_(B.outputs['Color'],mx.inputs[7]);L_(mx.outputs[2],hb.inputs['Color']);L_(hb.outputs[0],out.inputs[0])
    hc.materials.append(m);return o
if __name__=='__main__':
    D=np.load(MESA+'/build/cabeca_raw.npz');h=dict(np.load(MESA+'/build/pelo_cabeca.npz'))
    s=reset()
    v=D['v'];_,le,li,cb,ct,k,Q,sx=pelo.campos(v,None);aux=L.head_aux(v)
    col=cb*.45; an=np.exp(-(np.maximum(aux[:,0]-.1,0)/.25)**2)[:,None]; col=col*(1-an)+pelo.PRETO*.6*an; bl=np.clip(aux[:,1]*1.5,0,1)[:,None]; col=col*(1-bl)+pelo.PRETO*.5*bl
    pele=mat('pele',rough=.6,vcol=True); nariz=mat('nariz',(.018,.016,.017),.33,coat=.35); olho=mat('olho',(.5,.27,.04),.05,coat=1)
    mesh('cab',v,D['f'],pele,colors=col); mesh('nar',D['nv'],D['nf'],nariz)
    for sx_ in (1,-1):
        e=L.EYE.copy();e[0]*=sx_
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=L.ER,location=tuple(e));o=bpy.context.object;o.data.materials.append(olho);bpy.ops.object.shade_smooth()
    curvas(h)
    light('AREA',(55,30,45),(0,0,2),70000,(1,.72,.45),22)
    light('AREA',(-60,35,-25),(0,0,0),50000,(.5,.68,1),22)
    light('AREA',(-25,10,60),(0,0,0),12000,(1,.85,.7),25)
    views={'frente':(6,0,78),'34':(46,6,60),'lado':(75,2,0),'perto':(20,3,40)}
    which=sys.argv[1].split(',') if len(sys.argv)>1 else ['frente','34'];TAM=int(sys.argv[2]) if len(sys.argv)>2 else 800
    fs=[]
    for k in which:
        if s.camera: bpy.data.objects.remove(s.camera)
        cam(views[k],(0,0.5,1) if k!='perto' else (1,1,4),lens=62 if k!='perto' else 75); p=MESA+f'/prev/pelo_{k}.png'; shot(p,TAM,TAM,int(sys.argv[3]) if len(sys.argv)>3 else 24); fs.append(p)
    subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',f] for f in fs],[])+(['-filter_complex',f'hstack=inputs={len(fs)}'] if len(fs)>1 else [])+[MESA+'/prev/pelo.png'])
