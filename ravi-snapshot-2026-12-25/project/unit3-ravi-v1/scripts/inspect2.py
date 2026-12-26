import bpy
names=['Projection | canoe.002','Projection | kayak.002','Projection | canoe.003','Projection | kayak.003','Tag | EARLIER','Accent | yacht.002','Accent | galleon.001','Accent | runabout','Leader | galleon','Caption | galleon','Caption | yacht','Caption | runabout','Tag | CANOE']
for n in names:
    o=bpy.data.objects[n]; ad=o.animation_data
    print('OBJ',n,'parent',o.parent.name if o.parent else None,'loc',tuple(round(x,3) for x in o.location),'scale',tuple(round(x,3) for x in o.scale))
    if ad and ad.action:
        for c in ad.action.fcurves:
            ks=[(round(k.co.x,1),round(k.co.y,4),k.interpolation[:3],k.handle_left_type[:4],k.handle_right_type[:4]) for k in c.keyframe_points]
            sel=[k for k in ks if 1200<=k[0]<=1320 or 2380<=k[0]<=2520 or 190<=k[0]<=300 or k[0]<100] if len(ks)>12 else ks
            print('   ',c.data_path,c.array_index,sel)
    # materials anim?
    for ms in getattr(o,'material_slots',[]):
        m=ms.material
        if m and m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
            for c in m.node_tree.animation_data.action.fcurves:
                print('    MAT',m.name,c.data_path,[(round(k.co.x),round(k.co.y,3)) for k in c.keyframe_points if 2380<=k.co.x<=2520][:10])
