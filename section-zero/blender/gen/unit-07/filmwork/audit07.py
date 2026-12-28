"""The inherited map, its first continuous view, and the six transfers in R7.

Run with Blender after opening the generated picture. Optional -- output.json.
The opening checks apply to every frame through the start of the dimensional
reveal. The map cannot disappear for a recap after matching the first frame.
"""
import bpy
import hashlib
import itertools
import math
from pathlib import Path
import sys

from mathutils import Matrix, Vector as V

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
from balance07 import (Ray, angle, average, camera, frame, loc, measured_table,
                       objects as ob, projected as xy, read, scene as s, spec,
                       visible, write_report)


def delta(a,b):
    if isinstance(a,(int,float)):
        return abs(a-b)
    return max(delta(x,y) for x,y in zip(a,b,strict=True))


def compare(x,y,tol=2e-6):
    v = delta(x,y)
    assert v <= tol, (s.frame_current, v, x, y)
    return v


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def subframe(t):
    s.frame_set(math.floor(t), subframe=t-math.floor(t))


e = read('entrance')
start, shared = e['next_entrance'], e['shared_scene']
orbit, cfg, pin = read('orbit'), read('map'), read('pins')
O = V(shared['origin'])
H = V(shared['active']['house']['tip'])
B = V(shared['active']['boat']['tip'])
radius = shared['radius']
boats = {k:V(v) for k,v in shared['boat_examples'].items()}
homes, means, xyz, inv = measured_table()
heads = [Ray(f'House {i:02}') for i in range(12)]
assert s.get('unit_revision') == 'R8-candidate' and s.render.fps == 30 and s.render.fps_base == 1
assert s.frame_end == cfg['frames'] == read('revision')['frames']==3160 and s.frame_start == 1
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage) == (1280,720,100)
assert not [o.name for o in ob if o.is_missing or 'Leader |' in o.name or
            o.name.startswith(('Home pin ','Home tie ','Bundle |','Price ruler ','Associated | ','Associated word | '))]
assert all(not lib.is_missing and lib.filepath.startswith('//') for lib in bpy.data.libraries)
assert digest(spec/'entrance.json') == pin['rig']['unit6-build/continuity.json']
for name,sha in pin['filmwork'].items():
    assert digest(P/name) == sha, name
for name in ('sources/fleet06.blend','fleet.py','hubgrid.py','dwellings05.py'):
    assert digest(P/name) == pin['rig'][name], name
for font in bpy.data.fonts:
    if font.filepath == '<builtin>' or not font.users:
        continue
    assert font.packed_file or (font.filepath.startswith('//') and
            Path(bpy.path.abspath(font.filepath)).is_file()), (font.name,font.filepath)
strip, = s.sequence_editor.sequences
assert strip.frame_final_start == 1 and strip.frame_final_duration == s.frame_end
assert strip.sound.packed_file and not strip.mute
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest() == digest(P.parent/'audio-work/Unit-07.wav')
# Include the grid's render layer only in this verification session.
grid = s.view_layers[0].layer_collection.children['Origin grid']
was_excluded = grid.exclude
grid.exclude = False
s.frame_set(1)
incoming = dict(
    camera=compare(camera.matrix_world,start['camera']['world']),
    lens=compare(camera.data.lens,start['camera']['lens']),
    shift=compare((camera.data.shift_x,camera.data.shift_y),start['camera']['shift']),
    sensor=compare(camera.data.sensor_width,start['camera']['sensor_width']),
    plane=compare(ob['Hub | house map'].matrix_world,start['world']),
    grid=compare(ob[start['grid']['name']].matrix_world,start['grid']['world']),
    tips=max(compare(h.sample(.6)[1],v['tip']) for h,v in zip(heads,start['homes'])),
    drawings=max(compare(ob[v['id']+' | building'].matrix_world,v['drawing']) for v in start['homes']))
grid.exclude = was_excluded
assert len(boats)==13 and set(boats)==set(cfg['fleet'])
compare(average(list(boats.values())),B)
compare((B-O).length,radius)
compare((H-O).length,radius)
assert angle(boats['houseboat']-B,H-O) < .001

