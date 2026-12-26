import bpy, json
P='/home/hatch/workspace/projects/section-zero-blender/'
out={}
def info(o):
    if o is None: return None
    ad=o.animation_data
    fcs={}
    if ad and ad.action:
        for c in ad.action.fcurves:
            ks=[k.co[0] for k in c.keyframe_points]
            fcs[f'{c.data_path}[{c.array_index}]']=(len(ks),ks[0],ks[-1],[round(k.co[1],4) for k in c.keyframe_points][:3]) if ks else 0
    return dict(type=o.type,parent=o.parent.name if o.parent else None,ptype=o.parent_type,children=[c.name for c in o.children][:12],
        loc=[round(v,4) for v in o.location],rot=[round(v,4) for v in o.rotation_euler],scale=[round(v,4) for v in o.scale],
        dloc=[round(v,4) for v in o.delta_location],cons=[(c.type,getattr(c,'target',None) and c.target.name) for c in o.constraints],fcurves=fcs,
        dims=[round(v,4) for v in o.dimensions], mesh=(o.data.name,len(o.data.vertices)) if o.type=='MESH' else None)
bpy.ops.wm.open_mainfile(filepath=P+'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v8.blend')
O=bpy.data.objects
d={}
for n in ('B035 | Tether','Word | speedboat','Map pin | speedboat','Word | houseboat','Map pin | houseboat'):
    d[n]=info(O.get(n))
for o in O:
    if o.name.startswith('Leader thread') or (o.parent and o.parent.name=='B035 | Tether') or o.name.startswith('03.04'):
        d[o.name]=info(o)
t=O['B035 | Tether']; d['tether_parent_chain']=[]
a=t.parent
while a: d['tether_parent_chain'].append(a.name); a=a.parent
out['u3']=d
bpy.ops.wm.open_mainfile(filepath=P+'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v7.blend')
O=bpy.data.objects; d={}
th=O['Function | Patrol']; d['Function | Patrol']=info(th)
for c in th.children: d[c.name]=info(c)
for n in ('B043 | Patrol course','Map pin | cutter','Word | speedboat','B040','B037 | Suspended XY','Grid • size and history'):
    d[n]=info(O.get(n))
b=O['B040']
for c in b.children: d['B040>'+c.name]=info(c)
d['camera']=info(bpy.context.scene.camera)
# fan lift: who are the shaft parents
for o in O:
    if o.name.startswith('Shaft | ') and o.name.endswith('cutter'): d[o.name]=info(o); p=o.parent; d['shaftchain']=[]; 
    if o.name.startswith('Shaft | cutter'): pass
sh=[o for o in O if o.name.startswith('Shaft | ')]
d['shafts']=[(o.name,o.parent.name if o.parent else None) for o in sh][:5]
if sh:
    a=sh[0].parent; ch=[]
    while a: ch.append((a.name,list(a.animation_data.action.fcurves.keys()) if False else None)); a=a.parent
    d['shaft_chain']=[c[0] for c in ch]
    for n in d['shaft_chain']: d['chain:'+n]=info(O[n])
s=O['B037 | Suspended XY']; a=s.parent; ch=[]
while a: ch.append(a.name); a=a.parent
d['susp_chain']=ch
out['u4']=d
print('PROBE2'+json.dumps(out,default=str))
