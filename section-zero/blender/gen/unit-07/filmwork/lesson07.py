"""Evaluate the rendered house-map lesson against the numeric table and audio clock.

Pass this file to Blender with -P after opening the generated picture.
Writes checks/lesson.json by default. An optional -- output.json selects a different path.
"""
import bpy, hashlib, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene
assets = Path(bpy.data.filepath).parent
audio = assets.parent.parent / 'audio-work'
source = assets / 'spec/homes.json'
source_data = source.read_bytes()
table = json.loads(source_data)
cues = json.loads((audio/'cues07.json').read_text())
assert scene['unit_revision']=='R4' and scene.render.fps==cues['fps']==30
strip, = scene.sequence_editor.sequences
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==cues['sha256']
rows = table['rows']
fields = ('m2', 'years', 'materials_usd_per_m2')
assert len(rows)==12
assert [[rows[i][k] for k in fields] for i in (0,2)]==[[48,75,240],[48,75,680]]
assert [rows[i]['material'] for i in (0,2)]==['wood','stone']
means = [sum(row[key] for row in rows)/len(rows) for key in fields]
expect = [Vector([(r[key]-avg)*unit for key,avg,unit in zip(fields,means,table['scale'])]) for r in rows]
assert all(u>0 for u in table['scale'])
# If one price implied a specific material, the narration about directions
# would have no counterexample. Require the examples on the rendered map.
shared=[(i,j) for i,r in enumerate(rows) for j in range(i)
        if r[fields[2]]==rows[j][fields[2]] and r['material']!=rows[j]['material']]
assert {rows[i][fields[2]] for i,j in shared}=={460,680}
camera, objects = scene.camera, scene.objects
def visible(name,alpha=.2):
    o = objects[name]
    assert not (o.hide_render or o.hide_viewport) and o.color[3]>=alpha, (scene.frame_current, name, o.color[3])
    return o
def xy(world):
    q=world_to_camera_view(scene,camera,world)
    assert q.z>0
    return Vector((1280*q.x, 720*(1-q.y)))
def label(name,text):
    o=visible('Type | '+name,.45)
    assert o.data.body==text,(o.data.body,text)
    box=[xy(o.matrix_world@Vector(v)) for v in o.bound_box]
    assert all(6<x<1274 and 6<y<714 for x,y in box), (scene.frame_current,name,box)
    return sum(box,Vector((0,0)))/len(box)
def when(key,word):
    cue=next(c for c in cues['beats'] if c['id']==key)
    return next(w['frame'] for w in cue['words'] if w['word'].lower().strip('.,?')==word)
def apex(o):
    # The true end of the rendered cone, averaged around its narrow rim.
    ring=[v.co for v in o.data.vertices if abs(v.co.z)<1.e-6]
    assert ring and len(ring)<len(o.data.vertices)
    return sum(ring,Vector())/len(ring)
heads=[objects[f'House {i:02} • head'] for i in range(12)]
tips=[apex(o) for o in heads]
for i in range(12):
    tip=objects[f'Tip | Home {i:02}']
    assert all(tip[k]==rows[i][k] for k in fields+('material',)), (i,'scene data differs from table')
scene.frame_set(1)
start=camera.matrix_world.copy()
plane=objects['Hub | house map'].matrix_world.copy()
inverse=plane.inverted()
initial=[xy(o.matrix_world@tip) for o,tip in zip(heads,tips)]
motion=xy_error=z_error=delta=0.
min_step=1.
separation=[]
prev=0.
lift=[]
# At every frame the visible tip must keep X and Y. All twelve estimates
# must move in proportion to the same ease, even on intermediate frames.
hold_until=when('B068.1','we')
flat_until=when('B068.1','square')
for f in range(1,1081):
    scene.frame_set(f)
    real=[visible(o.name).matrix_world@v for o,v in zip(heads,tips)]
    points=[inverse@v for v in real]
    xy_error=max(xy_error,max((p.xy-e.xy).length for p,e in zip(points,expect)))
    frac=points[0].z/expect[0].z
    z_error=max(z_error,max(abs(p.z-e.z*frac) for p,e in zip(points,expect)))
    min_step=min(min_step,frac-prev)
    prev=frac
    if .001<frac<.999:lift.append(f)
    if f<=hold_until:
        motion=max(motion,max((xy(p)-q).length for p,q in zip(real,initial)))
        delta=max(delta,max(abs(v-w) for a,b in zip(camera.matrix_world,start) for v,w in zip(a,b)))
    if f<=flat_until:assert abs(frac)<.00015,(f,frac)
    if 932<=f<=1060:assert abs(1-frac)<.00015,(f,frac)
    if 650<=f<=864 or 932<=f<=1060:
        projected=[xy(v)for v in real]
        assert all(10<x<1270 and 10<y<710 for x,y in projected), (f,projected)
        separation.append((f,(projected[2]-projected[0]).length))
print('Evaluated',xy_error,z_error,min_step,motion,delta,lift[:1],lift[-1:],separation[0],separation[-1],flush=True)
assert max(xy_error,z_error)<3.e-6 and min_step>-.0001
assert motion<.15 and delta<2.e-6
assert max(v for f,v in separation if f<855)<.1
assert min(v for f,v in separation if f>=932)>150
assert lift[0]<=when('B068.2','now')<lift[-1]
assert abs(lift[-1]-when('B068.2','separate'))<22
observed={}
for key,word,offset,tag,body in [
 ('B066','area',0,'Area','FLOOR AREA'),('B066','age',10,'Age','AGE'),
 ('B067','seventy-five',12,'reading 0','75 years'),('B067','forty-eight',9,'reading 1','48 m²'),
 ('B068','wood',3,'Material in 0','timber cabin'),('B068','stone',7,'Material in 2','stone cottage'),
 ('B068.1','estimated',5,'Third number','ESTIMATED MATERIAL COST  ($/m²)')]:
    f=when(key,word)+offset
    scene.frame_set(f)
    center=label(tag,body)
    observed[body]=[f,*[round(x,1)for x in center]]
