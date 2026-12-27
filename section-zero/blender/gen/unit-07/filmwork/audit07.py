"""Continuity, true direction averages and all seven transfers in the R5 scene.

Run with Blender after opening the generated picture. Optional -- output.json.
The opening miniature is compared after one rigid transformation. In the wide
view, positions and bearings are checked directly in inherited world space.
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


def sides(rays):
    """Distances to the center, then all pairwise distances, in the same order."""
    return [v.length for v in rays] + [(u-v).length for u,v in itertools.combinations(rays,2)]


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
assert s.get('unit_revision') == 'R5' and s.render.fps == 30 and s.render.fps_base == 1
assert s.frame_end == cfg['frames'] == read('revision')['frames'] == 3340 and s.frame_start == 1
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage) == (1280,720,100)
assert not [o.name for o in ob if o.is_missing or 'Leader |' in o.name or
            o.name.startswith(('Home pin ','Home tie ','Bundle |','Price ruler '))]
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

# First transfer. The 13 tips are opened equally about their mean. Check
# individual distances and all 78 pairs against the incoming fleet.
fleet = {k:Ray('Recall '+k) for k in boats}
mean_ray = Ray('Recall mean')
step_ray = Ray('Recall local step')
copy = Ray('Recall houseness')
s.frame_set(198)
hub, mu = mean_ray.sample(.8)
compare(hub,loc('Recall | shared origin'))
mini = {}
for k,ray in fleet.items():
    a,b = ray.sample(.25)
    compare(a,hub)
    mini[k] = b
mean_err = compare(average(list(mini.values())),mu)
shrink = (mu-hub).length/radius
magnify = (mini['houseboat']-mu).length / ((boats['houseboat']-B).length * shrink)
assert .10 < shrink < .16 and 4 < magnify < 7
shape_error = compare(sides([v-mu for v in mini.values()]),
                      [d*shrink*magnify for d in sides([v-B for v in boats.values()])], 4e-6)
s.frame_set(274)
a,b = step_ray.sample(.8)
compare(a,mu)
compare(b,mini['houseboat'])
step = b-a
compare(loc('Recall | copied tail'),mu)
compare(loc('Recall | houseness'),b)
s.frame_set(405)
a,b = copy.sample(.9)
compare(a,hub)
compare((b-a).length,(mu-hub).length)
assert abs(angle(b-a,mu-hub)-angle(H-O,B-O)) < .002
assert angle(b-a,step) < .003
# Include the held frames on both sides. World-space and pixel lengths
# must grow, while the copied tail slides directly to the lit origin.
rows = []
for f in range(292,411):
    s.frame_set(f)
    a,b = loc('Recall | copied tail'),loc('Recall | houseness')
    if 303 <= f <= 410:
        root,tip = copy.sample(.2)
        compare(a,root)
        compare(b,tip)
    compare(step_ray.sample(.6)[0],mu)
    compare(step_ray.tip(),mini['houseboat'])
    assert ((a-hub).cross(mu-hub)).length/(mu-hub).length < 2e-6
    rows.append((f,(b-a).length,angle(b-a,step),(xy(b)-xy(a)).length,(a-hub).length))
assert rows[0][4] > .12 and rows[-1][4] < 2e-6
assert max(r[2] for r in rows) < .004
assert all(v[1]>=u[1]-2e-6 and v[4]<=u[4]+2e-6 and v[3]>=u[3]-.01 for u,v in zip(rows,rows[1:]))
recall = dict(words=list(boats),mean_error=mean_err,distance_error=shape_error,
              miniature_scale=shrink,spread_factor=magnify,
              direction_error_deg=max(r[2] for r in rows),from_px=rows[0][3],to_px=rows[-1][3],
              landing_error=rows[-1][4])

# Measure the four directions relative to the same physical tail. Compare
# their 3D angles and mutual spacing to the true pre-lift coordinates.
ix = {r['word']:i for i,r in enumerate(homes['rows'])}
neighbors = {k:Ray('Word ray | '+k) for k in ('cabin','cottage','mansion','cave')}
source = {k:V(start['homes'][ix[k]]['tip'])-O for k in neighbors}
angles = {k:angle(v,H-O) for k,v in source.items()}
assert min(abs(a-b) for a,b in itertools.combinations(angles.values(),2)) > .05
assert angles['cave'] > max(v for k,v in angles.items() if k!='cave') + 1
s.frame_set(744)
h0,h1 = copy.sample(.8)
paths = []
observed = {}
for k,ray in neighbors.items():
    a,b = ray.sample(.75)
    compare(a,h0)
    observed[k] = angle(b-a,h1-h0)
    paths.append(b-a)
    assert abs(observed[k]-angles[k]) < .001
    visible('Type | echo neighbor '+k,.8)
compare(sides(paths),[v*shrink for v in sides(list(source.values()))],4e-6)
# Every moving neighbor uses the same tail. At the change of scale
# the four projected points must coincide with the large, inherited map.
overlap = {k:[] for k in neighbors}
for f in range(540,935):
    s.frame_set(f)
    a,b = copy.root(),copy.tip()
    if not copy.head.hide_render and copy.head.color[3]>.001:
        compare(a,loc('Recall | shared origin'))
    for k,ray in neighbors.items():
        target = heads[ix[k]]
        old = 0. if ray.head.hide_render else ray.head.color[3]
        new = 0. if target.head.hide_render else target.head.color[3]
        if f>=700:
            assert max(old,new)>.33, (f,k,'handover gap')
        if old <= 0:
            continue
        u,v = ray.sample(0.)
        compare(u,a)
        if f>=700:
            assert abs(angle(v-u,b-a)-angles[k]) < .003,(f,k)
        if new > 0.:
            # Any visible double exposure must share both projected ends.
            root_gap = (xy(u)-xy(target.root())).length
            tip_gap = (xy(v)-xy(target.tip())).length
            assert max(root_gap,tip_gap)<.1, (k,f,tip_gap,root_gap)
            overlap[k].append((f,tip_gap,root_gap))
assert min(len(values) for values in overlap.values())>=8
s.frame_set(923)
assert (xy(copy.tip())-xy(H)).length < .1
recall.update(neighbor_angles_deg=observed,expected_angles_deg=angles,
              shared_frames={k:[v[0][0],v[-1][0]] for k,v in overlap.items()},
              return_error_px=max(q[1] for v in overlap.values() for q in v),
              return_origin_error_px=max(q[2] for v in overlap.values() for q in v))

# The remaining six copies travel at full scale. Their stationary sources
# are kept throughout the transfer. Material associations are separate
# from the scores that put each dwelling on the plot.
links = cfg['word_links']
assert links == {'wood':'cabin','stone':'castle','brick':'townhouse'}
step_vectors = {k:V(v) for k,v in cfg['illustration'].items()}
assert set(step_vectors)==set(links)
step_vectors.update(patrol=boats['cutter']-B,transport=boats['carrack']-B,
                    sport=average([boats[n]-B for n in cfg['groups']['sport']]))
times = {k:tuple(frame(v) for v in t) for k,t in orbit['copy_times'].items() if k!='house'}
assert set(times)==set(step_vectors)
assert 'Copy • house • head' not in ob  # The first copy already happened in the miniature.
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

# Only the first question is a plot of era, size and defense. The next
# question reuses these meshes for a separate material comparison.
defense_end = round(cfg['cues']['B070']*s.render.fps)
assert defense_end == 1799
assert cfg['cues']['B070'] < cfg['cues']['B076'] < cfg['cues']['B071'] < cfg['cues']['B071.1'] < cfg['cues']['B073']
peakxy = peakmean = diam = 0.
gaps = []
previous = None
for f in range(1,s.frame_end+1):
    s.frame_set(f)
    p = camera.matrix_world.translation.copy()
    if previous is not None:
        gaps.append((f,(previous-p).length))
    previous = p
    compare(loc('Hub | common'),O)
    compare(loc('Hub | house map'),H)
    compare(loc('Tip | boat'),B)
    if f <= defense_end:
        tips = [ray.tip() for ray in heads]
        peakmean = max(peakmean,(average(tips)-H).length)
        for i,point in enumerate(tips):
            local = inv @ point
            peakxy = max(peakxy,delta(local.xy,xyz[i].xy))
            if f<=frame(22.87):
                compare(local.z,0.)
            if f>=frame(25.26):
                compare(local.z,xyz[i].z)
        if f==1740:
            diam = (xy(tips[0])-xy(tips[2])).length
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
out = dict(frames=s.frame_end,samples=s.frame_end*1600,defense_window=[1,defense_end],
           linked=[lib.filepath for lib in bpy.data.libraries],incoming=incoming,
           max_xy=peakxy,max_mean_error=peakmean,pair_apart_px=diam,
           recall=recall,transfers=stats,largest_camera_steps=sorted(gaps,key=lambda x:-x[1])[:5])
write_report('audit',out)
print('AUDIT',incoming,peakxy,peakmean,diam,recall,flush=True)
