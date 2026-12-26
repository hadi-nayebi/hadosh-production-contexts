import bpy, collections
ids=[]
for coll in (bpy.data.objects,bpy.data.materials,bpy.data.worlds,bpy.data.cameras,bpy.data.lights,bpy.data.node_groups,bpy.data.meshes,bpy.data.shape_keys):
    for idb in coll:
        ad=getattr(idb,'animation_data',None)
        if ad and ad.action: ids.append((type(idb).__name__,idb.name,ad.action))
        if getattr(idb,'node_tree',None) and idb.node_tree.animation_data and idb.node_tree.animation_data.action:
            ids.append(('NT',idb.name,idb.node_tree.animation_data.action))
print('animated ids',len(ids))
wins={'pre1480_1560':(1440,1561),'hold1561_1647':(1561,1647),'bend1647_1700':(1647,1700),'post1700_1724':(1700,1724),'mid1724_1856':(1724,1856),'str1856_1988':(1856,1988),'2800_2845':(2800,2845)}
for wn,(a,b) in wins.items():
    c=collections.Counter()
    for t,n,act in ids:
        mv=False
        for fc in act.fcurves:
            v0=fc.evaluate(a)
            for f in range(a+1,b+1):
                if abs(fc.evaluate(f)-v0)>1e-6: mv=True;break
            if mv: break
        if mv: c[t+':'+n.split(' ')[0].split('|')[0].strip()+('|'+n.split('|')[1].split()[0] if 0 else '')]+=1
    print(wn, dict(c))
