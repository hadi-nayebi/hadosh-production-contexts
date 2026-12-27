import bpy,json,re
sc=bpy.context.scene
boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat carrack trireme cutter'.split()
def fc_info(o):
    ad=o.animation_data
    if not ad or not ad.action: return {}
    d={}
    for fc in ad.action.fcurves:
        ks=[(round(k.co.x,1),round(k.co.y,3),k.interpolation) for k in fc.keyframe_points]
        d[f"{fc.data_path}[{fc.array_index}]"]=[len(ks), [k for k in ks if 500<=k[0]<=740]]
    return d
for n in ['Memory 02 • speed','Memory 02 • speed / acetate','Print example runabout','Print example yacht','Print example galleon','Print example cutter','Print example speedboat']:
    o=bpy.data.objects.get(n)
    if o: print('##',n,o.type,o.location[:],o.dimensions[:], {k:v for k,v in fc_info(o).items() if 'color[3]' in k or 'scale' in k}, dict(o.items()) if o.keys() else '')
# all objects with a boat name
cat={}
for o in bpy.data.objects:
    m=re.match(r'(.+?) \| (\w+)$',o.name)
    if m and m.group(2) in boats: cat.setdefault(m.group(1),0); cat[m.group(1)]+=1
print('CATS',cat)
for n in ['Head | kayak','Shaft | kayak','Pin | kayak','Nucleus | kayak','Distant | hearth']:
    o=bpy.data.objects[n]
    print('##',n,o.type,'parent',o.parent, 'mat',[s.material.name for s in o.material_slots if s.material], dict(o.items()) if o.keys() else '')
    for k,v in fc_info(o).items(): print('   ',k,v)
print('drivers kayak head', [ (d.data_path,d.driver.expression) for d in (bpy.data.objects['Head | kayak'].animation_data.drivers if bpy.data.objects['Head | kayak'].animation_data else [])])