# All four neighbors belong to the existing map, including cave. Inspect
# their positions from the real distant origin without moving the camera.
ix = {r['word']:i for i,r in enumerate(homes['rows'])}
angles = {k:angle(heads[ix[k]].tip()-O,H-O) for k in ('cabin','cottage','mansion','cave')}
assert min(abs(a-b) for a,b in itertools.combinations(angles.values(),2)) > .05
assert angles['cave']>max(v for k,v in angles.items() if k!='cave')+1
assert not any(obj.name.startswith(('Recall ', 'Word ray | ', 'Type | echo neighbor ')) for obj in ob)
assert (average([ray.tip() for ray in heads])-H).length<2e-6
assert pin['unit6']=='R8' and start['frame']==pin['entrance']==2346
hub_px=xy(H)
tail_distances=[]
start_px=[xy(ray.tip()) for ray in heads]
mount_pos=[loc(h['id']+' | building') for h in start['homes']]
hold=math.floor(frame(15.26))
hold_peak=dict(camera=0.,plane=0.,grid=0.,drawing_center=0.,tip_px=0.,tail_px=0.)
def check_opening(f):
    camera_error=max(
        compare(camera.matrix_world,start['camera']['world']),
        compare(camera.data.lens,start['camera']['lens']),
        compare((camera.data.shift_x,camera.data.shift_y),start['camera']['shift']),
        compare(camera.data.sensor_width,start['camera']['sensor_width']))
    hold_peak['camera']=max(hold_peak['camera'],camera_error)
    hold_peak['plane']=max(hold_peak['plane'],compare(ob['Hub | house map'].matrix_world,start['world']))
    hold_peak['grid']=max(hold_peak['grid'],compare(ob[start['grid']['name']].matrix_world,start['grid']['world']))
    tail=loc('House spread | tail')
    tail_distances.append((tail-H).length)
    assert (tail-H).cross(O-H).length<2e-6,(f,'tail leaves the map axis',tail)
    if f==1:compare(tail,O)
    if f>=80:compare(tail,H)
    for i,h in enumerate(start['homes']):
        label=h['id']+' | building'
        hold_peak['drawing_center']=max(hold_peak['drawing_center'],compare(loc(label),mount_pos[i]))
        visible(h['id']+' | rim',.10)
        a,b=heads[i].sample(.15)
        compare(b,h['tip'])
        compare(a,tail)
        hold_peak['tip_px']=max(hold_peak['tip_px'],compare(xy(b),start_px[i],.05))
        hold_peak['tail_px']=max(hold_peak['tail_px'],compare(xy(a),hub_px,.05))
    # A single camera cannot be used to conceal a cut to an unrelated graphic.
    boat = ob['Boats • head']
    assert boat.hide_render or boat.color[3]<.001,(f,'premature boat')
    if not ob['House mean • head'].hide_render and ob['House mean • head'].color[3]>.001:
        compare(xy(loc('House mean • head')),hub_px,.05)
grid.exclude=False

# The six copies travel at full scale. Their stationary sources
# are kept throughout the transfer. The material bearings must be those
# measured from the arithmetic centers of these same twelve local arrows.
links = cfg['word_links']
assert links == {'wood':'cabin','stone':'castle','brick':'townhouse'}
s.frame_set(math.floor(cfg['cues']['B076'] * s.render.fps) + 1)
from persistent07 import material_data
expected = material_data()
step_vectors = {}
for key,members in expected['groups'].items():
    offsets = [heads[i].sample(.20)[1]-H for i in members]
    center = average(offsets)
    compare(center,expected['centers'][key])
    compare(center,V(cfg['illustration'][key]))
    step_vectors[key] = center
assert set(step_vectors)==set(links)
step_vectors.update(patrol=boats['cutter']-B,transport=boats['carrack']-B,
                    sport=average([boats[n]-B for n in cfg['groups']['sport']]))
times = {k:tuple(frame(v) for v in t) for k,t in orbit['copy_times'].items() if k!='house'}
assert set(times)==set(step_vectors)
assert 'Copy • house • head' not in ob  # That step belongs to the end of Unit 6.
rays = {k:(Ray('Local • '+k),Ray('Copy • '+k)) for k in times}
measure = {k:[] for k in times}
for k,(first,last) in times.items():
    local,carried = rays[k]
    anchor = H if k in links else B
    subframe(first)
    compare(loc('Travel | '+k),anchor)
    compare(loc('Carried tip | '+k),loc('Tip | small '+k),1e-5)
    subframe(last)
    compare(loc('Travel | '+k),O)
    compare(loc('Carried tip | '+k),O+step_vectors[k].normalized()*radius,1e-5)

