"""Check Unit 8's five raised maps and the turn to language space.

blender -b --factory-startup --disable-autoexec -t 2 \
  filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 \
  -P movement08.py -- evidence/movement.json

Use --measure to collect earlier editions without enforcing R5 tolerances.
All frames are one-based. Pixel units refer to a 1280 x 720 view. Motion
is measured on evaluated geometry, before glare, blur and compression.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

Z = Vector((0, 0, 1))
WIDTH, HEIGHT = 1280, 720
SITES = ('man', 'brother', 'king', 'boat', 'house')


def peak(pairs):
    value, frame = max(pairs, default=(0., None))
    return dict(value=value, frame=frame)


def difference(track):
    # Never count two separate appearances as motion in one exposure.
    return {f: tuple(b-a for a,b in zip(track[f-1], p))
            for f,p in track.items() if f-1 in track}


def motion(track):
    v = difference(track)
    a = difference(v)
    return dict(peak_px_per_frame=peak((math.hypot(*p), f) for f,p in v.items()),
                peak_px_per_frame2=peak((math.hypot(*p), f) for f,p in a.items()))


def opening(track):
    # Rows give the apex, instantaneous length and visible opacity.
    if not track:
        return {}
    longest = max(r[1] for r in track.values())
    brightest = max(r[2] for r in track.values())
    start = min(track)
    full = next(f for f,r in track.items() if r[1] >= .99*longest)
    bright = next(f for f,r in track.items() if r[2] >= .97*brightest)
    # Include the landing frame and a few more frames after it for deceleration.
    samples = {f:r[0] for f,r in track.items() if f <= full+3}
    return dict(first_visible=start, reached_99_percent=full,
                opening_frames=full-start, fade_frames=bright-start,
                **motion(samples))


def heading_degrees(q, p):
    # Unit quaternions q and -q represent the same camera heading.
    chord = min(math.dist(q,p), math.dist(q,[-v for v in p]))
    return math.degrees(4*math.asin(chord*.5))


def curve_clearance(shaft, head, project, boxes):
    """Measure animated POLY trim against the cone and on-screen text.

    The shaft is trimmed by segment count. Test every visible segment,
    including the fractional segment at its end. Each projected segment's
    bounds contain the line, so a positive box separation is conservative.
    These are centerline distances, without stroke width or glow.
    """
    curve = shaft.data
    points = curve.splines[0].points
    assert curve.splines[0].type=='POLY' and curve.bevel_factor_mapping_end=='SEGMENTS'
    trim = curve.bevel_factor_end*(len(points)-1)
    i = min(len(points)-2,int(trim))
    endpoint = points[i].co.to_3d().lerp(points[i+1].co.to_3d(), trim-i)
    contact = shaft.matrix_world @ endpoint
    neck = head.matrix_world.translation
    axis = head.matrix_world @ Z - neck
    overlap = (contact-neck).dot(axis)/axis.length_squared
    gap = (contact-neck-axis*max(0,min(1,overlap))).length
    closest = None
    if boxes:
        line = [project(shaft.matrix_world @ points[k].co.to_3d()) for k in range(i+1)]
        line.append(project(contact))
        for name,(l,t,r,b) in boxes.items():
            # A lower bound on the Euclidean distance to the label.
            d = min(math.hypot(max(l-max(x,u),min(x,u)-r,0),
                               max(t-max(y,v),min(y,v)-b,0))
                    for (x,y),(u,v) in zip(line,line[1:]))
            if closest is None or d<closest[0]:
                closest = d,name
    return gap, closest


def inspect_bearing(shaft, head, center, project):
    points = [shaft.matrix_world @ p.co.to_3d()
              for p in shaft.data.splines[0].points]
    endpoint = head.matrix_world @ Z
    axis = endpoint - head.matrix_world.translation
    chord = endpoint - points[0]
    tangents = [b-a for a,b in zip(points, points[1:])]
    start, tip = project(points[0]), project(endpoint)
    def distance(p):
        x, y = project(p)
        return abs((x-start[0])*(tip[1]-start[1]) -
                   (y-start[1])*(tip[0]-start[0])) / max(math.dist(start,tip), 1.e-9)
    return dict(
        linked_head=bool(head.data.library and head.data.name.endswith('Shared head')),
        origin_error=(points[0]-center).length,
        target_error=(endpoint - head.parent.matrix_world @ Vector(shaft['target'])).length,
        bend_fraction=max((p-points[0]).cross(chord).length for p in points)/chord.length_squared,
        bend_px=max(map(distance,points)),
        max_segment_turn_deg=math.degrees(max(a.angle(b) for a,b in zip(tangents,tangents[1:]))),
        head_turn_deg=math.degrees(axis.angle(tangents[-1])),
        overlap_fraction=(points[-1]-head.matrix_world.translation).dot(axis)/axis.length_squared)


def survey():
    scene = bpy.context.scene
    objects = scene.objects
    file = Path(bpy.data.filepath).resolve()
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    spec = file.parents[1] / 'unit8-build' / 'spec'
    def load(stem):
        return json.loads((spec / (stem+'.json')).read_text(encoding='utf-8'))
    timing = load('timing')
    atlas = load('map')
    entrance = load('entrance')
    rail = load('camera')['reveal']
    fps = scene.render.fps/scene.render.fps_base
    def frame(t):
        return 1+round(t*fps)
    cues = {r['id']:r for r in timing['cues']}
    errors = []
    def check(condition, note):
        if not condition:
            errors.append(note)
    def evaluate(f):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        def get(name):
            return objects[name].evaluated_get(dg)
        camera = scene.camera.evaluated_get(dg)
        world = camera.matrix_world.normalized()
        view = camera.calc_matrix_camera(dg,x=WIDTH,y=HEIGHT) @ world.inverted()
        def project(point):
            x,y,z,w = view @ point.to_4d()
            if w <= 0:
                raise ValueError('Behind camera at frame '+str(f))
            return (WIDTH*.5*(1+x/w),HEIGHT*.5*(1-y/w))
        return get, project, tuple(world.to_quaternion())

    start, end = scene.frame_start, scene.frame_end
    editor = scene.sequence_editor
    strips = [s for s in editor.sequences if s.type=='SOUND' and not s.mute] if editor else []
    sound_ranges = [[s.frame_final_start,s.frame_final_end-1] for s in strips]
    check([start,end] in sound_ranges, 'No full-length unmuted soundtrack')
    check(start==1 and end==timing['frames'] and fps==timing['fps'] and
          end*timing['sample_rate']==fps*timing['samples'], 'Picture and sample clocks disagree')
    clock = dict(picture=[start,end], sound=sound_ranges, fps=fps,
                 frames=timing['frames'], samples=timing['samples'])
    sites = {r['word']:r for r in atlas['sites']}
    check(set(sites)==set(SITES), 'Expected five raised maps')
    local = {}
    for word in sites:
        count = sum(o.name.startswith(word+' | local ') and o.name.endswith(' · head')
                    for o in objects)
        local[word] = dict(spokes=[{} for _ in range(count)], step={}, grid={},
                           hub={}, geometry={}, grounded=[], labels={}, joints=[], cards=[])
    def present(o):
        return not o.hide_render and o.color[3] > .015
    def take_arrow(name, anchor, track):
        head = get(name+' · head')
        if not present(head):
            return
        point = head.matrix_world @ Z
        track[f] = (project(point), (point-anchor).length, head.color[3])
        return point

    first = frame(cues['B080']['start']-.5)
    last = frame(cues['B082.4']['start']+.8)
    text_names = [o.name for o in objects if o.type=='FONT' and o.name.startswith('Text | ')]
    for f in range(first,last+1):
        get, project, _ = evaluate(f)
        basis = get('ATLAS • Local chart').matrix_world.to_3x3()
        boxes = {}
        for name in text_names:
            mark = get(name)
            if mark.hide_render or mark.color[3]<.18:
                continue
            x,y = zip(*(project(mark.matrix_world @ Vector(v)) for v in mark.bound_box))
            boxes[name] = min(x), min(y), max(x), max(y)
        for word,site in sites.items():
            hub = get('Raised hub | '+word)
            center = hub.matrix_world.translation
            r = local[word]
            if present(get('Map origin | '+word)):
                r['hub'][f] = project(center)
            for label in [word,site['other']]:
                mark = get('Text | '+label)
                if not mark.hide_render and mark.color[3] >= .5:
                    r['labels'].setdefault(label,[]).append(f)
            grid = 'Local grid | '+word
            if grid in objects:
                g = get(grid)
                if not g.hide_render and g['grid_alpha']>.02 and g['grid_reveal']>.95:
                    linked = any(m.type=='NODES' and m.node_group and m.node_group.library
                                 for m in g.modifiers)
                    r['grid'][f] = (linked,(g.matrix_world.translation-center).length)
            step = 'Step | '+word
            rod = get(step+' · shaft')
            src = rod.matrix_world.translation
            dst = take_arrow(step,src,r['step'])
            tips = []
            for i,track in enumerate(r['spokes']):
                name = word+' | local '+str(i)
                tip = take_arrow(name,center,track)
                tips.append(tip)
                if tip is not None and track[f][2]>=.18:
                    shaft = get(name+' · shaft')
                    head = get(name+' · head')
                    if shaft.type=='CURVE' and present(shaft):
                        gap, card = curve_clearance(shaft,head,project,boxes)
                        r['joints'].append((gap,f))
                        if card:
                            r['cards'].append((*card,f,i))
            if dst is None or len(tips)<5 or any(p is None for p in tips):
                continue
            # Evaluate the displacement from the agreed chart basis, independently
            # of any copy of that displacement stored on the arrow itself.
            expected = basis @ Vector(atlas[site['family']]['step'])
            delta = (dst-src-expected).length
            closure = max((tips[0]-src).length,(tips[4]-dst).length)
            if delta < 2.e-5 and closure < 2.e-5:
                r['grounded'].append((f,delta,closure))
                if 'geometry_frame' not in r:
                    for i in range(len(tips)):
                        stem = word+' | local '+str(i)
                        shaft = get(stem+' · shaft')
                        head = get(stem+' · head')
                        if shaft.type=='CURVE' and present(shaft):
                            r['geometry'][i] = inspect_bearing(shaft,head,center,project)
                    r['geometry_frame'] = f
                    r['shared_step'] = bool(rod.type=='MESH' and rod.data.library and
                        rod.data.name.endswith('Shared shaft') and present(rod) and
                        (rod.matrix_world.to_3x3() @ Z).angle(expected)<.002)

    maps = {}
    for word,r in local.items():
        geo = r['geometry']
        full = r['grounded']
        grid = r['grid']
        labels = r['labels']
        rows = [opening(samples) for samples in r['spokes']]
        common = [f for f,d,e in full if f in grid]
        gap = peak(r['joints'])
        clearance = (dict(zip(('centerline_px','label','frame','index'),min(r['cards'])))
                     if r['cards'] else {})
        check(len(rows)==8 and len(geo)==8, word+' needs eight exposed curved bearings')
        check(len(full)>=round(fps*.4) and r.get('shared_step'),
              word+' requires a settled straight step joining the two featured bearings')
        check(len(common)>=round(fps*.4) and all(v[0] and v[1]<2.e-5 for v in grid.values()),
              word+' needs a linked, centered grid under the raised arrows')
        if geo:
            check(r['joints'] and gap['value']<1.e-5, word+' moving shafts separate from their cones')
            check(clearance and clearance['centerline_px']>2, word+' shaft overlaps a label')
        for i,g in geo.items():
            check(g['linked_head'] and g['origin_error']<2.e-5 and g['target_error']<2.e-5,
                  word+' bearing '+str(i)+' origin, target or cone')
            check(g['bend_fraction']>.01 and g['max_segment_turn_deg']<15 and
                  g['head_turn_deg']<1 and 0<g['overlap_fraction']<.5,
                  word+' bearing '+str(i)+' curvature, tangent or joint')
        record = maps[word] = dict(
            paired_with=sites[word]['other'], bearings=len(rows),
            measured_curves=len(geo), geometry_frame=r.get('geometry_frame'),
            geometry=geo, opening=rows, step=opening(r['step']),
            moving_joint_samples=len(r['joints']), moving_joint_gap=gap, clearance=clearance,
            triangle_hold_frames=len(full), shared_straight_step=r.get('shared_step',False),
            step_error=peak((e,f) for f,e,d in full),
            tip_error=peak((d,f) for f,e,d in full),
            grid_together_frames=len(common),
            grid_error=peak((d,f) for f,(_,d) in grid.items()),
            hub=motion(r['hub']))
        if word in ('boat','house'):
            other = sites[word]['other']
            check(len(rows)>4 and rows[4] and rows[4]['opening_frames']>=24 and
                  rows[4]['fade_frames']>=8 and rows[4]['peak_px_per_frame']['value']<13 and
                  rows[4]['peak_px_per_frame2']['value']<2.5,
                  other+' arrival still too abrupt')
            words = {w['word'].lower().strip('.,:!?'):w for w in cues['B082.2']['words']}
            audio = record['spoken_labels'] = {}
            for label in (word,other):
                item = words[label]
                span = range(frame(item['start']),frame(item['end'])+1)
                overlap = len(set(labels.get(label,[])).intersection(span))
                audio[label] = dict(start=span.start,end=span.stop-1,half_opacity_frames=overlap)
                check(overlap>=.5*len(span),label+' label misses most of its spoken cue')

    # The reveal rail uses the pre-extension clock. Edit anchors give
    # exact picture times at both ends of the approved turn.
    anchors = dict(load('edit').get('r5_timing',[]))
    a,b = [anchors.get(t,t) for t in rail['orbit']]
    headings, targets, origin = {}, {r['id']:{} for r in entrance['rays']}, {}
    check(len(targets)==13, 'Expected thirteen concepts')
    for f in range(frame(a)-4,frame(b)+5):
        get, project, headings[f] = evaluate(f)
        origin[f] = project(get('Origin | apparent to distant').matrix_world.translation)
        for name,track in targets.items():
            track[f] = project(get('Tip | '+name).matrix_world.translation)
    rate = {f:heading_degrees(headings[f-1],q)*fps for f,q in headings.items() if f-1 in headings}
    turns = peak((d,f) for f,d in rate.items())
    reversal = 0.
    minimum = math.inf
    for x,y in origin.values():
        minimum = min(minimum,x)
        reversal = max(reversal,x-minimum)
    hub = motion(origin)
    tip = {n:motion(track) for n,track in targets.items()}
    fastest = max(tip,key=lambda n:tip[n]['peak_px_per_frame']['value'])
    turn = heading_degrees(headings[min(headings)],headings[max(headings)])
    check(abs(turn-90)<.1 and b-a>=7 and turns['value']<=18, 'Check the quarter turn and its speed')
    check(reversal<1 and hub['peak_px_per_frame']['value']<5 and hub['peak_px_per_frame2']['value']<.3 and
          tip[fastest]['peak_px_per_frame']['value']<7, 'Excess drift or reversal in the turn')
    orbit = dict(seconds=[a,b], duration=round(b-a,6), evaluated_frames=[min(origin),max(origin)],
                 net_rotation_deg=turn,
                 degrees_per_second=turns,
                 degrees_per_second2=peak((abs(v-rate[f-1])*fps,f)
                                           for f,v in rate.items() if f-1 in rate),
                 hub=hub, hub_reversal_px=reversal, fastest_tip=fastest, tips=tip)
    check(hashlib.sha256(file.read_bytes()).hexdigest()==digest, 'Scene file changed during the survey')
    return dict(ok=not errors, issues=errors, blend=file.name, sha256=digest,
                projection=[WIDTH,HEIGHT], clock=clock, chart_frames=[first,last],
                maps=maps, orbit=orbit)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--measure',action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    report = survey()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print('Checked five local maps and the language turn.', report['issues'])
    if not args.measure and not report['ok']:
        raise RuntimeError('Movement survey needs attention. See '+str(args.output))
