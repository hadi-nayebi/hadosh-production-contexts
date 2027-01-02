"""Comparison-only seam metrology for Blender 4.3.2, on a reopened chapter.

Run from the chapter root with the native scene as the input file.
blender -b --factory-startup --disable-autoexec -t 1 Chapter-2.blend \
    --python-exit-code 1 -P camera/anchors.py -- /tmp/anchor_report.json

The fixture contains screen coordinates from four independently hash-checked
reference scenes. Neither this module nor that fixture participates in builds.
"""
from pathlib import Path
import hashlib
import json
import math
import sys
import time

import bpy
from mathutils import Vector

Z = Vector((0.,0.,1.))
HOMES = ('castle', 'cave', 'palace', 'hut', 'fortress', 'villa', 'cottage',
         'cabin', 'mansion', 'bungalow', 'townhouse', 'high-rise')
LIMIT = .1


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def fingerprint(path):
    with open(path,'rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()


def inspect(scene, cam, optics, edge, frame, baseline, dg):
    scene.frame_set(int(frame), subframe=frame-int(frame))
    require(scene.camera == cam and scene.camera.data == optics, 'Camera changed')
    view = cam.evaluated_get(dg)
    transform = view.matrix_world.normalized()
    lens = view.data
    require(lens.type=='PERSP' and lens.sensor_width==36 and lens.sensor_fit=='HORIZONTAL',
            'Unexpected projection')
    require(abs(lens.clip_start-.0001) < 1.e-8 and lens.clip_end == 145,
            'Unexpected clip planes')
    path = [v for row in transform for v in row]+[lens.lens,lens.shift_x,lens.shift_y]
    labels = {}
    points = {}
    depths = []

    def obj(name):
        ob = scene.objects[name].evaluated_get(dg)
        require(ob.visible_camera and not ob.hide_render and not ob.hide_viewport,
                'Hidden landmark '+name+' at '+str(frame))
        return ob

    def project(name, point):
        # Subtract the origin before dot products to preserve precision for
        # camera-mounted lettering that may be 0.02 units from the eye.
        local = [sum(transform[j][i]*(point[j]-transform[j][3]) for j in range(3))
                 for i in range(3)]
        d = -local[2]
        require(lens.clip_start < d < lens.clip_end, 'Clipped '+name)
        scale = 1280*lens.lens/(lens.sensor_width*d)
        points[name] = (640-1280*lens.shift_x+scale*local[0],
                        360+1280*lens.shift_y-scale*local[1])
        depths.append(d)

    def box(name, ob):
        project(name+'/pivot',ob.matrix_world.translation)
        for i, corner in enumerate(ob.bound_box):
            project(name+'/'+str(i),ob.matrix_world @ Vector(corner))

    family = {2808:'boat.',5154:'home.',8314:'concept.'}[edge]
    expected = {key.split('/')[0] for key in baseline['keys'] if key.startswith(family)}
    live = {ob['identity'] for ob in scene.objects if ob.get('part')=='head'
            and ob.get('identity','').startswith(family) and not ob.hide_render}
    require(live==expected, 'Unexpected population '+str(live^expected))
    for name in expected:
        head = obj('arrow/'+name+'/head')
        shaft = obj('arrow/'+name+'/shaft')
        project(name+'/apex',head.matrix_world.translation)
        project(name+'/neck',head.matrix_world @ -Z)
        project(name+'/tail',shaft.matrix_world.translation)
    if edge==5154:
        for index, name in enumerate(HOMES):
            for layer in ('rim','line','gold','detail'):
                box('drawing.'+name+'/'+layer,obj('Home %02d | '%index+layer))
    if edge==8314:
        for ob in scene.objects:
            if ob.name.startswith('Type | end ') and not ob.hide_render:
                name = ob.name[len('Type | end '):]
                label = obj(ob.name)
                labels[name] = label.data.body
                box('label.'+name,label)
        for i in range(28):
            line = obj('Seed %02d'%i)
            project('seed.%02d/tail'%i,line.matrix_world.translation)
            project('seed.%02d/tip'%i,line.matrix_world @ Z)
        for i, name in enumerate(['One common origin']+['Origin light %d'%n for n in range(5)]):
            glow = obj(name)
            project('glow.%d/pivot'%i,glow.matrix_world.translation)
            project('glow.%d/extent'%i,glow.matrix_world @ Z)
    require(labels==baseline['text'], 'Label mismatch at '+str(frame))
    require(set(points)==set(baseline['keys']), 'Missing or additional landmarks')
    return path, points, min(depths), max(depths)


def target(reference, frame):
    a, b = reference['samples'][str(float(frame))]
    return a, dict(zip(reference['keys'],zip(b[::2],b[1::2])))


def compare(scene, edge, reference):
    camera = scene.camera
    body = camera.data
    depsgraph = bpy.context.evaluated_depsgraph_get()
    probes = {}
    matrix_error = optical_error = 0
    groups = {}
    residual = {}
    depths = []
    place = {}
    for offset in range(-8,13):
        frame = edge+offset*.25
        path, points, near, far = inspect(scene,camera,body,edge,frame,reference,depsgraph)
        probes[frame] = points
        depths.extend([near,far])
        # Historical shots had no shared bridge. Compare each new fractional
        # pose to the two known endpoints, interpolating the projected points.
        if edge < frame < edge+1:
            a, start = target(reference,edge)
            b, end = target(reference,edge+1)
            t = frame-edge
            view = [(1-t)*x+t*y for x,y in zip(a,b)]
            expected = {k:tuple((1-t)*x+t*y for x,y in zip(start[k],end[k])) for k in start}
        else:
            view, expected = target(reference,frame)
        matrix_error = max(matrix_error,max(abs(a-b) for a,b in zip(path[:16],view[:16])))
        optical_error = max(optical_error,max(abs(a-b) for a,b in zip(path[16:],view[16:])))
        for name, point in points.items():
            delta = math.dist(point,expected[name])
            label = name.split('.')[0]
            if label not in groups or groups[label]['max_px'] < delta:
                groups[label] = dict(max_px=delta, name=name, frame=frame)
            residual.setdefault(name,[]).append(tuple(x-y for x,y in zip(point,expected[name])))
    for name, values in residual.items():
        for a,b in zip(values,values[1:]):
            drift = math.dist(a,b)
            if drift > place.get('max_residual_change_px',-1):
                place = dict(item=name,max_residual_change_px=drift)
    peak = max(v['max_px'] for v in groups.values())
    report = dict(samples=len(probes), historic_samples=18, interpolated_bridges=3,
                  projected_per_sample=len(reference['keys']), camera_matrix=matrix_error,
                  camera_optics=optical_error, depth_range=[min(depths),max(depths)],
                  max_by_family=groups, **place)
    report['accepted'] = peak <= LIMIT and matrix_error<=1e-5 and optical_error<=1e-6
    return report


def run(scene):
    targets = Path(__file__).resolve().with_name('anchor_targets.json')
    source = json.loads(targets.read_text())
    render = scene.render
    require((render.resolution_x, render.resolution_y, render.resolution_percentage)
            == (1280,720,100), 'Expected full 720p')
    require(len(bpy.data.cameras)==1 and not any(m.camera for m in scene.timeline_markers),
            'Camera changes prohibited')
    start = time.perf_counter()
    report = dict(scene_sha256=fingerprint(bpy.data.filepath), baseline_sha256=fingerprint(targets),
                  pixel_tolerance=LIMIT, reference_sha256=source['source_sha256'], joins={})
    for entry, reference in source['probes'].items():
        report['joins'][entry] = compare(scene,int(entry),reference)
    report['seconds'] = round(time.perf_counter()-start,3)
    return report


if __name__=='__main__':
    result = run(bpy.context.scene)
    text = json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    print(text)
    if '--' in sys.argv:
        Path(sys.argv[sys.argv.index('--')+1]).write_text(text)
    require(all(entry['accepted'] for entry in result['joins'].values()),
            'Projection exceeded the camera or landmark limits')
