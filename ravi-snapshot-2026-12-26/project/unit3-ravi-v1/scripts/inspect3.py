import bpy
sc=bpy.context.scene
print('NCURVES',sum(len(a.fcurves) for a in bpy.data.actions))
names=['B022 | Label galleon','B022 | Label yacht','B022 | Label runabout','Caption | canoe','Caption | kayak','Word | coracle','Word | speedboat','B017 | Era ticket','Ordinal | canoe plaque','B021 | Galleon pair','B021 | Shelf canoe.001','B017 | Era ticket.001','Era | concertina.001','B022 | Boat galleon.002','B028 | Boat canoe','B034 | houseboat']
for n in names:
    o=bpy.data.objects[n]
    print('OBJ',n,'par',o.parent.name if o.parent else None,'props',[k for k in o.keys()],'lesson',o.get('lesson'))
    for x in [o,*o.children_recursive]:
        if x.animation_data and x.animation_data.action:
            for c in x.animation_data.action.fcurves:
                if c.data_path in('location','scale','hide_render','color','hide_viewport') and c.array_index in (0,2) :
                    ks=[(round(k.co.x),round(k.co.y,3)) for k in c.keyframe_points]
                    print('   ',x.name if x is not o else '.',c.data_path,c.array_index,ks[:14], '...' if len(ks)>14 else '')
