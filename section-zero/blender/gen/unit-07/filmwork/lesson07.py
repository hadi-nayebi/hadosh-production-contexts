"""Check speech cues, the plotted dwelling words and the three material examples.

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

source = spec/'homes.json'
source_data = source.read_bytes()
audio = P.parent/'audio-work'
cues = json.loads((audio/'cues07.json').read_text())
assert scene.get('unit_revision') == 'R5' and scene.render.fps == cues['fps'] == 30
assert scene.frame_end == cues['frames'] == 3340
strip, = scene.sequence_editor.sequences
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest() == cues['sha256']
assert hashlib.sha256((audio/'Unit-07.wav').read_bytes()).hexdigest() == cues['sha256']
assert {b['id']:b['start_frame'] for b in cues['beats']} == {m.name:m.frame for m in scene.timeline_markers}

table, means, expect, inverse = measured_table()
rows, fields = table['rows'], table['axes']
index = {r['word']:i for i,r in enumerate(rows)}
assert read('revision')['compare'] == [0,2]
assert [rows[i]['word'] for i in (0,2,4)] == ['castle','palace','fortress']
assert [[rows[i][k] for k in fields] for i in (0,2)] == [[3.75,8,9],[3.75,8,3]]
assert rows[4]['defense'] == 10 and all(r['defense']<10 for i,r in enumerate(rows) if i!=4)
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


# Read the same words in the narration, the seat captions, and the re-used drawings.
for key,word,offset,tag,body in [
    ('B065.1','canoe',4,'echo canoe','canoe'),('B065.1','kayak',5,'echo kayak','kayak'),
    ('B065.1','boatness',1,'keyidea mean','boatness'),('B065.2','houseboat',6,'echo compound','houseboat'),
    ('B065.2','houseness',7,'keyidea neighborhood','houseness'),
    ('B066','cabin',9,'echo neighbor cabin','cabin'),('B066','cottage',11,'echo neighbor cottage','cottage'),
    ('B066','mansion',9,'echo neighbor mansion','mansion'),('B066.1','cave',13,'echo neighbor cave','cave'),
    ('B067','big',12,'Size','SIZE'),('B067','era',10,'Era','ERA'),
    ('B067.1','cave',5,'word cave','cave'),('B067.1','high-rise',6,'word high-rise','high-rise'),
    ('B068','castle',7,'word compare castle','castle'),('B068','palace',9,'word compare palace','palace'),
    ('B068','size',12,'cue same size','same size'),('B068','century',10,'cue same era','same century'),
    ('B068.2','castle',1,'word compare castle','castle'),
    ('B068.2','defense',0,'Third axis','DEFENSE'),('B071','houseness',2,'keyidea shared again','houseness'),
    ('B070','built',0,'reading material question','MATERIAL'),
    ('B076','wood',8,'local wood','wood'),('B076','stone',7,'local stone','stone'),
    ('B076','brick',8,'local brick','brick')]:
    scene.frame_set(when(key,word)+offset)
    label(tag,body)

scene.frame_set(when('B066.2','homes'))
for stroke in ('rim','line','detail','gold'):
    assert visible('Recall cave | '+stroke,.7).data == objects['Home 01 | '+stroke].data
scene.frame_set(when('B067','picture')+10)
labels = []
for i,r in enumerate(rows):
    tag = 'word '+r['word']
    caption = label(tag,r['word'],.85)
    left,right,top,bottom = bounds(visible(f'Home {i:02} | rim',.36))
    assert left<caption.x<right and bottom+8<caption.y<bottom+38,(r,caption,left,right,bottom)
    labels.append(bounds(objects['Type | '+tag]))
assert min(clearance(a,b) for a,b in itertools.combinations(labels,2)) > 6
assert label('cue smaller','small').y > label('cue larger','large').y + 400
check_rule(index['hut'],0)
check_rule(index['mansion'],0)
scene.frame_set(when('B067.1','today')+5)
assert label('cue earlier','long ago').x+550 < label('cue later','today').x
check_rule(index['cave'],1)
check_rule(index['high-rise'],1)
scene.frame_set(when('B068','their'))
assert label('Era','ERA').x > 1100 and label('Size','SIZE').y < 75
readings = []
for i,axis,tag,body in [(0,0,'cue same size','same size'),(2,1,'cue same era','same century')]:
    check_rule(i,axis)
    w = rows[i]['word']
    visible(f'Home {i:02} | rim',.8)
    guide('Term to tip '+w,'Above shared tip '+w,f'Tip | Home {i:02}',.7)
    label('word compare '+w,w)
    label(tag,body)
    readings.append(bounds(objects['Type | '+tag]))
icons = [bounds(visible(f'Home {i:02} | rim',.1)) for i in range(12)]
roof_gap = min(clearance(a,b) for a in readings for b in icons)
assert roof_gap>6, ('measurement overlaps drawing',roof_gap)
scene.frame_set(when('B068','meet'))
visible('Two words one point',.5)
assert (loc('Two words one point')-rays[0].tip()).length < 2e-6
scene.frame_set(when('B068.2','third'))
for i in (0,2):
    w = rows[i]['word']
    label('association preparing '+w,w)

# In the tilted view, all three readouts refer to measured, visible cone
# tips. The numbered 0–10 scale has 11 physical ticks in the same basis.
scene.frame_set(when('B068.3','fortress')+7)
for tag,body in [('Era','ERA'),('Size','SIZE'),('Third axis','DEFENSE')]:
    label(tag,body,.7)
origin = loc('Hub | house map')
for sign in (-1,1):
    guide('Defense stem '+str(sign),'Hub | house map','Defense axis '+str(sign),.65)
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
        assert (center-loc('Defense axis '+str(-1 if score==0 else 1))).length < 2e-6
    if score%5 == 0:
        assert (label('level '+str(score),str(score))-xy(center)).length < 50
assert all(a.y>b.y+12 for a,b in zip(levels,levels[1:]))
endpoints = [xy(ray.tip()) for ray in rays]
for i,r in enumerate(rows):
    fixed = f'Footprint | Home {i:02}'
    guide(f'Defense displacement Home {i:02}',fixed,f'Tip | Home {i:02}',.18)
    assert ((inverse @ loc(fixed))-V((*expect[i].xy,0.))).length<2e-6
    if i in (0,2,4):
        w = r['word']
        center = label('association score '+w,w+' '+str(r['defense']),.8)
        assert (center-endpoints[i]).length < 130
        assert (center-endpoints[i]).length < min((center-q).length for j,q in enumerate(endpoints) if i!=j)
assert endpoints[0].y+150<endpoints[2].y
spacing = min((p-q).length for p,q in itertools.combinations(endpoints,2))
assert spacing>15

# The three construction associations are illustrative. At each spoken example
# the same four source strokes must be used. Check both the moving artwork and
# the lettering, including the raised ascender in 'townhouse'.
links = read('map')['word_links']
assert links=={'wood':'cabin','stone':'castle','brick':'townhouse'}
fonts = [o for o in objects if o.type=='FONT']
cue_frames = {beat['id']:beat['start_frame'] for beat in cues['beats']}
assert [cue_frames[k] for k in ('B070','B076','B071','B071.1','B073')] == [1800,1936,2100,2225,2375]
art_gap = text_gap = 1280.
all_cards, material_readings = [], []
for f in range(cue_frames['B070'],cue_frames['B071']):
    scene.frame_set(f)
    names = {o.name:bounds(o) for o in fonts if not o.hide_render and o.color[3]>=.25}
    current = []
    for a,b in itertools.combinations(names,2):
        gap = clearance(names[a], names[b])
        assert gap>5,(f,a,b,'label overlap',gap)
        text_gap = min(text_gap,gap)
    for key,word in links.items():
        tag = 'Type | association '+key
        if tag not in names:
            continue
        current.append(key)
        if f==when('B076',word)+10:
            label('association '+key,word)
        for stroke in ('rim','line','detail','gold'):
            part = f'Home {index[word]:02} | {stroke}'
            artwork = visible('Associated | '+part,.1)
            assert artwork.data==objects[part].data and artwork.parent.name=='Associated word | '+key
            box = bounds(artwork)
            if stroke=='rim':
                assert box[0] < (names[tag][0]+names[tag][1])/2 < box[1]
            for other,other_box in names.items():
                gap = clearance(other_box,box)
                assert gap>5,(f,other,part,'drawing touches caption',gap)
                art_gap = min(art_gap,gap)
    if len(current)==3:
        all_cards.append(f)
    if all('Type | local '+k in names for k in links):
        material_readings.append(f)
assert len(all_cards)>=40 and all('association '+k in observed for k in links), all_cards
assert len(material_readings)>=20 and all_cards[-1]>=when('B076','brick')+15
assert set(material_readings).issubset(all_cards)
# The same names return on the smaller steps and the moving copies. At
# each utterance require a readable tag attached to the global diagram.
step_frames = {}
for key in links:
    utterance = when('B071.1', key)
    for f in range(utterance, utterance+13):
        scene.frame_set(f)
        active = [o for o in fonts if o.data.body == key and o.color[3]>.45 and not o.hide_render]
        if active:
            assert len(active)==1 and not active[0].name.startswith('Type | local '), (key,f)
            tag = active[0].name.removeprefix('Type | ')
            label(tag,key)
            step_frames[key] = f
            break
    assert key in step_frames,(key,utterance,'missing copy label')


# Inspect every actual cone center from the paired landing through the final
# defense example, including the dimmed interval behind the opening recall.
scene.frame_set(1)
start = camera.matrix_world.copy()
initial = [xy(ray.tip()) for ray in rays]
last = cue_frames['B070']-1
assert last == 1799
# The camera is keyed on alternating design frames. The last completely
# stationary key is one two-frame interval before the interpolated turn.
hold_until = math.floor(frame(15.26))-2
flat_until = math.floor(frame(22.87))
settled = math.ceil(frame(25.26))
assert when('B068.2','castle') < hold_until < when('B068.2',"let's")
assert when('B068.2','defense') < flat_until < when('B068.3','stronger')
assert abs(settled-when('B068.3','higher')) < 12
motion = xy_error = z_error = matrix_error = prev = mean_error = 0.
min_step = 1.
lift, separation, reading_frames = [], [], []
score_gap = plot_gap = 1280.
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
    frac = points[0].z/expect[0].z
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
    if 897 <= f <= hold_until:
        names = [(o.name,flat_bounds(o)) for o in fonts if not o.hide_render and o.color[3]>.25]
        icons = [(o.name,flat_bounds(o)) for o in art if not o.hide_render and o.color[3]>.1]
        for n,a in names:
            for k,b in icons:
                gap = clearance(a,b)
                assert gap>6,(f,n,k,'word overlaps artwork',gap)
                plot_gap = min(plot_gap,gap)
    if f >= 930:
        for ray in rays:
            visible(ray.head.name,.19)
            visible(ray.shaft.name,.19)
        assert all(10<x<1270 and 10<y<710 for x,y in projected),(f,projected)
        separation.append((f,(projected[2]-projected[0]).length))
    if when('B068','their') <= f <= last-7:
        for axis in ('Size','Era'):
            visible('Type | '+axis,.5)
    elif f==last:
        # All defense guides and labels leave before the material question.
        assert all(o.hide_render or o.color[3]<.01 for o in fonts)
    if flat_until <= f:
        names = {o.name:bounds(o) for o in fonts if not o.hide_render and o.color[3]>=.25}
        for tag in [n for n in names if n.startswith('Type | association score ')]:
            for other in names.keys()-{tag}:
                gap = clearance(names[tag],names[other])
                assert gap>5,(f,tag,other,'defense label overlap',gap)
                score_gap = min(score_gap,gap)
        if all('Type | association score '+w in names for w in ('castle','palace')):
            reading_frames.append(f)
assert len(reading_frames)>=96
assert max(xy_error,z_error,mean_error)<3e-6 and min_step>-.0001
assert motion<.15 and matrix_error<2e-6,(motion,matrix_error)
assert max(v for f,v in separation if f<=flat_until)<.1
assert min(v for f,v in separation if f>=settled)>150
assert lift[0]<=when('B068.3','stronger')<lift[-1]
assert abs(lift[-1]-when('B068.3','higher'))<16
assert source_data==source.read_bytes()
out = dict(frames_checked=[1,last], house_count=len(rows), cone_positions=last*len(rows),
           mean=means, example_units=fields, paired_words=['castle','palace'],
           paired_values=[[r[k] for k in fields] for r in (rows[0],rows[2])],
           camera_hold_test_through_frame=hold_until, max_pre_tilt_screen_shift_px=motion,
           max_pre_tilt_camera_matrix_change=matrix_error, max_local_xy_error=xy_error,
           max_local_defense_error=z_error, max_mean_error=mean_error,
           smallest_fraction_step=min_step, lift_frames=[lift[0],lift[-1]],
           pair_apart_px=round((endpoints[2]-endpoints[0]).length,2),
           min_endpoint_spacing_px_at_height=round(spacing,2),
           measurement_clearance_px=round(roof_gap,2), min_drawing_label_clearance_px=round(plot_gap,2),
           defense_pair_labels=[reading_frames[0],reading_frames[-1]],
           min_score_label_clearance_px=round(score_gap,2),
           material_drawings_together=[all_cards[0],all_cards[-1]],
           material_labels_together=[material_readings[0],material_readings[-1]],
           material_steps=step_frames,
           min_association_label_clearance_px=round(text_gap,2),
           min_association_art_clearance_px=round(art_gap,2),
           labels_frame_and_pixel_center=observed, audio_sha256=cues['sha256'],
           homes_sha256=hashlib.sha256(source_data).hexdigest())
write_report('lesson',out)
print('HOUSE MAP',xy_error,z_error,mean_error,motion,lift[0],lift[-1],art_gap)
