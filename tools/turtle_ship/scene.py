import bpy,sys,math,mathutils,os
exec(open('look.py').read()); setup(os.path.abspath('tex/v2.glb'),'tex/fin'); sc=bpy.context.scene; sc.name='Turtle Ironclad'
sc.frame_start,sc.frame_end=1,max(2,int(max(a.frame_range[1] for a in bpy.data.actions)))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); arm.show_in_front=False; arm.data.display_type='WIRE'; arm.hide_set(True)
nd={n:v for n,v in(('GARRISON FLAG (front mast)',(0,-5.36,19.3)),('CIV FLAG (rear mast)',(0,4.63,22.3)))}
for n,p in nd.items():
    me=bpy.data.meshes.new(n); w,h=3.6,2.3; me.from_pydata([(0,0,0),(0,w,0),(0,w,h),(0,0,h)],[],[(0,1,2,3)]); o=bpy.data.objects.new(n,me); o.location=p; sc.collection.objects.link(o); m=bpy.data.materials.new(n); m.diffuse_color=(.9,.9,.9,1); me.materials.append(m)
c=bpy.data.cameras.new('Game view'); co=bpy.data.objects.new('Game view',c); sc.collection.objects.link(co); sc.camera=co; c.lens=60
def cam(az,el,d,tz):
    t=mathutils.Vector((0,0,tz)); a,e=math.radians(az),math.radians(el); co.location=t+d*mathutils.Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x,sc.render.resolution_y=1000,760; rgb=next(n for n in bpy.data.node_groups['PLAYER COLOUR'].nodes if n.type=='RGB').outputs[0]
for nm,v in {'blue':(.02,.10,.75),'red':(.72,.02,.02),'yellow':(.85,.62,.02)}.items():
    rgb.default_value=(*v,1); cam(-38,30,66,8); sc.render.filepath=os.path.abspath(f'tex/pc_{nm}.png'); bpy.ops.render.render(write_still=True)
rgb.default_value=(.02,.10,.75,1); cam(-50,42,82,8)
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active; sp.shading.type='MATERIAL'; sp.shading.use_scene_world=True; sp.shading.use_scene_lights=True; sp.overlay.show_floor=False; sp.overlay.show_axis_x=sp.overlay.show_axis_y=False; sp.overlay.show_extras=False; sp.clip_end=1000
            r3=sp.region_3d; r3.view_perspective='PERSP'; r3.view_location=(0,0,8); r3.view_distance=62; r3.view_rotation=co.rotation_euler.to_quaternion()
bpy.ops.object.select_all(action='DESELECT'); bpy.ops.file.pack_all()
out=sys.argv[-1]; os.makedirs(os.path.dirname(out),exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=out); print('SAVED',out)
