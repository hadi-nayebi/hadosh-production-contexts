"""Check speech cues, the plotted dwelling words and all twelve original material associations.

Open Picture-07-GEN.blend with Blender and run -P lesson07.py.
An optional -- output.json redirects checks/lesson.json.
"""
import bpy
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
from mathutils import Vector as V

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
from balance07 import (Ray, average, camera, frame, loc, measured_table, objects,
                       projected as xy, read, scene, spec, visible, write_report)

from persistent07 import verify as verify_persistent

source = spec/'homes.json'
source_data = source.read_bytes()
audio = P.parent/'audio-work'
cues = json.loads((audio/'cues07.json').read_text())
assert scene.get('unit_revision') == 'R8-candidate' and scene.render.fps == cues['fps'] == 30
assert scene.frame_end == cues['frames'] == read('revision')['frames']
strip, = scene.sequence_editor.sequences
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest() == cues['sha256']
assert hashlib.sha256((audio/'Unit-07.wav').read_bytes()).hexdigest() == cues['sha256']
assert {b['id']:b['start_frame'] for b in cues['beats']} == {m.name:m.frame for m in scene.timeline_markers}

table, means, expect, inverse = measured_table()
rows, fields = table['rows'], table['axes']
index = {r['word']:i for i,r in enumerate(rows)}
low,high = index['high-rise'],index['cabin']
assert [rows[i]['wood'] for i in (low,high)] == [1,9]
assert [r['word'] for r in rows] == [r['word'] for r in read('entrance')['next_entrance']['homes']]
assert rows[index['cave']]['era'] == 0 and rows[index['high-rise']]['era'] == 10
assert rows[index['hut']]['size'] < means[1] < rows[index['mansion']]['size']
rays = [Ray(f'House {i:02}') for i in range(12)]
for i,(ray,r) in enumerate(zip(rays,rows)):
    tip = objects[f'Tip | Home {i:02}']
    assert ray.head.parent == tip and all(tip[k]==v for k,v in r.items()), (i,r)
    for stroke in ('rim','line','detail','gold'):
        part = objects[f'Home {i:02} | {stroke}']
        assert part.parent.parent == tip and part['headword'] == r['word'] and part['stroke'] == stroke
        assert part.type=='CURVE' and part.data.splines, (r,stroke)


def when(key,word):
    cue = next(c for c in cues['beats'] if c['id']==key)
    return next(w['frame'] for w in cue['words'] if w['word'].lower().strip('.,?')==word)


def bounds(o):
    pts = [xy(o.matrix_world @ V(v)) for v in o.bound_box]
    return [min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts)]


def clearance(a,b):
    return max(a[0]-b[1], b[0]-a[1], a[2]-b[3], b[2]-a[3])


observed = {}
def label(tag,body,alpha=.45):
    o = visible('Type | '+tag,alpha)
    assert o.data.body.split() == body.split(), (scene.frame_current,tag,o.data.body,body)
    left,right,top,bottom = bounds(o)
    assert 6<left<right<1274 and 6<top<bottom<714, (scene.frame_current,tag,bounds(o))
    center = V(((left+right)/2,(top+bottom)/2))
    observed.setdefault(tag, [scene.frame_current,round(center.x,1),round(center.y,1),body])
    return center


def guide(name,start,end,alpha=.3):
    """The linked dashed line must actually consume the endpoints we measured."""
    obj = visible(name,alpha)
    mod = obj.modifiers['Screen dash']
    assert mod.node_group.library and mod.show_render and mod.show_viewport
    inputs = {k.name:mod.get(k.identifier) for k in mod.node_group.interface.items_tree if k.in_out=='INPUT'}
    assert inputs['Start']==objects[start] and inputs['End']==objects[end] and inputs['Camera']==camera
    assert inputs['Radius']>0 and inputs['Trim']==0


def check_rule(i,axis):
    root,end = f'Rule read {i} start',f'Rule read {i} end'
    guide(f'Read read {i}',root,end)
    p = inverse @ rays[i].tip()
    assert (loc(root)-rays[i].tip()).length<2e-6
    p[axis] = 0.
    assert ((inverse @ loc(end))-p).length<2e-6,(scene.frame_current,i,p,inverse @ loc(end))
    visible(f'Seat read {i}',.35)


# Follow the words in the original map. A label must appear over its own
# drawing, on the spoken word, not on an inserted distant-origin miniature.
cue_frames = {beat['id']:beat['start_frame'] for beat in cues['beats']}
def listen(key,word,tag,body,limit=12):
    at=when(key,word)
    for f in range(at,at+limit+1):
        scene.frame_set(f)
        o=objects['Type | '+tag]
        if not o.hide_render and o.color[3]>.45:
            label(tag,body)
            return
    raise AssertionError((key,word,at,tag,'missing speech accent'))

