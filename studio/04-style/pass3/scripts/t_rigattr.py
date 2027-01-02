import sys, bpy, numpy as np
sys.path.insert(0,'/home/claude/q4/wt/studio/04-style/environment/scripts')
import env_paint as EP
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.render.resolution_x=64; sc.render.resolution_y=64
bpy.ops.mesh.primitive_plane_add(size=2); ob=bpy.context.object
m=bpy.data.materials.new('t'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_type='VIEW_LAYER'; at.attribute_name='p3_lit'
em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(at.outputs['Vector'], em.inputs['Color'])
o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface']); ob.data.materials.append(m)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=2; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=(0,0,2); sc.camera=co
sc.view_settings.view_transform='Standard'
sc['p3_lit']=(0.2,0.5,0.8)
sc.render.filepath='/tmp/p3attr.png'; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load('/tmp/p3attr.png'); px=np.array(im.pixels[:]).reshape(64,64,4); print('PIX', px[32,32])
