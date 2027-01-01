import sys
from caminhos import MESA,REPO
from prev import *
import subprocess
import lobo_cabeca as L, lobo_corpo as C, pelo
from ver_pelo import curvas
H=np.load(MESA+'/build/cabeca_raw.npz');D=np.load(MESA+'/build/corpo_raw.npz');R=np.load(MESA+'/build/roupa_raw.npz')
s=reset()
w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.10,.09,.11,1);w.inputs[1].default_value=.25
pele=mat('p',(.30,.27,.24),.6);corpo=mat('c',(.12,.085,.06),.7);g=mat('g',(.05,.04,.035),.3);ma=mat('m',(.5,.33,.2),.45);nariz=mat('nariz',(.018,.016,.017),.33,coat=.35);olho=mat('olho',(.5,.27,.04),.05,coat=1)
la=mat('la',(.075,.10,.07),.9);li=mat('li',(.50,.44,.35),.85);go=mat('go',(.11,.085,.065),.9)
sc=C.CESC
mesh('maos',D['v'],D['f'],pele);mesh('corpo',D['bv'],D['bf'],corpo);mesh('gar',D['gv'],D['gf'],g)
v=H['v'];_,le,l2,cb,ct,k,Q,sx=pelo.campos(v,None);aux=L.head_aux(v)
col=cb*.45; an=np.exp(-(np.maximum(aux[:,0]-.1,0)/.25)**2)[:,None]; col=col*(1-an)+pelo.PRETO*.6*an; bl=np.clip(aux[:,1]*1.5,0,1)[:,None]; col=col*(1-bl)+pelo.PRETO*.5*bl
mesh('cab',v*sc+C.CABECA,H['f'],mat('pele',rough=.6,vcol=True),colors=col);mesh('nar',H['nv']*sc+C.CABECA,H['nf'],nariz)
for q in (1,-1):
    e=L.EYE.copy();e[0]*=q
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=L.ER*sc,location=tuple(e*sc+C.CABECA));o=bpy.context.object;o.data.materials.append(olho);bpy.ops.object.shade_smooth()
h=dict(np.load(MESA+'/build/pelo_cabeca.npz'));h['X']=h['X']*sc+C.CABECA;h['larg']=h['larg']*sc;curvas(h)
for m in range(2): mesh('mg%d'%m,R['manga%d_v'%m],R['manga%d_f'%m],li)
if 'capa_v' in R: mesh('capa',R['capa_v'],R['capa_f'],la)
if 'gola_v' in R: mesh('gola',R['gola_v'],R['gola_f'],go)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,74,86));o=bpy.context.object;o.scale=(260,4,124);o.data.materials.append(ma)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,120,-210));o=bpy.context.object;o.scale=(700,500,4);o.data.materials.append(mat('pa',(.2,.14,.09),.9))
light('POINT',(260,60,10),(0,90,30),900000,(1,.45,.16),22)      # lareira
light('POINT',(6,102,72),(0,90,30),42000,(1,.60,.28),2.0)      # vela
light('AREA',(-190,190,-120),(0,120,0),260000,(.42,.58,1),90)   # janela
V={'mesa':((92,128,160),(0,108,14),40),'frente':((10,126,170),(0,106,14),50),'rosto':((46,132,92),(0,126,12),62),'maos':((30,110,110),(4,79,42),55)}
fs=[];arg=sys.argv[1].split(',') if len(sys.argv)>1 else ['mesa','rosto']
for k in arg:
    if s.camera: bpy.data.objects.remove(s.camera)
    a,b,l=V[k];cam(a,b,lens=l);p=MESA+f'/prev/tudo_{k}.png';shot(p,960,720,int(sys.argv[2]) if len(sys.argv)>2 else 32);fs.append(p)
if len(fs)>1: subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',f] for f in fs],[])+['-filter_complex',f'hstack=inputs={len(fs)}',MESA+'/prev/tudo.png'])
