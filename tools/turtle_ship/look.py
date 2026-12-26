VIEWS={'game':(-50,42,82,8),'top':(-90.01,89,75,0),'head':(0,0,0,0),'wall':(0,0,0,0),'sail':(-62,14,40,13)}
def setup(glb,tex,clip='walk',frame=20,pc=(.02,.10,.75)):
    import os
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene
    for a in [o for o in bpy.data.objects if o.type=='ARMATURE']:
        act=next(x for x in bpy.data.actions if x.name.startswith(clip)); a.animation_data_create(); 
        for t in list(a.animation_data.nla_tracks): t.mute=True
        a.animation_data.action=act
        try: a.animation_data.action_slot=act.slots[0]
        except Exception as e: print('slot',e)
    sc.frame_set(frame)
    ms=sorted({s.material for o in bpy.data.objects if o.type=='MESH' for s in o.material_slots if s.material},key=lambda m:m.name)
    grp=bpy.data.node_groups.new('PLAYER COLOUR','ShaderNodeTree'); grp.interface.new_socket('Colour',in_out='OUTPUT',socket_type='NodeSocketColor'); r=grp.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value=(*pc,1); go=grp.nodes.new('NodeGroupOutput'); grp.links.new(r.outputs[0],go.inputs[0])
    for i,m in enumerate(ms):
        m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],o.inputs[0]); m.use_backface_culling=False
        def tx(f,cs):
            n=N('ShaderNodeTexImage'); n.name=n.label=f; im=bpy.data.images.load(os.path.abspath(f'{tex}{i}_{f}.png')); im.colorspace_settings.name=cs; n.image=im; return n
        c=tx('BaseColor','sRGB'); k=tx('Masks','Non-Color'); n=tx('Normals','Non-Color'); s=N('ShaderNodeSeparateColor'); L(k.outputs[0],s.inputs[0]); L(s.outputs[1],b.inputs['Roughness']); L(s.outputs[2],b.inputs['Metallic']); nm=N('ShaderNodeNormalMap'); L(n.outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal'])
        src=c.outputs[0]
        if os.path.exists(f'{tex}{i}_Details.png'):
            d=tx('Details','Non-Color'); sd=N('ShaderNodeSeparateColor'); L(d.outputs[0],sd.inputs[0]); p=N('ShaderNodeGroup'); p.node_tree=grp; x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; L(sd.outputs[0],x.inputs[0]); L(c.outputs[0],x.inputs[6]); L(p.outputs[0],x.inputs[7]); src=x.outputs[2]
        L(src,b.inputs['Base Color'])
    sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs[1].default_value=.8
    g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs[2].default_value=(0,-math.pi/2,0); mp.inputs[1].default_value=(.5,0,0); mp.inputs[3].default_value=(.5,.5,.5); rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.12,.17,.18,1); rp.color_ramp.elements[1].color=(.85,.95,1.1,1)
    nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0])
    l=bpy.data.lights.new('sun','SUN'); l.energy=3.4; l.angle=.05; lo=bpy.data.objects.new('sun',l); lo.rotation_euler=(math.radians(48),0,math.radians(50)); sc.collection.objects.link(lo)
