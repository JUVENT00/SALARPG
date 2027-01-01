import sys
from caminhos import MESA,REPO
import numpy as np, math
from prev import *
import lobo_cabeca as L
D=np.load(MESA+'/build/cabeca_raw.npz')
s=reset()
pele=mat('pele',(.42,.38,.34),.62); nariz=mat('nariz',(.03,.028,.03),.28,coat=.6); olho=mat('olho',(.55,.33,.06),.05,coat=1)
mesh('cab',D['v'],D['f'],pele); mesh('nar',D['nv'],D['nf'],nariz)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=L.ER,location=tuple(L.EYE));o=bpy.context.object;o.data.materials.append(olho);bpy.ops.object.shade_smooth()
e=L.EYE.copy();e[0]*=-1
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=L.ER,location=tuple(e));o=bpy.context.object;o.data.materials.append(olho);bpy.ops.object.shade_smooth()
light('AREA',(45,40,60),(0,0,2),60000,(1,.86,.7),25)
light('AREA',(-60,20,10),(0,0,0),30000,(.6,.75,1),25)
light('AREA',(0,60,-50),(0,0,0),30000,(1,1,1),25)
views={'frente':(0,1,75),'34':(48,8,58),'lado':(75,2,0),'cima':(25,55,50)}
TAM=int(sys.argv[2]) if len(sys.argv)>2 else 560
which=sys.argv[1].split(',') if len(sys.argv)>1 else list(views)
import subprocess
fs=[]
for k in which:
    if s.camera: bpy.data.objects.remove(s.camera)
    cam(views[k],(0,0.5,1),lens=68); p=MESA+f'/prev/cab_{k}.png'; shot(p,TAM,TAM,12); fs.append(p)
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',f] for f in fs],[])+(['-filter_complex',f'hstack=inputs={len(fs)}'] if len(fs)>1 else [])+[MESA+'/prev/cab.png'])