scene.frame_set(when('B067','same'))
for i in (0,2):visible(f'Home {i:02} | rim',.8)
for tag,body in [('reading 0','75 years'),('reading 1','48 m²'),('Area','FLOOR AREA'),('Age','AGE')]:label(tag,body)
scene.frame_set(when('B068.2','colors')+8)
colors={}
for i,row in enumerate(rows):
    name=row['material']
    col=tuple(round(float(v),3) for v in visible(heads[i].name,.7).color[:3])
    assert colors.setdefault(name,col)==col
    label('key '+name,name)
assert len(set(colors.values()))==3
scene.frame_set(when('B068.2','height')+4)
q=[xy(o.matrix_world@v)for o,v in zip(heads,tips)]
assert q[2].y<q[0].y-130
for i in (0,2):
    name=rows[i]['material']
    amount='$'+str(rows[i][fields[2]])
    pos=label('estimate '+name,amount)
    assert (pos-q[i]).length<130 and (pos-q[2-i]).length>150
    observed[amount]=[scene.frame_current,*[round(v,1) for v in pos]]
    visible(f'Cost displacement Home {i:02}',.4)
diameter=min((p-q[j]).length for i,p in enumerate(q) for j in range(i))
assert diameter>15
examples=[]
for i,j in shared:
    pair=[inverse@(heads[k].matrix_world@tips[k]) for k in (i,j)]
    assert (pair[0].xy-pair[1].xy).length>.001 and abs(pair[0].z-pair[1].z)<2.e-6
    assert colors[rows[i]['material']]!=colors[rows[j]['material']]
    examples.append(dict(estimate=rows[i][fields[2]],homes=[rows[k]['home'] for k in (i,j)],
                         materials=[rows[k]['material'] for k in (i,j)],
                         measured_z=[v.z for v in pair]))
# At the spoken counterexample, a wood home and a stone home show the
# same estimate. No name from the previous shot may obscure either price.
prices=[(i,rows[i]['material'])for i in range(len(rows)) if rows[i][fields[2]]==680]
assert len(prices)==2
fonts=[o for o in objects if o.type=='FONT']
def bounds(o):
    pts=[xy(o.matrix_world@Vector(v)) for v in o.bound_box]
    return [min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts)]
def clearance(a,b):
    return max(a[0]-b[1],b[0]-a[1],a[2]-b[3],b[2]-a[3])
# Guard against a value appearing over a neighboring roof while the
# viewer reads the two measurements on the shared point.
scene.frame_set(when('B067','same'))
readouts=[bounds(visible('Type | reading '+str(i))) for i in range(2)]
icons=[bounds(visible(f'Home {i:02} | rim')) for i in range(12)]
roof_gap=min(clearance(a,b) for a in readouts for b in icons)
assert roof_gap>6, ('measurement overlaps drawing',roof_gap)
counter_frames=[]
price_gap=1280
for frame in range(when('B076','price')-15,when('B076','wood')):
    scene.frame_set(frame)
    names={o.name:bounds(o) for o in fonts if not o.hide_render and o.color[3]>=.25}
    pair=[n for n in names if n.startswith('Type | same estimate ')]
    if len(pair)==2:counter_frames.append(frame)
    for n in pair:
        for other in names.keys()-{n}:
            gap=clearance(names[n],names[other])
            assert gap>5,(frame,n,other,'price label collision',gap)
            price_gap=min(price_gap,gap)
assert len(counter_frames)>=48
scene.frame_set(when('B076','house'))
for i,name in prices:
    price=label('same estimate '+name,'$680/m²')
    caption=label('priced '+name,name)
    rim=visible(f'Same price | Home {i:02} | rim',.7)
    assert rim.data==objects[f'Home {i:02} | rim'].data
    left,right,top,bottom=bounds(rim)
    assert price.y+25<top<bottom<caption.y-25 and left<price.x<right and left<caption.x<right
    observed[name+' at $680/m²']=[scene.frame_current,*[round(v,1) for v in price]]
out=dict(counterexample_frames=[counter_frames[0],counter_frames[-1]],
         min_price_label_clearance_px=round(price_gap,2),
         measurement_clearance_px=round(roof_gap,2),camera_hold_test_through_frame=hold_until,
         frames_checked=[1,1080],equal_price_pairs=examples,house_count=len(rows),
         cone_positions=1080*len(rows),mean=means,
         example_units=fields,paired_values=[[r[k] for k in fields] for r in (rows[0],rows[2])],
         max_local_xy_error=xy_error,max_local_cost_error=z_error,smallest_fraction_step=min_step,
         max_pre_tilt_screen_shift_px=motion,max_pre_tilt_camera_matrix_change=delta,
         lift_frames=[lift[0],lift[-1]],pair_apart_px=round((q[2]-q[0]).length,2),
         min_endpoint_spacing_px_at_height=round(diameter,2),material_colors=colors,
         labels_frame_and_pixel_center=observed,audio_sha256=cues['sha256'],
         homes_sha256=hashlib.sha256(source_data).hexdigest())
assert source_data==source.read_bytes()
report=assets.parent.parent/'checks'/'lesson.json'
if '--' in sys.argv:
    report=Path(sys.argv[sys.argv.index('--')+1])
report.parent.mkdir(exist_ok=True,parents=True)
report.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('HOUSE MAP',json.dumps(out,ensure_ascii=False))
