import bpy,json
for on in ['SIZE | enamel','EARLIER | enamel','RECENT | enamel','SPEED | enamel']:
 o=bpy.data.objects[on]; s=o.material_slots[0]; m=s.material
 ad=m.node_tree.animation_data if m.node_tree else None
 print('MATKEY',on,m.name,'link',s.link,'users',m.users,'action',ad.action.name if ad and ad.action else None,
       'curves',[(c.data_path,c.array_index,len(c.keyframe_points),[round(k.co.y,4) for k in c.keyframe_points[:5]]) for c in ad.action.fcurves] if ad and ad.action else [])
