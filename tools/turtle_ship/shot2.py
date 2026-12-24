import bpy,sys,math,mathutils
glb,out,tex=sys.argv[-3:]
exec(open('look.py').read()); import os; setup(os.path.abspath(glb),tex); out=os.path.abspath(out)
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1000,760
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.lens=60
for nm,(az,el,d,tz) in VIEWS.items():
    t=mathutils.Vector((0,0,tz)); a,e=math.radians(az),math.radians(el); co.location=t+d*mathutils.Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); 
    if nm=='head': t=mathutils.Vector((0,-17,8)); co.location=t+mathutils.Vector((13,-14,6))
    if nm=='wall': t=mathutils.Vector((5,-3,5)); co.location=t+mathutils.Vector((17,-7,8))
    co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}_{nm}.png'; bpy.ops.render.render(write_still=True)
