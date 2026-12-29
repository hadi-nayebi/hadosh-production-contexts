"""Build the key-frame world and render the layout thumbnails.

Run: MESA_SHADER_CACHE_DISABLE=true python3.13 run.py [ids...] [--save]
Writes thumbs/KFnn_<mss.s>.png, measure.json (camera, text em, title-safe) and, with --save, keyframes.blend.
"""
import sys, os, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import scene_setup, kfw as K, geo as G, world as W, sets as S, frames as F

ROOT = K.ROOT


def tname(t):
    m, s = t.split(':')
    return '%s%s' % (m, s.replace('.', ''))


def render(f):
    F.reset()
    F.resolve(f)
    # near/far kept within the depth buffer's range: at 0.02/30000 the sky sphere at 24 km lost faces (dark triangles in the sky)
    clip = f.get('clip', (0.02, 15000.0) if f.get('room') else (0.2, 30000.0) if f['cam'][2] < 60 else (0.5, 60000.0))
    cam = K.set_camera(f['cam'], f['tgt'], f['lens'], clip=clip)
    f['fn'](f)
    R = clip[1] * 0.8
    W.colour_sky(f['cam'], R, dip=f.get('dip', 0.0), cool=f.get('cool', 0.0))
    hc = K.lin(f['haze'][0])
    K.apply_haze(f['cam'], hc, f['haze'][1])
    bpy.context.view_layer.update()
    out = os.path.join(ROOT, 'thumbs', 'KF%02d_%s.png' % (f['id'], tname(f['t'])))
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    info = K.cam_info(f['cam'], f['tgt'], f['lens'])
    texts = []
    for n in S.TXT:
        ob = bpy.data.objects.get(n)
        if ob is None or ob.hide_render:
            continue
        bb = K.bbox_px(ob)
        texts.append(dict(name=n, em_px=round(K.em_px(ob), 1), bbox=[round(v) for v in bb], safe=K.title_safe(bb), must=bool(ob.get('must'))))
    info['texts'] = [t for t in texts if t['must'] or not t['name'].startswith('w_')]
    info['file'] = os.path.basename(out)
    return info


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    ids = [int(a) for a in args] if args else [f['id'] for f in F.FRAMES]
    t0 = time.time()
    scene_setup.setup()
    W.build_all()
    S.build_all()
    print('built in %.1f s' % (time.time() - t0))
    mpath = os.path.join(ROOT, 'measure.json')
    M = json.load(open(mpath)) if os.path.exists(mpath) else {}
    for f in F.FRAMES:
        if f['id'] not in ids:
            continue
        t1 = time.time()
        info = render(f)
        M['KF%02d' % f['id']] = dict(t=f['t'], line=f['line'], **info)
        print('KF%02d %s done %.1f s  %s' % (f['id'], f['t'], time.time() - t1, [(t['name'], t['em_px'], t['safe']) for t in info['texts'] if t['must']]))
    json.dump(M, open(mpath, 'w'), indent=1)
    if '--save' in sys.argv:
        F.reset()
        # keep every key-frame camera as its own object for layout
        for f in F.FRAMES:
            F.resolve(f)
            cd = bpy.data.cameras.new('KF%02d' % f['id'])
            ob = bpy.data.objects.new('KF%02d_%s' % (f['id'], tname(f['t'])), cd)
            bpy.context.scene.collection.objects.link(ob)
            cd.lens = f['lens']; cd.sensor_width = 36
            ob.location = f['cam']
            from mathutils import Vector
            ob.rotation_euler = (Vector(f['tgt']) - Vector(f['cam'])).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.preferences.filepaths.save_version = 0      # no .blend1 backups
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'keyframes.blend'), compress=True)


main()
