"""Blender 4.3.2. Read-only checks of a candidate single scene, or pinned source measurements.
The CSV is a comparison target. It must never supply poses to the production build.
"""
import bpy
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

records = Path(__file__).resolve().parent / 'records'
parser = argparse.ArgumentParser()
parser.add_argument('--reference', choices=[5,6,7,8], type=int,
                    help='Historical measurement check only. Never counts as a chapter pass.')
opts = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
scene = bpy.context.scene
ref = opts.reference
legacy = {5:0, 6:2808, 7:5154, 8:8314}
if ref:
    meta = json.loads((records / ('native-%02d.json' % ref)).read_text())
    with open(bpy.data.filepath, 'rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != meta['sha256']:
            raise ValueError('Unknown reference scene')
    offset, count = legacy[ref], meta['frames']
else:
    offset, count = 0, 11608


def require(v, why):
    if not v:
        raise ValueError(why)


def close(a, b, limit, label):
    require(abs(a - b) <= limit, '%s at %.2f, got %r, expected %r' % (label, current, a, b))


def check_tree(tree, visited):
    if not tree or tree.as_pointer() in visited:
        return
    visited.add(tree.as_pointer())
    for node in tree.nodes:
        if node.type == 'GROUP':
            check_tree(node.node_tree, visited)
        require(node.type not in {'MOVIECLIP','IMAGE'}, 'Inspect external compositor picture input')
        if node.type == 'R_LAYERS':
            require(node.scene is None or node.scene == scene, 'Other scene in compositor')


require(scene.frame_start == 1 and scene.frame_end == count, 'Wrong timeline length for this test')
require(scene.render.fps / scene.render.fps_base == 30, 'Expected 30 fps')
require((scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage) == (1280,720,100),
        'Use full resolution')
require(scene.render.pixel_aspect_x == scene.render.pixel_aspect_y, 'Square pixels')
if not ref:
    require(len(bpy.data.scenes) == 1, 'Only one scene allowed')
    require(len([o for o in bpy.data.objects if o.type == 'CAMERA']) == 1, 'Only one camera object allowed')
    require(len(bpy.data.cameras) == 1, 'Only one camera datablock allowed')
    require(not any(m.camera for m in scene.timeline_markers), 'Remove camera switch markers')
    if scene.sequence_editor:
        require(all(s.type == 'SOUND' for s in scene.sequence_editor.sequences_all), 'Picture strips are prohibited')
    if scene.use_nodes:
        check_tree(scene.node_tree, set())
    require(all(i.source not in {'SEQUENCE','MOVIE'} for i in bpy.data.images), 'Motion plates are prohibited')
    require(scene.render.frame_map_old == scene.render.frame_map_new, 'Camera clock has been remapped')

cam = scene.camera
require(cam is not None, 'No camera')
identity = (cam.as_pointer(), cam.data.as_pointer())
dg = bpy.context.evaluated_depsgraph_get()
observed = 0
native = 0
bridge = 0
initial_clip = None
last_vector = None
last_target = None
last_time = None
last_drift = None
worst_rate_error = 0.0
worst_change_error = 0.0


def evaluate(f):
    frame = int(f)
    scene.frame_set(frame, subframe=f-frame)
    now = scene.camera
    require(now is not None and (now.as_pointer(),now.data.as_pointer()) == identity, 'Camera swap at ' + str(f))
    obj = now.evaluated_get(dg)
    mat = obj.matrix_world.normalized()
    data = obj.data
    require(data.sensor_fit in ('AUTO','HORIZONTAL') and data.type == 'PERSP', 'Projection at ' + str(f))
    require(not data.dof.use_dof, 'Unexpected depth of field at ' + str(f))
    vector = [mat[i][j] for i in range(3) for j in range(4)] + [data.lens,data.sensor_width,data.shift_x,data.shift_y]
    return vector, (data.clip_start,data.clip_end)


fields = ['m%d%d'%(i,j) for i in range(3) for j in range(4)] + ['lens_mm','width_mm','shift_x','shift_y']
limits = [1e-5]*12 + [1e-4,1e-4,1e-6,1e-6]
with (records / 'camera-reference.csv').open(newline='') as file:
    for row in csv.DictReader(file):
        if ref and int(row['legacy_unit']) != ref:
            continue
        current = float(row['chapter_time_frame'])
        value, clip = evaluate(current-offset)
        if initial_clip is None:
            initial_clip = clip
        if not ref:
            require(clip == initial_clip, 'Clipping plane reset at ' + str(current))
        else:
            require(clip == (float(row['clip_start']),float(row['clip_end'])), 'Reference clip planes changed')
        target = [float(row[k]) for k in fields]
        for x,y,t,k in zip(value,target,limits,fields):
            close(x,y,t,k)
        if last_time is not None:
            dt = current-last_time
            drift = [((a-b)-(c-d))/dt for a,b,c,d in zip(value,last_vector,target,last_target)]
            for err,t,k in zip(drift,limits,fields):
                close(err,0,2*t/dt,'Rate drift ' + k)
            worst_rate_error = max(worst_rate_error,*map(abs,drift[:12]))
            if last_drift is not None:
                worst_change_error = max(worst_change_error,*(abs(v-w) for v,w in zip(drift[:12],last_drift[:12])))
            last_drift = drift
        last_time,last_vector,last_target = current,value,target
        observed += 1
        native += int(current.is_integer())
        if not ref and current in (2808,5154,8314):
            for part in (0.25,0.5,0.75):
                between, planes = evaluate(current+part)
                require(planes == initial_clip, 'Clip changes in boundary')
                for x,y,t,k in zip(between,target,limits,fields):
                    close(x,y,t,'Bridge %.2f, '%part+k)
                bridge += 1
require(observed == count + (30 if ref else 120) and native == count, 'Incomplete sampling')
if ref:
    print('PASS • historical measurements only', ref, observed)
else:
    require(bridge == 9, 'Missing transition subframes')
    print('PASS • camera structural and sampled motion checks',observed,bridge)
    print('Max matrix rate error, max successive change in rate error',worst_rate_error,worst_change_error)
    print('Still required: curve inspection, projection, visibility, clipping, indirect cuts and full-speed film review.')
