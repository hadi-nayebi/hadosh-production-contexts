import bpy, sys, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import asset_place
sc = bpy.context.scene
asset_place.link_static_set(sc, '/home/hatch/workspace/projects/section-zero-blender/kit/workshop_set.blend', 'Workshop set')
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
r = [(i.parent.original.name, i.random_id, i.persistent_id[:]) for i in dg.object_instances if i.is_instance and i.object.original.name == 'B007 | LANGUAGE MODELS']
print('SIGNONLY', r)
print('INST', [(o.name, o.instance_type, o.instance_collection and o.instance_collection.name, [c.name for c in o.users_collection]) for o in bpy.data.objects if o.instance_collection])
