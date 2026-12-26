import bpy,re
sc=bpy.context.scene
boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat carrack trireme cutter'.split()
cat={}
for o in bpy.data.objects:
    m=re.match(r'(.+?) \| (\w+)$',o.name)
    if m and m.group(2) in boats: cat.setdefault(m.group(1),[]).append(o.type)
print('CATS',{k:(len(v),v[0]) for k,v in cat.items()})
def summ(o):
    ad=o.animation_data; out=[]
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path not in ('color','scale','location'): continue
            xs=[k.co.x for k in fc.keyframe_points]
            inw=[k for k in fc.keyframe_points if 530<=k.co.x<=715]
            out.append(f"{fc.data_path}[{fc.array_index}] n={len(xs)} range={xs[0] if xs else None}-{xs[-1] if xs else None} inwin={len(inw)}")
    return out
for n in ['Head | kayak','Shaft | kayak','Pin | kayak','Nucleus | kayak','Distant | hearth','Distant | hearth | heart','Print example runabout','Print example cutter']:
    o=bpy.data.objects.get(n)
    if not o: print('missing',n); continue
    print('##',n,o.type,dict(o.items()) if o.keys() else '')
    for s in summ(o): print('   ',s)
    vals=[]
    for f in (520,537,538,556,640,679,706,707,720):
        sc.frame_set(f); vals.append((f,round(o.color[3],3),round(o.matrix_world.to_scale().x,4)))
    print('   eval',vals)
for o in bpy.data.objects:
    if o.name.startswith('Print example') or o.name.startswith('Print accent'): print('PE',o.name)
