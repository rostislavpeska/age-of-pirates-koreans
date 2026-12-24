import bpy,sys,math,mathutils,pickle,numpy as np
S,which=sys.argv[-2:]; D=pickle.load(open(S+'/out/pose.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
for m in 'AB':
    M=bpy.data.materials.new(m); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; M.use_backface_culling=True
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{S}/tex/g_{m}_BaseColor.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.65
    if m=='B':
        d=nt.nodes.new('ShaderNodeTexImage'); d.image=bpy.data.images.load(f'{S}/tex/g_B_Details.png'); d.image.colorspace_settings.name='Non-Color'; q=nt.nodes.new('ShaderNodeSeparateColor'); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[7].default_value=(.02,.1,.75,1); nt.links.new(d.outputs[0],q.inputs[0]); nt.links.new(q.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{S}/tex/g_{m}_Normals.png'); n.image.colorspace_settings.name='Non-Color'
    s=nt.nodes.new('ShaderNodeSeparateColor'); c=nt.nodes.new('ShaderNodeCombineColor'); i=nt.nodes.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; nm=nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(n.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],c.inputs[0]); nt.links.new(s.outputs[1],i.inputs[1]); nt.links.new(i.outputs[0],c.inputs[1]); nt.links.new(s.outputs[2],c.inputs[2]); nt.links.new(c.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b.inputs['Normal']); mats['mat'+m.lower()]=M
def add(L,dx=0):
    for mt,P,uv,T in L:
        me=bpy.data.meshes.new('x'); Q=np.stack([-P[:,0],-P[:,2],P[:,1]],1)+[dx,0,0]; F=T[:,[0,2,1]]; me.from_pydata(Q.tolist(),[],F.tolist()); l=me.uv_layers.new(); u=np.asarray(uv)[F.reshape(-1)].copy(); u[:,1]=1-u[:,1]; l.data.foreach_set('uv',u.reshape(-1)); o=bpy.data.objects.new('x',me); sc.collection.objects.link(o)
        for p in me.polygons: p.use_smooth=False
        if mt in mats and dx==0: me.materials.append(mats[mt])
add(D[which if which!='size' else 'walk'])
if which=='size': add(D['iron'],16)
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x,sc.render.resolution_y=1000,720; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.58,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(math.radians(48),0,math.radians(50)); sc.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.lens=55; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
az,el,d=(-55,38,40) if which!='size' else (-90,40,52); t=mathutils.Vector((8 if which=='size' else 0,0,2)); a,e=math.radians(az),math.radians(el); co.location=t+d*(1.3 if which=='broken' else 1)*mathutils.Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{S}/tex/g_{which}.png'; bpy.ops.render.render(write_still=True)
