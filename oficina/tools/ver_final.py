# previa do lobo vestido no Cycles com as texturas
import sys
from caminhos import MESA,REPO
from prev import *
import subprocess,pickle
import lobo_cabeca as L, lobo_corpo as C, pelo
from ver_pelo import curvas
T=MESA+'/tex/'
def mtex(nome,pasta,esc,tinta=(1,1,1),rmul=1.,nforca=1.,sat=1.,val=1.,metal=0):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];N=nt.nodes.new
    uv=N('ShaderNodeUVMap');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,esc,1);nt.links.new(uv.outputs[0],mp.inputs[0])
    def im(f,c): 
        n=N('ShaderNodeTexImage');n.image=bpy.data.images.load(f);n.image.colorspace_settings.name=c;nt.links.new(mp.outputs[0],n.inputs[0]);return n
    d=im(T+pasta+'/Diffuse.jpg','sRGB');h=N('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;nt.links.new(d.outputs[0],h.inputs['Color'])
    x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*tinta,1);nt.links.new(h.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],b.inputs['Base Color'])
    n=im(T+pasta+'/nor_gl.jpg','Non-Color');nm=N('ShaderNodeNormalMap');nm.inputs[0].default_value=nforca;nt.links.new(n.outputs[0],nm.inputs[1]);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    a=im(T+pasta+'/arm.jpg','Non-Color');sp=N('ShaderNodeSeparateColor');nt.links.new(a.outputs[0],sp.inputs[0]);mu=N('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=rmul;nt.links.new(sp.outputs[1],mu.inputs[0]);nt.links.new(mu.outputs[0],b.inputs['Roughness'])
    b.inputs['Metallic'].default_value=metal
    return m
def meshuv(nome,v,f,uv,m,n=None):
    o=mesh(nome,v,f,m);me=o.data;l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',uv[f].astype(np.float32).ravel())
    return o
def monta(s):
    H=np.load(MESA+'/build/cabeca_raw.npz');D=np.load(MESA+'/build/corpo_raw.npz');V=pickle.load(open(MESA+'/build/vestuario.pkl','rb'))
    M={'la':mtex('la','caban',5,(.20,.30,.17),1,1.2,.0,1.1),'malha':mtex('malha','knitted_fleece',5,(1.1,.80,.56),1,1.2,.3,1.3),'linho':mtex('linho','rough_linen',3,(.86,.76,.60),1,1,.0,1.1),
       'couro':mtex('couro','fabric_leather_02',2.6,(.62,.50,.42),.95,1.1,.9,.8),'couro2':mtex('couro2','brown_leather',3,(.55,.42,.36),.9,1.,.8,.9),'remendo':mtex('rem','wool_boucle',5,(.85,.62,.42),1,1,.5,.9),
       'linha':mat('linha',(.52,.43,.29),.8),'bronze':mat('bronze',(.42,.24,.09),.36),'ferro':mat('ferro',(.16,.15,.145),.42),'furo':mat('furo',(.02,.015,.012),.8),'cordao':mat('cordao',(.20,.13,.075),.85)}
    for k in('bronze','ferro'): M[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
    for k,l in V.items():
        for i,(P,N,U,F,mt,_) in enumerate(l): meshuv(f'{k}{i}',P,F,U,M[mt])
    pele=mat('p',(.17,.15,.135),.6);g=mat('g',(.045,.038,.033),.28);nariz=mat('nariz',(.018,.016,.017),.33,coat=.35);olho=mat('olho',(.5,.27,.04),.05,coat=1);corpo=mat('c',(.06,.05,.04),.9)
    sc=C.CESC
    mesh('maos',D['v'],D['f'],pele);mesh('gar',D['gv'],D['gf'],g)
    v=H['v'];_,le,l2,cb,ct,k,Q,sx=pelo.campos(v,None);aux=L.head_aux(v)
    col=cb*.45; an=np.exp(-(np.maximum(aux[:,0]-.1,0)/.25)**2)[:,None]; col=col*(1-an)+pelo.PRETO*.6*an; bl=np.clip(aux[:,1]*1.5,0,1)[:,None]; col=col*(1-bl)+pelo.PRETO*.5*bl
    mesh('cab',v*sc+C.CABECA,H['f'],mat('pele',rough=.6,vcol=True),colors=col);mesh('nar',H['nv']*sc+C.CABECA,H['nf'],nariz)
    for q in (1,-1):
        e=L.EYE.copy();e[0]*=q
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=L.ER*sc,location=tuple(e*sc+C.CABECA));o=bpy.context.object;o.data.materials.append(olho);bpy.ops.object.shade_smooth()
    h=dict(np.load(MESA+'/build/pelo_cabeca.npz'));h['X']=h['X']*sc+C.CABECA;h['larg']=h['larg']*sc;curvas(h)
    try: h2=dict(np.load(MESA+'/build/pelo_maos.npz'));curvas(h2,'pm')
    except Exception as e: pass
if __name__=='__main__':
    s=reset();w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.10,.09,.11,1);w.inputs[1].default_value=.35
    monta(s)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,74,86));o=bpy.context.object;o.scale=(260,4,124);o.data.materials.append(mat('m',(.5,.33,.2),.45))
    light('POINT',(260,60,10),(0,90,30),1100000,(1,.45,.16),22);light('POINT',(8,106,76),(0,90,30),60000,(1,.60,.28),2.5);light('AREA',(-190,190,-120),(0,120,0),300000,(.42,.58,1),90)
    V={'mesa':((70,126,150),(0,106,14),46),'peito':((24,112,110),(0,100,12),62),'maos':((34,112,104),(4,80,42),52),'rosto':((40,131,84),(0,127,14),60)}
    fs=[];arg=sys.argv[1].split(',') if len(sys.argv)>1 else ['mesa','peito']
    for k in arg:
        if s.camera: bpy.data.objects.remove(s.camera)
        a,b,l=V[k];cam(a,b,lens=l);p=MESA+f'/prev/fin_{k}.png';shot(p,960,760,int(sys.argv[2]) if len(sys.argv)>2 else 32);fs.append(p)
    if len(fs)>1: subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',f] for f in fs],[])+['-filter_complex',f'hstack=inputs={len(fs)}',MESA+'/prev/fin.png'])
