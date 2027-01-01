# Previa rapida no Cycles
import bpy, numpy as np, math, mathutils, sys
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.cycles.max_bounces=4
    s.view_settings.view_transform='AgX'; s.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.42,0.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.35
    return s
def mesh(name,v,f,mat=None,smooth=True,colors=None):
    me=bpy.data.meshes.new(name)
    v=np.asarray(v,np.float32);f=np.asarray(f,np.int32)
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32))
    me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if colors is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.ones((len(v),4),np.float32); c[:,:3]=colors; a.data.foreach_set('color',c.ravel())
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob
def mat(name,col=(.6,.55,.5),rough=.6,spec=.5,vcol=False,sss=0,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=spec
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    if coat: b.inputs['Coat Weight'].default_value=coat
    if vcol:
        n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Col';m.node_tree.links.new(n.outputs[0],b.inputs['Base Color'])
    return m
def light(kind,loc,target,energy,col,size=1):
    l=bpy.data.lights.new('l',kind);l.energy=energy;l.color=col
    if kind=='AREA': l.size=size
    elif kind in('POINT','SPOT'): l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);o.location=loc
    o.rotation_euler=(mathutils.Vector(target)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.collection.objects.link(o);return o
def cam(loc,target,lens=70,up='Y'):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_start=.01;c.clip_end=10000
    o=bpy.data.objects.new('c',c);o.location=loc
    d=(mathutils.Vector(target)-mathutils.Vector(loc)).normalized()
    upv=mathutils.Vector((0,1,0)) if up=='Y' else mathutils.Vector((0,0,1))
    r=d.cross(upv).normalized();u=r.cross(d)
    M=mathutils.Matrix((r,u,-d)).transposed().to_4x4();M.translation=mathutils.Vector(loc);o.matrix_world=M
    bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o;return o
def shot(path,w=640,h=640,spp=16):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=spp;s.render.filepath=path
    s.render.image_settings.file_format='PNG'
    import os,contextlib
    fd=os.dup(1);dn=os.open(os.devnull,os.O_WRONLY);os.dup2(dn,1)
    try: bpy.ops.render.render(write_still=True)
    finally: os.dup2(fd,1);os.close(dn);os.close(fd)