for word in ('cabin','cottage','mansion'):
    listen('B066',word,'word '+word,word)
listen('B066.1','cave','word cave','cave')
listen('B067','size','Size','SIZE')
listen('B067.2','era','Era','ERA')
listen('B067.1','cave','word cave','cave')
listen('B067.1','high-rise','word high-rise','high-rise')
listen('B068.2','wood','Third axis','WOOD')
for key in ('cabin','high-rise'):
    score = rows[index[key]]['wood']
    listen('B068.3',key,'word '+key,key,18)
    number='nine' if score==9 else 'one'
    listen('B068.3',number,'score '+key,str(score),12)
    listen('B068.3',number,'reading '+key,key+' '+str(score),12)
# At the same time the viewer can compare all twelve labels in context.
fonts=[o for o in objects if o.type=='FONT']
def card(i):
    word=rows[i]['word']
    caption = label('word '+word,word,.65)
    left,right,top,bottom = bounds(visible(f'Home {i:02} | rim',.15))
    assert left<caption.x<right and bottom+7<caption.y<bottom+40,(i,word,caption,left,right,bottom)
    return bounds(objects['Type | word '+word])

scene.frame_set(round(17.02*30)+1)
labels = [card(i) for i in range(12)]
assert min(clearance(a,b) for a,b in itertools.combinations(labels,2)) > 6
assert label('cue smaller','small').y > label('cue larger','large').y + 400
check_rule(index['hut'],0)
check_rule(index['mansion'],0)
scene.frame_set(round(24.69*30)+1)
assert label('cue earlier','long ago').x+550 < label('cue later','today').x
check_rule(index['cave'],1)
check_rule(index['high-rise'],1)
scene.frame_set(when('B068','cabin'))
assert label('Era','ERA').x > 1100 and label('Size','SIZE').y < 75
visible(f'Home {high:02} | rim',.65)
# The material scale must correspond to real, centered cone heights.
scene.frame_set(read('fans')['measure_at'])
for tag,body in [('Era','ERA'),('Size','SIZE'),('Third axis','WOOD')]:
    label(tag,body,.7)
origin = loc('Hub | house map')
for sign in (-1,1):
    guide('Wood stem '+str(sign),'Hub | house map','Wood axis '+str(sign),.65)
levels = []
for score in range(11):
    tick = visible('Level '+str(score),.5)
    points = [tick.matrix_world @ p.co.xyz for p in tick.data.splines[0].points]
    assert len(points)==2 and (points[1]-points[0]).length>.001
    center = average(points)
    target = V((0.,0.,(score-means[2])*table['scale'][2]))
    assert ((inverse @ center)-target).length < 2e-6
    levels.append(xy(center))
    if score in (0,10):
        assert (center-loc('Wood axis '+str(-1 if score==0 else 1))).length < 2e-6
    if score%5 == 0:
        assert (label('level '+str(score),str(score))-xy(center)).length < 50
assert all(a.y>b.y+12 for a,b in zip(levels,levels[1:]))
endpoints = [xy(ray.tip()) for ray in rays]
for i,r in enumerate(rows):
    fixed = f'Footprint | Home {i:02}'
    guide(f'Wood displacement Home {i:02}',fixed,f'Tip | Home {i:02}',.18)
    assert ((inverse @ loc(fixed))-V((*expect[i].xy,0.))).length<2e-6
    w = r['word']
    caption = label('word '+w,w,.48)
    score = label('score '+w,str(r['wood']),.42)
    assert (score-caption).length<165,(w,'score far from word',score,caption)
    rim=bounds(objects[f'Home {i:02} | rim'])
    assert rim[0]<caption.x<rim[1] and rim[3]<caption.y<rim[3]+54,(w,'caption misplaced',caption,rim)
    if i in (low,high):
        center = label('reading '+w,w+' '+str(r['wood']),.5)
        assert (center-endpoints[i]).length < 165,(w,center,endpoints[i])
        lift_px=xy(loc(fixed)).y-endpoints[i].y
        assert (lift_px>25 if i==high else lift_px< -25),(i,lift_px)
