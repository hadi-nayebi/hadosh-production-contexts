"""Check either side of the Unit 7 to 8 join against the evaluated B079 export.

    blender -b --factory-startup --disable-autoexec -t 2 <scene.blend> \
        --python-exit-code 1 -P seam.py -- <continuity.json>

Open the Unit 8 scene to check its first three frames, or the Unit 7 scene
to check its last three. Both modes read only. The SEAM08 line contains JSON.
Pixel positions use the upper left of the 1280 × 720 frame as the origin.
"""
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import wave

import bpy
from mathutils import Matrix, Vector


def check(condition, message):
    if not condition:
        raise ValueError(message)


def difference(a, b):
    check(len(a) == len(b), 'Dimension mismatch')
    return max(abs(x-y) for x,y in zip(a,b))


def matrix_error(a,b):
    return max(difference(r,s) for r,s in zip(a,b))


def pixels(projection, point):
    clip = projection @ point.to_4d()
    check(clip.w > 0, 'Point behind camera')
    return (640*(1+clip.x/clip.w), 360*(1-clip.y/clip.w))


def pixel_box(projection, obj):
    corners = [pixels(projection,obj.matrix_world @ Vector(v)) for v in obj.bound_box]
    xs,ys = zip(*corners)
    return [min(xs),min(ys),max(xs),max(ys)]


def audio_clock(scene, outgoing):
    editor = scene.sequence_editor
    tracks = [t for t in editor.sequences_all if t.type == 'SOUND' and not t.mute] if editor else []
    check(len(tracks) == 1, 'Expected one active mix')
    track = tracks[0]
    check(track.frame_final_start == 1 and track.frame_final_end == scene.frame_end+1
          and track.frame_start == 1 and track.frame_offset_start == 0, 'Shifted audio strip')
    sound = track.sound
    data = bytes(sound.packed_file.data) if sound.packed_file else Path(bpy.path.abspath(sound.filepath)).read_bytes()
    with wave.open(io.BytesIO(data),'rb') as stream:
        channels, size, rate, count, codec, _ = stream.getparams()
        check((channels, rate, count, codec) == (2,48000,scene.frame_end*1600,'NONE'),
              'Expected 1,600 stereo PCM samples per picture')
        if outgoing:
            stream.setpos(count-rate)
        edge = stream.readframes(rate)
    width = size*channels
    samples = range(rate-1,-1,-1) if outgoing else range(rate)
    zeros = 0
    for i in samples:
        if any(edge[i*width:(i+1)*width]):
            break
        zeros += 1
    return dict(sample_rate=rate, channels=channels, bits=size*8,
                samples_per_channel=count, samples_per_picture=1600,
                zero_samples_at_cut_up_to_one_second=zeros,
                packed=bool(sound.packed_file), sha256=hashlib.sha256(data).hexdigest())


