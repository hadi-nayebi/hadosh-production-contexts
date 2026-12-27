import bpy
sc=bpy.context.scene; sc.frame_set(400)
vl={o.name for o in bpy.context.view_layer.objects}
for n in ['Leader | galleon','Tether.A | Leader | galleon','B022 | Pin galleon.002']:
    o=bpy.data.objects[n]
    print('PROBE',n,'in view layer',n in vl,'collections',[c.name for c in o.users_collection],
          'hide_render',o.hide_render,'hide_viewport',o.hide_viewport)
for c in bpy.data.collections:
    if 'arrow' in c.name.lower() or 'leader' in c.name.lower() or 'kit' in c.name.lower():
        print('PROBE coll',c.name,'objects',len(c.objects),'hide_render',c.hide_render,'in scene',c.name in [x.name for x in sc.collection.children_recursive])