spacing = min((p-q).length for p,q in itertools.combinations(endpoints,2))
assert spacing>=read('fans')['bounds']['min_gap']
# The material association scores regroup every original dwelling. Validate
# screen presence and real geometry independently of the voice markers.
trace=verify_persistent()
links = read('map')['word_links']
assert links=={'wood':'cabin','stone':'castle','brick':'townhouse'}
assert 'B071.1' in cue_frames and cue_frames['B070']<cue_frames['B076']<cue_frames['B071']
pair_names={}
for word in ('cabin','hut'):
    listen('B076',word,'word '+word,word,15)
    tags=[o for o in fonts if o.data.body==word and o.name not in ('Type | word '+word,'Type | cabin question')]
    for f in range(when('B076',word),when('B076',word)+16):
        scene.frame_set(f)
        live=[o for o in tags if not o.hide_render and o.color[3]>.45]
        if not live:
            continue
        assert len(live)==1,(word,f,live)
        tag=live[0].name.removeprefix('Type | ')
        center=label(tag,word,.45)
        point=xy(rays[index[word]].tip())
        assert (center-point).length<145,(word,f,center,point)
        pair_names[word]=tag
        break
    assert word in pair_names,(word,'no near-tip cue')
def read_material(key):
    tag='local '+key
    text=objects['Type | '+tag].data.body
    assert text.lower()==key,(key,text)
    return tag,text
for key in ('stone','brick'):
    listen('B070',key,*read_material(key),24)
listen('B076','wood',*read_material('wood'),12)
material_readings=[]; together=[]
for f in range(cue_frames['B070'],cue_frames['B071']+1):
    scene.frame_set(f)
    def lit(tag):
        o=objects['Type | '+tag]
        return not o.hide_render and o.color[3]>=.45
    if all(lit('local '+k) for k in links):
        material_readings.append(f)
    if all(lit(tag) for tag in pair_names.values()):
        together.append(f)
assert len(material_readings)>=90 and material_readings[-1]>=when('B076','way'),material_readings
assert len(together)>=30 and together[-1]>=when('B076','wood'), together
assert max(abs(b-a)for a,b in zip(material_readings,material_readings[1:]))==1
# The camera pulls back on the wood center. Once the corresponding
# small steps appear, their labels must be readable in the larger map.
step_frames={}
for key in links:
    start=when('B071','wood') if key=='wood' else when('B071.1',key)
    stop=start+1
    for f in range(start,stop+1):
        scene.frame_set(f)
        active=[o for o in fonts if o.data.body==key and o.color[3]>.45 and not o.hide_render]
        if active:
            assert len(active)==1 and active[0].name=='Type | step '+key,(key,f,active)
            label('step '+key,key)
            step_frames[key]=f
            break
    assert key in step_frames,(key,start,'missing copy label')
    for part in ('head','shaft'):
        obj=objects['Local • '+key+' • '+part]
        assert not obj.hide_render and obj.color[3]>.30,(key,f,part,'missing step on spoken material')
art_gap=trace['screen_metrics']['text_art_gap'][0]
text_gap=trace['screen_metrics']['text_gap'][0]


# Inspect all twelve actual cone centers at every frame from the inherited
# landing until the material regrouping. No masked crossing is permitted.
scene.frame_set(1)
start = camera.matrix_world.copy()
initial = [xy(ray.tip()) for ray in rays]
last = cue_frames['B070']-1
hold_until = math.floor(frame(15.26))
flat_until = math.floor(frame(22.87))
settled = math.ceil(frame(25.26))
assert cue_frames['B068.1']<=hold_until<cue_frames['B068.2']
assert cue_frames['B068.2']<flat_until<settled<last
assert abs(when('B068.3','cabin')-settled)<40
motion = xy_error = z_error = matrix_error = prev = mean_error = 0.
min_step = 1.
lift, separation, reading_frames = [], [], []
score_gap = plot_gap = tick_gap = 1280.
art = [o for o in objects if o.type=='CURVE' and o.name.startswith('Home ') and 'headword' in o]
assert len(art)==48
# Throughout the flat reading the camera is stationary. Use the exact
# projection matrix to test all twelve multi-stroke drawings efficiently.
projection = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720) @ start.inverted()
def flat_bounds(obj):
    m = projection @ obj.matrix_world
    corners = [m @ V((*v,1.)) for v in obj.bound_box]
    assert min(v.w for v in corners)>0
    x = [(v.x/v.w+1)*640 for v in corners]
    y = [(1-v.y/v.w)*360 for v in corners]
    return min(x),max(x),min(y),max(y)

