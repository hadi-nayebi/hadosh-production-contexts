import bpy
for on in ['SIZE | enamel','EARLIER | enamel','RECENT | enamel']:
 o=bpy.data.objects[on]
 print('SLOT',on,'data',o.data.name,'data_users',o.data.users,'slots',[(s.link,s.material.name if s.material else None) for s in o.material_slots],'mesh_mats',[m.name if m else None for m in o.data.materials])
