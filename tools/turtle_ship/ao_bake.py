# AO bake of the whole ship onto its two existing pages (gap: the source Masks.R is 255 everywhere)
import bpy, sys, numpy as np
src, out = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.render.threads_mode='FIXED'; sc.render.threads=8
sc.world=bpy.data.worlds.new('w'); sc.world.light_settings.distance=3.0
for a in [o for o in bpy.data.objects if o.type=='ARMATURE']:
    a.animation_data_clear(); a.data.pose_position='REST'
ms=[o for o in bpy.data.objects if o.type=='MESH' and o.data.uv_layers]
print('meshes',len(ms),[m.name for m in bpy.data.materials], tuple(max((o.matrix_world@v.co)[i] for o in ms for v in o.data.vertices) for i in range(3)))
imgs={}
for m in {s.material for o in ms for s in o.material_slots if s.material}:
    im=bpy.data.images.new('ao_'+m.name.replace(' ','_'),2048,2048,float_buffer=False); im.colorspace_settings.name='Non-Color'; imgs[m.name]=im
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active=ms[0]
bpy.ops.object.bake(type='AO',margin=8,use_clear=True)
for k,im in imgs.items():
    im.filepath_raw=f"{out}/{im.name}.png"; im.file_format='PNG'; im.save(); print('saved',im.name)