for f in range(1,last+1):
    scene.frame_set(f)
    real = [ray.tip() for ray in rays]
    points = [inverse@v for v in real]
    mean_error = max(mean_error,(average(real)-origin).length)
    xy_error = max(xy_error,max((p.xy-e.xy).length for p,e in zip(points,expect)))
    frac = points[high].z/expect[high].z
    z_error = max(z_error,max(abs(p.z-e.z*frac) for p,e in zip(points,expect)))
    min_step = min(min_step,frac-prev)
    prev = frac
    if .001 < frac < .999:
        lift.append(f)
    if f <= flat_until:
        assert abs(frac)<.00015,(f,frac)
    if f >= settled:
        assert abs(1-frac)<.00015,(f,frac)
    projected = [xy(v) for v in real]
    if f <= hold_until:
        motion = max(motion,max((p-q).length for p,q in zip(projected,initial)))
        matrix_error = max(matrix_error,max(abs(u-v) for a,b in zip(camera.matrix_world,start) for u,v in zip(a,b)))
    if f <= hold_until:
        names = [(o.name,flat_bounds(o)) for o in fonts if not o.hide_render and o.color[3]>.25]
        icons = [(o.name,flat_bounds(o)) for o in art if not o.hide_render and o.color[3]>.1]
        for n,a in names:
            for k,b in icons:
                gap = clearance(a,b)
                assert gap>6,(f,n,k,'word overlaps artwork',gap)
                plot_gap = min(plot_gap,gap)
    for ray in rays:
        visible(ray.head.name,.15)
        visible(ray.shaft.name,.15)
    assert all(10<x<1270 and 10<y<710 for x,y in projected),(f,projected)
    separation.append((f,(projected[low]-projected[high]).length))
    if cue_frames['B067.1'] <= f <= last-7:
        for axis in ('Size','Era'):
            visible('Type | '+axis,.5)
    if f == flat_until:
        # This oblique camera is fixed through the comparison.
        projection = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720) @ camera.matrix_world.inverted()
    if flat_until <= f:
        # The 5 on the right of this scale obscured an arrowhead in an
        # earlier cut. Test the full bounds, including the cone rims.
        arrow_boxes = [flat_bounds(ray.head) for ray in rays]
        for j in (0,5,10):
            tag = objects['Type | level '+str(j)]
            if tag.hide_render or tag.color[3]<.25:
                continue
            box = flat_bounds(tag)
            gap = min(clearance(box,other) for other in arrow_boxes)
            tick_gap=min(gap,tick_gap)
            assert gap>6,(f,tag.name,'numeral touches a cone',gap)
        names = {o.name:bounds(o) for o in fonts if not o.hide_render and o.color[3]>=.25}
        for tag in [n for n in names if n.startswith('Type | score ')]:
            for other in names.keys()-{tag}:
                gap = clearance(names[tag],names[other])
                assert gap>5,(f,tag,other,'wood label overlap',gap)
                score_gap = min(score_gap,gap)
        if all('Type | score '+w in names for w in index):
            reading_frames.append(f)
assert len(reading_frames)>=36,reading_frames
assert max(xy_error,z_error,mean_error)<3e-6 and min_step>-.0001
assert motion<.15 and matrix_error<2e-6,(motion,matrix_error)
assert max(v for f,v in separation if f<=hold_until)-min(v for f,v in separation if f<=hold_until)<.1
# Keep both ends of the spoken comparison apart and in a legible high/low order.
assert min(v for f,v in separation if f>=settled)>150
assert endpoints[high].y+52<endpoints[low].y

assert lift[0]<when('B068.3','cabin')<lift[-1]+12
assert lift[-1]<when('B068.3','one')
assert len(lift)>=45 and lift==list(range(lift[0],lift[-1]+1))
assert source_data==source.read_bytes()
out = dict(frames_checked=[1,last], house_count=len(rows), cone_positions=last*len(rows),
           mean=means, example_units=fields, paired_words=['cabin','high-rise'],
           paired_values=[[r[k] for k in fields] for r in (rows[high],rows[low])],
           camera_hold_test_through_frame=hold_until, max_pre_tilt_screen_shift_px=motion,
           max_pre_tilt_camera_matrix_change=matrix_error, max_local_xy_error=xy_error,
           max_local_wood_error=z_error, max_mean_error=mean_error,
           smallest_fraction_step=min_step, lift_frames=[lift[0],lift[-1]],
           pair_apart_px=round((endpoints[low]-endpoints[high]).length,2),
           min_endpoint_spacing_px_at_height=round(spacing,2),
           min_drawing_label_clearance_px=round(plot_gap,2),
           wood_pair_labels=[reading_frames[0],reading_frames[-1]],
           min_score_label_clearance_px=round(score_gap,2),
           min_scale_cone_clearance_px=round(tick_gap,2),
           material_drawings_together=trace['all_visible'],persistent=trace,
           cabin_and_hut_together=[together[0],together[-1]],
           material_labels_together=[material_readings[0],material_readings[-1]],
           material_steps=step_frames,
           min_association_label_clearance_px=round(text_gap,2),
           min_association_art_clearance_px=round(art_gap,2),
           labels_frame_and_pixel_center=observed, audio_sha256=cues['sha256'],
           homes_sha256=hashlib.sha256(source_data).hexdigest())
write_report('lesson',out)
print('HOUSE MAP',xy_error,z_error,mean_error,motion,lift[0],lift[-1],art_gap)
