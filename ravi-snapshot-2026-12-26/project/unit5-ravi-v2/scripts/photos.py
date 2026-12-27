import bpy
for i in bpy.data.images: print('IMG',i.name,'|',i.filepath,'|',tuple(i.size),'packed' if i.packed_file else '')
for o in bpy.data.objects:
    if o.name.startswith(('Memory','Print')) and o.type=='MESH':
        imgs=set()
        for s in o.material_slots:
            m=s.material
            if m and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and n.image: imgs.add((m.name,n.name,n.image.name))
        fr=[]
        ad=o.animation_data
        if ad and ad.action:
            ks=[k.co[0] for fc in ad.action.fcurves for k in fc.keyframe_points]
            fr=[min(ks),max(ks)]
        print('OBJ',o.name,fr,imgs, o.get('image'), list(o.keys())[:8])
