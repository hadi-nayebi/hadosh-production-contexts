"""Read-only Unit 8 production check. Run inside the relocated filmwork folder.

blender -b --factory-startup --disable-autoexec unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P check08.py
Add -- --quick for a sample of cue boundaries, or -- --require-audio to
require an embedded or linked soundtrack. The last CHECK08 line is JSON.
The default walks every frame of the actual saved scene without rendering.
--surface-only is for testing the chart before the thirteen arrows are built.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import wave

import bpy
import numpy as np
from mathutils import Matrix, Vector

PINS = {'sources/Concepts.blend': '77d76ca1a26340f066a7a0d80c66eb587a54ee4d4c0096279fe182ec25a669a3',
        'kit/assets/grid.blend': 'd778f7bafb9ce1e640eef2d0203872a97ae6777615951b0ea1abda72e2b8de3c'}
CUE_IDS = 'B079.1 B079.2 B079.3 B079.4 B079.5 B079.6 B080 B080.1 B082.1 B082.2 B082.4 B082.5 B082.6 B082.6a B082.7 B082.8'.split()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def beneath(obj, parent):
    while obj and obj != parent:
        obj = obj.parent
    return obj == parent


def measure_audio(sound, path):
    """Inspect WAV or probe a compressed track, including packed sounds."""
    packed = sound.packed_file
    data = packed.data if packed else None
    try:
        with wave.open(io.BytesIO(data) if data is not None else str(path), 'rb') as wav:
            return wav.getframerate(), wav.getnchannels(), wav.getnframes()
    except (wave.Error, EOFError):
        args = ['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                'stream=sample_rate,channels,duration_ts,time_base', '-of', 'json',
                'pipe:0' if data is not None else str(path)]
        meta = json.loads(subprocess.check_output(args, input=data, timeout=30))['streams'][0]
        hz = int(meta['sample_rate'])
        num, den = map(int, meta['time_base'].split('/'))
        count = round(hz*meta['duration_ts']*num/den) if 'duration_ts' in meta else None
        return hz, int(meta['channels']), count


def assets(scene, root, blend, report, require_audio, surface_only=False):
    def local_path(name, source=None):
        if name.startswith('//'):
            base = blend.parent if source is None else local_path(source.filepath, source.parent).parent
            path = (base/name[2:]).resolve()
        else:
            raise ValueError('Non-relative unpacked source: ' + name)
        check(path.is_relative_to(root.parent) and path.is_file(), 'Unavailable package source: ' + str(path))
        return path

    bound = {}
    for lib in bpy.data.libraries:
        check(not lib.is_missing, 'Missing library: ' + lib.name)
        bound[lib] = local_path(lib.filepath, lib.parent)
    if not surface_only:
        check((root/'sources/Concepts.blend').resolve() in bound.values(), 'Shared concept library is not linked')
    report['linked'] = sorted(str(p.relative_to(root.parent)) for p in bound.values())
    resolved, packed, sounds = [], [], []
    for db in (bpy.data.images, bpy.data.fonts, bpy.data.sounds, bpy.data.movieclips, bpy.data.cache_files):
        for b in db:
            if not b.users or b.filepath == '<builtin>' or getattr(b, 'source', '') in ('GENERATED', 'VIEWER'):
                continue
            if getattr(b, 'packed_file', None):
                check(b.packed_file.size > 0, 'Empty packed data: '+b.name)
                packed.append(b.name)
                path = None
            else:
                path = local_path(b.filepath, b.library)
                resolved.append(str(path.relative_to(root.parent)))
            if isinstance(b, bpy.types.Sound):
                hz, channels, count = measure_audio(b, path)
                check(hz == 48000, 'Sound sample rate: '+b.name)
                sounds.append(dict(name=b.name, hz=hz, channels=channels, samples=count))
    report['assets'] = dict(relative=resolved, packed=packed, sounds=sounds)
    strips = [] if not scene.sequence_editor else [
        s for s in scene.sequence_editor.sequences_all if s.type == 'SOUND' and not s.mute]
    report['sound_strips'] = len(strips)
    if sounds or strips:
        check(scene.render.ffmpeg.audio_mixrate == 48000, 'Set the scene audio mix rate to 48 kHz')
        check(all(s.sound for s in strips), 'Sound strip with unresolved source')
        for sound in sounds:
            if sound['name']=='Unit-08.wav':
                check(sound['channels']==2, 'Unit-08.wav must be stereo')
                check(sound['samples']==report['samples_per_channel'], 'Audio and picture durations disagree')
    if require_audio:
        check(sounds and strips and scene.use_audio, 'No playable scene audio')
    if not strips:
        report['notes'].append('No active sound strips. Audit the external mix separately.')
    return bound


def chart(scene, controller):
    """Validate the constant-radius mesh, independent of light and camera."""
    layers = [o for o in scene.objects if o.name.startswith('Chart | ') and o.type == 'MESH']
    printing = [o for o in scene.objects if o.name.startswith('Print | ') and 'text' in o]
    check(layers and printing, 'Missing cartography or printed words')
    primary = sorted(o['text'] for o in printing if o.get('hero'))
    check(primary == ['boat', 'brother', 'house', 'king', 'man'], 'Missing lift anchor: '+str(primary))
    radii = {}
    for o in layers+printing:
        check(beneath(o, controller), 'Detached chart object: '+o.name)
        p = np.empty(len(o.data.vertices)*3, dtype=np.float32)
        o.data.vertices.foreach_get('co', p)
        r = np.linalg.norm(p.reshape(-1,3), axis=1)
        check(len(r) and np.isfinite(r).all() and np.ptp(r)<.0001, 'Raised terrain: '+o.name)
        check(max(o.scale)-min(o.scale)<.0001, 'Nonuniform chart scale: '+o.name)
        if o in layers:
            radii[o.name] = dict(vertices=len(r), spread=float(np.ptp(r)), radius=float(r.mean()*o.scale.x))
    return dict(layers=radii, printed=len(printing), anchors=primary)


def print_geometry(scene):
    data={}
    for obj in scene.objects:
        if obj.name.startswith('Print | ') and 'text' in obj:
            xyz=np.empty(3*len(obj.data.vertices),dtype=np.float32)
            obj.data.vertices.foreach_get('co',xyz)
            points=xyz.reshape(-1,3)
            data[obj]=(np.column_stack([points,np.ones(len(points))]),Vector(points.mean(axis=0)))
    return data


def inspect_prints(scene, camera, dg, center, geometry, frame, readable):
    """Estimate type height above its curved baseline in a 1280×720 projection.

    This excludes the back hemisphere, dark ink, clipped words and type under
    15 pixels. It cannot detect occlusion by other objects, or prove readability.
    """
    vp=None
    for obj,(verts,midpoint) in geometry.items():
        if obj.hide_render:
            continue
        exposure=obj.active_material.node_tree.nodes.get('Print exposure')
        if exposure and exposure.outputs[0].default_value<.19:
            continue
        position=obj.evaluated_get(dg).matrix_world
        mean=position@midpoint
        if (mean-center).dot(camera.matrix_world.translation-mean)<=0:
            continue
        if vp is None:
            vp=camera.calc_matrix_camera(dg,x=1280,y=720)@camera.matrix_world.normalized().inverted()
        v=verts@np.array(vp@position).T
        if v[:,3].min()<=0:
            continue
        uv=v[:,:2]/v[:,3:]
        if np.abs(uv).max()>=1:
            continue
        x=640*(uv[:,0]-uv[:,0].mean())
        y=360*uv[:,1]
        if np.ptp(x)<1.:
            continue
        baseline=np.polyval(np.polyfit(x,y,2),x)
        if np.ptp(y-baseline)>=15:
            readable[obj['text']].append(frame)


def card_rectangles(scene, camera, dg, cards, frame, findings):
    """Flag projected card crossings for human review, including entrance/exit frames.

    Rectangles can intersect in the camera projection even when fully occluded by
    the sphere. The renderer, not this diagnostic, decides occlusion.
    """
    width, height = scene.render.resolution_x, scene.render.resolution_y
    world = camera.matrix_world.normalized()
    projection = camera.calc_matrix_camera(dg, x=width, y=height) @ world.inverted()
    seen = []

    def flag(key):
        if key not in findings:
            findings[key] = [frame,frame,1]
        else:
            findings[key][1] = frame
            findings[key][2] += 1

    for card in cards:
        if card.hide_render or card.color[3]<.10:
            continue
        ev = card.evaluated_get(dg)
        project = projection @ ev.matrix_world
        corners = [project @ Vector((*ev.bound_box[i],1.)) for i in (0,3,4,7)]
        if min(c.w for c in corners) <= 0:
            continue
        xs = [width*(.5+.5*c.x/c.w) for c in corners]
        ys = [height*(.5+.5*c.y/c.w) for c in corners]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        if x1<=0 or y1<=0 or x0>=width or y0>=height or y1-y0<8:
            continue
        label = card.name.split(' | ',1)[-1]
        # A type-to-type check alone misses the moment when a halo
        # crosses the word as the origin rises. Measure it in the film gate.
        if label in ('man','brother','king','boat','house','Summary plurality'):
            target='Raised hub | '+('boat' if label=='Summary plurality' else label)
            point=scene.objects[target].evaluated_get(dg).matrix_world.translation
            if label=='Summary plurality':
                # Keep the summary distinct from the left example's endpoint.
                obj=scene.objects['Tag | boats'].evaluated_get(dg)
                point=obj.matrix_world.translation
            pos=projection @ point.to_4d()
            if pos.w>0.0:
                px=width*(.5+.5*pos.x/pos.w)
                py=height*(.5+.5*pos.y/pos.w)
                gap=math.hypot(max(x0-px,px-x1,0),max(y0-py,py-y1,0))
                if gap < (34 if label=='Summary plurality' else 19):
                    flag('anchor clearance '+label)
        if x0 < -1 or y0 < -1 or x1 > width+1 or y1 > height+1:
            flag('edge '+label)
        for tag, left, bottom, right, top in seen:
            if min(x1,right)-max(x0,left)>1 and min(y1,top)-max(y0,bottom)>1:
                flag('overlap '+tag+' / '+label)
        seen.append((label,x0,y0,x1,y1))
    return len(seen)


def audit(args, report):
    check(bpy.data.filepath, 'Open Picture-08-GEN.blend first')
    blend = Path(bpy.data.filepath).resolve()
    root = blend.parent.parent
    spec = root/'unit8-build'/'spec'
    e, guide, render = [read(spec/name) for name in ('entrance.json','guide.json','render.json')]
    timing = read(spec/'timing.json') if (spec/'timing.json').exists() else guide
    deps = read(spec.parent/'dependencies.json')
    for rel, expected in PINS.items():
        check(deps.get(rel)==expected, 'Unreviewed dependency pin: '+rel)
    for rel, expected in deps.items():
        path=(root/rel).resolve()
        check(path.is_relative_to(root) and path.is_file() and sha(path)==expected, 'Changed asset: '+rel)
    report.update(blend=blend.name, scene_sha256=sha(blend), dependencies=len(deps),
                  provisional=bool(e.get('provisional',True)), blender=bpy.app.version_string)
    if report['provisional']:
        report['notes'].append('Tested against the provisional B079 entrance. The actual Unit 7 join remains open.')
    scene = bpy.context.scene
    check(len(bpy.data.scenes)==1 and scene.camera is not None, 'Expected one camera scene')
    if 'build' in scene:
        built=json.loads(scene['build'])
        report['source_drift']=[k for k,v in built.items()
                                if not (root/k).resolve().is_relative_to(root)
                                or not (root/k).is_file() or sha(root/k)!=v]
        if report['source_drift']:
            report['notes'].append('Package inputs changed after save. Inspect source_drift before delivery.')
    scene_fps = scene.render.fps/scene.render.fps_base
    check(abs(scene_fps-30)<1.e-7 and scene.frame_step==1, 'Incorrect scene clock')
    last = round(timing['duration']*30)
    check(scene.frame_start == render['frame_start'] == 1 and scene.frame_end == render['frame_end'] == last,
          'Scene frame range differs from selected timing')
    check([c['id'] for c in timing['cues']]==CUE_IDS, 'Check all 16 cues in playback order')
    check([(c['id'],c.get('text')) for c in timing['cues']]==
          [(c['id'],c.get('text')) for c in read(root.parent/'approved.json')['cues']], 'Voice text differs from approved narration')
    markers = {m.name:m.frame for m in scene.timeline_markers}
    for c in timing['cues']:
        check(markers.get(c['id']) == 1+round(c['start']*30), 'Incorrect beat marker '+c['id'])
    report.update(fps=scene_fps, frames=last, samples_per_channel=last*1600, cues=len(CUE_IDS))
    linked = assets(scene,root,blend,report,args.require_audio,args.surface_only)
    control = scene.objects.get('ATLAS • Concept sphere')
    check(control is not None, 'Missing ATLAS controller')
    report['cartography'] = chart(scene,control)
    center, radius = Vector(e['origin']), float(e['radius'])
    targets = {r['id']:Vector(r['tip']) for r in e['rays']}
    check(len(targets)==len(e['rays'])==13, 'Expected thirteen distinct directions')
    if args.surface_only:
        report['notes'].append('Chart-only audit. Shared library use and anchor checks were omitted.')
        targets={}
    tips, heads = {}, {}
    for label, target in targets.items():
        key='Tip | '+label
        tip=scene.objects.get(key)
        check(tip and tip.type=='EMPTY' and beneath(tip,control), 'Missing fixed anchor '+key)
        check(abs((target-center).length-radius)<radius*.001, 'Entrance radius mismatch: '+label)
        tips[label]=tip
        for kind in ('shaft','head'):
            name='Concept | '+label+' · '+kind
            obj=scene.objects.get(name)
            check(obj and obj.type=='MESH' and beneath(obj,control), 'Missing or detached '+name)
            check(linked.get(obj.data.library) == (root/'sources/Concepts.blend').resolve(), 'Unlinked '+name)
            if kind=='head':
                heads[label]=obj
    cam0=e['camera']
    expected=Matrix(cam0['world'])
    sample=sorted({1,last,*[f+j for f in markers.values() for j in (-1,0,1) if 1<=f+j<=last]})
    frames=sample if args.quick else range(1,last+1)
    max_tip=(0.,1,'');max_delta=(0.,1);max_turn=(0.,1); max_apex=(0.,1,'')
    check(not any(o.name.startswith('Witness shaft') for o in scene.objects),'Remove leftover yellow shafts')
    panel=scene.objects['Memory • One / two / three']
    check(list(panel['coordinates'])==[6,2,4],'Retain the three speedboat values')
    sources={n.image.name for n in panel.active_material.node_tree.nodes if n.type=='TEX_IMAGE'}
    check(sources=={row['shot'] for row in read(spec/'edit.json')['source_pictures']},'Memory crop or picture source changed')
    opening_labels=[o for o in scene.objects if o.type=='FONT' and o.name.startswith(('Inherit | ','Text | First '))]
    opening_counts=[]
    cards=[obj for obj in scene.objects if obj.name.startswith(('Text | ','Inherit | ')) and obj.type=='FONT']
    prints=print_geometry(scene)
    readable={o['text']:[] for o in prints}
    card_flags={}
    most_cards=(0,1)
    min_height=(math.inf,0)
    last_camera=None
    for frame in frames:
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        camera=scene.camera.evaluated_get(dg)
        matrix=camera.matrix_world.copy()
        lens=camera.data.lens
        check(all(math.isfinite(x) for row in matrix for x in row) and math.isfinite(lens)
              and lens>0 and matrix.to_3x3().determinant()>1e-8, 'Invalid camera at frame '+str(frame))
        eye=matrix.translation
        rotation=matrix.to_quaternion()
        min_height=min(min_height,((eye-center).length/radius-1.,frame))
        if frame<=335:
            names=[o.data.body for o in opening_labels if not o.hide_render and o.color[3]>.10]
            opening_counts.append(len(names))
            check(len(names)<=13 and len(names)==len(set(names)),'Check name count at frame '+str(frame))
        if cards:
            most_cards=max(most_cards,(card_rectangles(scene,camera,dg,cards,frame,card_flags),frame))
        if not args.quick:
            inspect_prints(scene,camera,dg,center,prints,frame,readable)
        if frame==1:
            # A uniformly scaled camera parent does not change the optical pose.
            observed, reference = matrix.normalized(), expected.normalized()
            difference=max(abs(observed[i][j]-reference[i][j]) for i in range(4) for j in range(4))
            optics=max(abs(lens-cam0['lens']),abs(camera.data.sensor_width-cam0['sensor_width']))
            shift=max(abs(x-y) for x,y in zip([camera.data.shift_x,camera.data.shift_y],cam0['shift']))
            report['entrance']=dict(optical_matrix_delta=difference,world_scale=list(matrix.to_scale()),
                                    lens_sensor_delta_mm=optics,shift_delta=shift)
            tol=.006 if report['provisional'] else .0001
            check(difference<tol and optics<tol*20 and shift<tol, 'Opening camera differs from the declared entrance')
            check((control.evaluated_get(dg).matrix_world.translation-center).length < tol*radius,'Wrong common origin')
        if last_camera:
            step=frame-last_camera[0]
            delta=(eye-last_camera[1]).length/step
            turn=math.degrees(last_camera[2].rotation_difference(rotation).angle)
            max_turn=max(max_turn,(min(turn,360.-turn)/step,frame))
            max_delta=max(max_delta,(delta,frame))
        last_camera=(frame,eye,rotation)
        for name, obj in tips.items():
            point=obj.evaluated_get(dg).matrix_world.translation
            error=(point-targets[name]).length
            check(math.isfinite(error), 'Invalid tip at '+str(frame)+' '+name)
            max_tip=max(max_tip,(error,frame,name))
            head=heads[name].evaluated_get(dg)
            if not head.hide_render and head.color[3]>.95:
                apex = head.matrix_world @ Vector((0,0,1))
                max_apex=max(max_apex,((apex-targets[name]).length,frame,name))
    if not args.quick:
        check(sum(n==13 for n in opening_counts)>=22 and min(opening_counts[:130])>=10, 'Opening names lost too soon')
        check(max(opening_counts[-29:])==0, 'Labels overlap numerical recall')
        report['readable_opening']={'peak':max(opening_counts),'at_peak_frames':sum(n==13 for n in opening_counts),'last_visible_frame':max(i+1 for i,n in enumerate(opening_counts) if n)}
    report.update(evaluated_frames=len(frames),fixed_tip_checks=len(frames)*len(tips),
                  max_tip_error=max_tip, max_visible_head_distance=max_apex,
                  card_projection=dict(max_count_frame=most_cards, first_last_count=card_flags),
                  minimum_height_in_radii=min_height,
                  max_camera_travel_per_frame=max_delta,max_camera_turn_deg_per_frame=max_turn)
    check(max_tip[0] < (.005 if report['provisional'] else .0001)*radius, 'Moved fixed tip '+str(max_tip))
    if max_apex[0] > .005*radius:
        report['notes'].append('Inspect the peak visible head distance during intentional growth or depth reveal.')
    if not args.quick:
        report['print_frames_720p']={word:len(frames_on_screen) for word,frames_on_screen in readable.items()}
        report['brief_prints']=[word for word,frames_on_screen in readable.items() if len(frames_on_screen)<15]


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--surface-only',action='store_true')
    parser.add_argument('--require-audio',action='store_true')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    started=time.monotonic()
    report={'mode':'sample' if opts.quick else 'full','scope':'surface' if opts.surface_only else 'scene','notes':[]}
    try:
        audit(opts,report)
    except Exception as exc:
        report.update(ok=False,error=str(exc))
        raise
    else:
        report['ok']=True
    finally:
        report['elapsed_s']=round(time.monotonic()-started,3)
        print('CHECK08 '+json.dumps(report,sort_keys=True,ensure_ascii=False),flush=True)
