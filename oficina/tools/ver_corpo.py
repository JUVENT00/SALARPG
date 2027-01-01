import sys
from caminhos import MESA,REPO
from prev import *
import subprocess
import lobo_cabeca as L, lobo_corpo as C
D=np.load(MESA+'/build/corpo_raw.npz');H=np.load(MESA+'/build/cabeca_raw.npz')
s=reset()
pele=mat('p',(.42,.38,.34),.6);corpo=mat('c',(.25,.2,.17),.8);g=mat('g',(.05,.045,.04),.3);ma=mat('m',(.5,.33,.2),.6)
mesh('maos',D['v'],D['f'],pele);mesh('corpo',D['bv'],D['bf'],corpo);mesh('gar',D['gv'],D['gf'],g)
mesh('cab',H['v']*C.CESC+C.CABECA,H['f'],pele)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,74,64));o=bpy.context.object;o.scale=(160,4,84);o.data.materials.append(ma)
light('AREA',(80,170,90),(0,90,30),220000,(1,.85,.7),40);light('AREA',(-90,140,-20),(0,90,20),120000,(.6,.75,1),40)
V={'frente':((10,122,165),(0,106,10),58),'maos':((6,104,92),(4,78,42),60),'maos2':((62,92,78),(10,79,44),70)}
fs=[]
for k in (sys.argv[1].split(',') if len(sys.argv)>1 else V):
    if s.camera: bpy.data.objects.remove(s.camera)
    a,b,l=V[k];cam(a,b,lens=l);p=MESA+f'/prev/corpo_{k}.png';shot(p,760,620,12);fs.append(p)
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',f] for f in fs],[])+['-filter_complex',f'hstack=inputs={len(fs)}',MESA+'/prev/corpo.png'])