# X and Y remain fixed through the wood lift. The same twelve cones then
# retain Z while X and Y take on the two remaining material scores.
wood_end = round(cfg['cues']['B070']*s.render.fps)
measure_frame=read('fans')['measure_at']
assert hold < measure_frame < wood_end
assert cfg['cues']['B070'] < cfg['cues']['B076'] < cfg['cues']['B071'] < cfg['cues']['B071.1'] < cfg['cues']['B073']
peakxy = peakmean = diam = 0.
# During the last regrouping the visible boat and house bearings swing
# around their shared origin, then return to their registered bearings.
# Neither local origin can move until the boats and houses group is due.
turn_first = math.floor(orbit['families']['make']['start']*s.render.fps)+1
turn_last = s.frame_end-35
turn_lengths = dict(boat=0.,house=0.)
gaps = []
previous = None
for f in range(1,s.frame_end+1):
    s.frame_set(f)
    p = camera.matrix_world.translation.copy()
    if previous is not None:
        gaps.append((f,(previous-p).length))
    previous = p
    compare(loc('Hub | common'),O)
    if f<=turn_first or f>=turn_last:
        compare(loc('Hub | house map'),H)
        compare(loc('Tip | boat'),B)
    else:
        for key,name,initial in [('house','Hub | house map',H),('boat','Tip | boat',B)]:
            current = loc(name)
            compare((current-O).length,radius,.004)
            turn_lengths[key] = max(turn_lengths[key],(current-initial).length)
    if f<=hold:check_opening(f)
    if f==hold+1:grid.exclude=was_excluded
    if f <= wood_end:
        tips = [ray.tip() for ray in heads]
        peakmean = max(peakmean,(average(tips)-H).length)
        for i,point in enumerate(tips):
            local = inv @ point
            peakxy = max(peakxy,delta(local.xy,xyz[i].xy))
            if f<=frame(22.87):
                compare(local.z,0.)
            if f>=frame(25.26):
                compare(local.z,xyz[i].z)
        if f==measure_frame:
            diam = (xy(tips[ix['cabin']])-xy(tips[ix['high-rise']])).length
    for k,(first,last) in times.items():
        if f==math.ceil(last):
            compare(loc('Travel | '+k),O)
        if not first<=f<=last:
            continue
        src,dst = rays[k]
        anchor = H if k in links else B
        r,q = src.sample(.15)
        compare(r,anchor)
        compare(q,loc('Tip | small '+k))
        source_direction = (q-r).normalized()
        assert angle(source_direction,step_vectors[k]) < .001, (k,f)
        a,b = dst.sample(.65 if first+8<=f<=last-3 else None)
        compare(a,loc('Travel | '+k))
        compare(b,loc('Carried tip | '+k))
        assert (a-anchor).cross(O-anchor).length < 5e-6,(k,f)
        bearing = (b-a).normalized()
        assert bearing.dot(source_direction)>.999999,(k,f)
        measure[k].append((f,(b-a).length,bearing.cross(source_direction).length,
                           (xy(b)-xy(a)).length,(a-O).length))
assert all(a+2e-6>=b for a,b in zip(tail_distances,tail_distances[1:]))
assert min(turn_lengths.values())>.5,turn_lengths
assert peakxy < 2e-6 and peakmean < 2e-6 and diam > 150, (peakxy,peakmean,diam)
stats = {}
for k,rows in measure.items():
    cross = max(r[2] for r in rows)
    assert cross < 6e-5,(k,cross)
    assert all(b[1]-a[1]>-1e-6 and b[4]-a[4]<1e-6 for a,b in zip(rows,rows[1:])), k
    steps = [b[3]-a[3] for a,b in zip(rows,rows[1:])]
    assert min(steps) >= -.001, (k,'premature transfer shrink',min(steps))
    stats[k] = dict(frames=[rows[0][0],rows[-1][0]], max_direction_cross=cross,
                    from_px=rows[0][3],to_px=rows[-1][3],max_px=max(r[3] for r in rows),
                    min_step_px=min(steps),max_step_px=max(steps))
out = dict(frames=s.frame_end,samples=s.frame_end*1600,wood_window=[1,wood_end],
           measured_material_centers={k:list(step_vectors[k]) for k in links},
           linked=[lib.filepath for lib in bpy.data.libraries],incoming=incoming,
           max_xy=peakxy,max_mean_error=peakmean,pair_apart_px=diam,
           regroup_excursion=turn_lengths,opening=dict(through=hold,frames=hold,tail_landed=next(i for i,d in enumerate(tail_distances,1) if d<2.e-6),neighbor_angles_deg=angles,maximum_error=hold_peak),transfers=stats,largest_camera_steps=sorted(gaps,key=lambda x:-x[1])[:5])
write_report('audit',out)
print('AUDIT',incoming,peakxy,peakmean,diam,hold_peak,flush=True)
