import bpy, collections
sc=bpy.context.scene
print('RANGE',sc.frame_start,sc.frame_end,'markers',len(sc.timeline_markers),'seq',bool(sc.sequence_editor and len(sc.sequence_editor.sequences_all)))
grid=[o for o in bpy.data.objects if o.name.startswith('Origin grid')]
print('GRIDOBJ',len(grid))
users=collections.Counter()
for o in bpy.data.objects:
    if o.name.startswith('Origin grid'): continue
    ad=o.animation_data
    if ad and ad.action: users[o.name.split(' |')[0].split('.')[0]]+=1
    if ad and (ad.drivers or ad.nla_tracks): print('DRV/NLA',o.name,len(ad.drivers),len(ad.nla_tracks))
print('ANIMOBJ',dict(users))
other=[]
for coll in (bpy.data.materials,bpy.data.node_groups,bpy.data.worlds,bpy.data.cameras,bpy.data.lights,bpy.data.shape_keys,bpy.data.meshes,bpy.data.curves):
    for d in coll:
        ad=getattr(d,'animation_data',None)
        if ad and (ad.action or ad.drivers): other.append((type(d).__name__,d.name[:30],bool(ad.action),len(ad.drivers)))
if getattr(sc,'animation_data',None) and sc.animation_data: other.append(('scene',sc.animation_data.action and sc.animation_data.action.name))
print('OTHERANIM',len(other),other[:25])
print('ACTIONS',len(bpy.data.actions),'grid acts',sum(1 for a in bpy.data.actions if a.name.startswith('Origin grid')))
print('MARKERS',[(m.name,m.frame) for m in sc.timeline_markers][:40])
