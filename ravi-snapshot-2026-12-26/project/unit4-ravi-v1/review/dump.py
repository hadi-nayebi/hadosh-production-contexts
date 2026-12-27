import bpy, json, sys
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene
res=dict(file=bpy.data.filepath, frame_start=sc.frame_start, frame_end=sc.frame_end,
 texts={o.name:o.data.body for o in bpy.data.objects if o.type=='FONT'},
 objects=sorted(o.name for o in bpy.data.objects),
 materials=sorted(m.name for m in bpy.data.materials))
# evaluated object scale/location at probe frames for relevant names
probes=[1,2,3,4,9,15,16,17,19,20,21,23,29,33,37,47,78,92,233,234,239,360,361,368,490,491,504,505,518,563,564,565,578,579,593,594,608,609,613,623,627,628,684,691,705,706,707,711,712,717,718,729,781,783,795,1062,1063,1067,1069,1075,1271,1272,1279,1280,1287,1293,1301,1320,1329,1337,1354,1363,1373,1374,1386,1390,1397,1402,1419,1425,1426,1437,1453,1454,1462,1471,1478,1479,1480,1490,1498,1501,1512,1515,1732,1746,1754,1767,1768,1769,1782,1783,1908]
keys=('Word |','Fine leader','Leader |','Coordinates','Ink |','B027','B035','B036','B037','B039','B040','B043','B044','B045','B046','B047','Shaft |','Arrowhead','Tag ','Fulcrum','Compass','Tether','register','Register','Highlight','Indicator','speed underline','Shared corner','Right angle','Corner','Home','Patrol','Trial','Lift','Plumb','caption','Caption','Photograph','viewfinder','Flash','flash','Shutter','shutter','Blade','blade','LANGUAGE','B007')
rel=[o for o in bpy.data.objects if any(k in o.name for k in keys)]
vals={}
for f in probes:
    sc.frame_set(f)
    vals[str(f)]={o.name:dict(scale=[round(v,6) for v in o.scale],loc=[round(v,6) for v in o.location],hide_render=bool(o.hide_render)) for o in rel}
res['probes']=vals
# material node colors at glow/flash frames
mats={}
for f in [1062,1063,1067,1069,1075,1337,1374,1402,1426,1454,1480]:
    sc.frame_set(f); d={}
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.name in ('Bounce','Glow','Body') and n.inputs:
                try:d[m.name+'|'+n.name]=[round(v,6) for v in n.inputs[0].default_value]
                except Exception:pass
    mats[str(f)]=d
res['material_colors']=mats
# all fcurve key lists signature counts
curves=[]
def owners():
    for o in bpy.data.objects:yield 'object',o.name,o
    for m in bpy.data.materials:
        yield 'material',m.name,m
        if m.node_tree:yield 'material_nodes',m.name,m.node_tree
    for s in bpy.data.scenes:
        yield 'scene',s.name,s
        if s.node_tree:yield 'compositor',s.name,s.node_tree
for kind,name,idb in owners():
    ad=getattr(idb,'animation_data',None)
    if not ad or not ad.action:continue
    for fc in ad.action.fcurves:
        curves.append([kind,name,fc.data_path,fc.array_index,[[round(k.co.x,3),round(k.co.y,6)] for k in fc.keyframe_points]])
res['curves']=curves
json.dump(res,open(out,'w'))
print(out,len(res['texts']),len(curves),len(rel))