def inspect(scene, pose, frame, outgoing):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    objects = {o.name:o.evaluated_get(dg) for o in scene.objects}
    failures = []
    peaks = {}
    growth = None

    def observe(key, error, limit, label):
        check(math.isfinite(error), 'Nonfinite '+key)
        if key not in peaks or error > peaks[key]['error']:
            peaks[key] = dict(error=error, item=label, limit=limit)
        if error > limit:
            failures.append(key+' '+label)

    def visible(name):
        obj = objects.get(name)
        check(obj and not obj.hide_render and obj.visible_camera, 'Missing or hidden '+name)
        return obj

    def point(name, obj, expected, limit=1e-4):
        observe(name, (obj.matrix_world.translation-expected).length,limit,obj.name)

    def appearance(obj, row, radius):
        scale = obj.matrix_world.to_scale()
        observe('radius_world', difference(scale[:2],[radius]*2),1e-5,obj.name)
        observe('rgba_linear', difference(obj.color,row['color']),.001,obj.name)

    camera = scene.camera.evaluated_get(dg)
    optics = camera.matrix_world.normalized()
    target = pose['camera']
    data = camera.data
    # AUTO and HORIZONTAL yield the same gate for this landscape frame.
    check(data.type == 'PERSP' and data.sensor_fit in ('AUTO','HORIZONTAL')
          and target['sensor_fit'] in ('AUTO','HORIZONTAL'), 'Incompatible gate')
    observe('camera_optical_matrix',matrix_error(optics,Matrix(target['world']).normalized()),
            1e-5,'camera')
    observe('lens_sensor_mm',difference([data.lens,data.sensor_width],
            [target['lens'],target['sensor_width']]),1e-4,'camera')
    observe('shift',difference([data.shift_x,data.shift_y],target['shift']),1e-6,'camera')
    projection = camera.calc_matrix_camera(dg,x=1280,y=720) @ optics.inverted()
    origin = Vector(pose['origin'])
    point('hub_world',objects['Hub | common'],origin)
    if not outgoing:
        atlas = objects['ATLAS • Concept sphere']
        point('hub_world',atlas,origin)
        point('hub_world',objects['Origin | apparent to distant'],origin)
        observe('shell_radius',difference(atlas.matrix_world.to_scale(),[pose['radius']]*3),
                1e-5,'sphere')
    else:
        observe('shell_radius',abs(objects['Hub | common']['shared_radius']-pose['radius']),
                1e-5,'sphere')
    # The last Unit 7 profile is tip-parented (Z from -1 to 0). The shared
    # Unit 8 mesh is base-parented (Z from 0 to 1). Compare real cap centers.
    inherited = {(o['concept_id'],o.name.split(' • ')[-1]):o.name for o in objects.values()
                 if 'concept_id' in o and o.name.endswith((' • head',' • shaft'))}
    for key,row in pose['active'].items():
        def segment(kind):
            name = inherited[key,kind] if outgoing else 'Concept | '+key+' · '+kind
            return visible(name)
        shaft,head = segment('shaft'),segment('head')
        tip = Vector(row['tip'])
        if not outgoing:
            point('fixed_tip_world',objects['Tip | '+key],tip)
        point('tail_world',shaft,origin)
        appearance(shaft,row,row['shaft_radius'])
        appearance(head,row,row['head_radius'])
        zs = [v.co.z for v in head.data.vertices]
        apex = head.matrix_world @ Vector((0,0,max(zs)))
        neck = head.matrix_world @ Vector((0,0,min(zs)))
        observe('head_length_world',abs((apex-neck).length-row['head_length']),1e-5,key)
        observe('neck_world',(neck-shaft.matrix_world @ Vector((0,0,1))).length,1e-4,key)
        observe('apex_world',(apex-tip).length,1e-4,key)
        observe('direction',difference((apex-origin).normalized(),row['unit_vector']),1e-5,key)
        observe('tip_px',math.dist(pixels(projection,apex),row['pixel']),.1,key)
    for key,row in pose['labels'].items():
        font = visible(('Type | end ' if outgoing else 'Inherit | ')+key)
        check(font.type == 'FONT' and font.data.body == row['text'], 'Incorrect label '+key)
        check(Path(font.data.font.filepath).name == row['font'], 'Incorrect font '+key)
        observe('label_rgba',difference(font.color,row['color']),.001,key)
        observe('label_bbox_px',difference(pixel_box(projection,font),row['bbox']),.5,key)
        observe('label_world',matrix_error(font.matrix_world,row['world']),1e-5,key)
    for row in pose['seeds']:
        obj = visible(row['name'])
        point('seed_tail_world',obj,origin)
        end = obj.matrix_world @ Vector((0,0,1))
        # Unit 7 R2 families07.py schedules the final launch (25) to
        # finish ON frame 2560. Its angular bearing stays fixed. Its tip
        # advances and the shaft settles to its final radius and opacity.
        reaches_cut = outgoing and pose['frame']==2560 and obj.name=='Seed 25'
        if reaches_cut:
            scale = obj.matrix_world.to_scale()
            growth = [(end-origin).length, scale.x, obj.color[3]]
            observe('last_seed_direction',difference((end-origin).normalized(),
                    (Vector(row['tip'])-origin).normalized()),1e-5,obj.name)
            observe('last_seed_tint',difference(obj.color[:3],row['color'][:3]),.001,obj.name)
            observe('last_seed_radial_symmetry',abs(scale.x-scale.y),1e-5,obj.name)
        if not reaches_cut or frame == pose['frame']:
            appearance(obj,row,row['radius'])
            observe('seed_tip_world',(end-Vector(row['tip'])).length,1e-4,obj.name)
    for row in pose['glow']:
        obj = visible(row['name'])
        point('glow_world',obj,origin)
        appearance(obj,row,row['scale'][0])
        observe('glow_scale',difference(obj.matrix_world.to_scale(),row['scale']),1e-5,obj.name)
    return dict(frame=frame, maxima=peaks, failures=failures, last_seed=growth)


def audit(report):
    raw = Path(sys.argv[sys.argv.index('--')+1]).read_bytes()
    pose = json.loads(raw)['next_entrance']
    counts = {k:len(pose[k]) for k in ('active','labels','seeds','glow')}
    check(counts == dict(active=13,labels=11,seeds=28,glow=6), 'Incomplete B079 record')
    check(set(pose['labels']) == set(pose['active'])-{'glass','water'} and
          len({item['name'] for item in pose['seeds']}) == 28, 'Incorrect inherited IDs')
    scene = bpy.context.scene
    outgoing = 'ATLAS • Concept sphere' not in scene.objects
    render = scene.render
    check(render.fps/render.fps_base == pose['fps'] == 30 and pose['sample_rate'] == 48000
          and scene.frame_start == 1 and scene.frame_step == 1, 'Incompatible scene clock')
    check([render.resolution_x,render.resolution_y] == pose['resolution'] == [1280,720]
          and render.pixel_aspect_x == render.pixel_aspect_y, 'Incompatible framing')
    check(scene.world.name == pose['world'], 'Unexpected world')
    cut = pose['frame']
    if outgoing:
        check(scene.frame_end == cut, 'Incorrect outgoing frame')
    else:
        check(not scene.get('entrance_provisional',True), 'Unit 8 still has a provisional entrance')
    frames = range(cut-2,cut+1) if outgoing else range(1,4)
    report.update(unit=7 if outgoing else 8, counts=counts,
                  reference_sha256=hashlib.sha256(raw).hexdigest(),
                  last_07_frame=cut, first_08_frame_in_pair=cut+1,
                  cut_sample_zero_based=cut*1600, cut_seconds=cut/30,
                  reference_last_voice_end_s=pose['last_voice_end_s'],
                  audio=audio_clock(scene,outgoing), frames=[])
    for frame in frames:
        report['frames'].append(inspect(scene,pose,frame,outgoing))
    if outgoing and cut==2560:
        a,b,c = [f['last_seed'] for f in report['frames']]
        check(0<a[0]<b[0]<c[0] and a[1]>b[1]>c[1]>0 and 1>=a[2]>b[2]>c[2]>0,
              'Final seed must advance and settle through the cut')
    check(not any(f['failures'] for f in report['frames']), 'One or more carry values changed')


if __name__ == '__main__':
    result = {'ok':False}
    try:
        audit(result)
        result['ok'] = True
    except Exception as exc:
        result['error'] = str(exc)
        raise
    finally:
        print('SEAM08 '+json.dumps(result,ensure_ascii=False,allow_nan=False),flush=True)
