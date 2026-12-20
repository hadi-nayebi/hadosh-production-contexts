"""Arrow factory persistent render worker (Blender side). ONE Blender process, started through blender_lock by
factory.py, drains every spec in a job dir: builds each spec's scene ONCE, then per frame only moves the camera,
re-aims the suns and writes per-object alpha/grow (custom props; no shader rebuild), with persistent render data so
Cycles keeps BVH/shaders between frames, and a content-hash frame cache so a held camera never renders twice.

run (factory.py does this; never call Blender outside the lock):
  blender -b --disable-autoexec --python factory_worker.py -- <jobdir> <prio> [--selftest]
jobdir/*.json specs are processed oldest first; progress -> jobdir/<spec>.progress.json; a finished spec moves to
jobdir/done/. Between frames the worker yields the slot (exit 75, factory.py re-queues it behind the waiters) if a
strictly higher-priority ticket waits, or we held the slot past one 20 min quantum while any same-priority
ticket waits, however fresh (quantum on the holder; see factory_spec.should_yield).
"""
import sys, os, json, time, glob, shutil
argv = sys.argv[sys.argv.index('--') + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import factory_core as FC, factory_spec as FSP, factory_speed as FS

JOBDIR, MYPRIO = argv[0], argv[1]
QDIR = os.path.join(os.path.dirname(HERE), 'blender.queue')
CACHE = os.path.join(HERE, 'cache')
CODE = FSP.code_hash([os.path.join(HERE, f) for f in ('factory_core.py', 'factory_spec.py', 'factory_speed.py')])
HELD_SINCE = time.time()
DEFAULT_PROFILE = 'fast'   # parity passed 2026-12-20 proof (see DIAGNOSIS.md): border-crop diff mean|d|<=0.089, 5.7x CPU on b825 frames
os.makedirs(CACHE, exist_ok=True); os.makedirs(os.path.join(JOBDIR, 'done'), exist_ok=True)

def log(**k):
    k['at'] = time.strftime('%F %T'); line = json.dumps(k)
    print('FACTORY', line, flush=True); open(os.path.join(JOBDIR, 'worker.jsonl'), 'a').write(line + '\n')

def _swing_pts(pts, pts2, swing):
    if not pts2 or swing <= 0: return pts
    return [[a + (b - a) * swing for a, b in zip(p, q)] for p, q in zip(pts, pts2)]

def regrow(ob, o, grow, swing=0.0):
    """Re-make an arrow object's mesh at a new grow/swing fraction (only objects that changed)."""
    import bmesh
    bm = bmesh.new()
    if o['kind'] == 'arrow':
        r = o.get('r', 0.014)
        FC._polyarrow(bm, _swing_pts(o['pts'], o.get('pts2'), swing), r, None if o.get('nohead') else o.get('head', [r * 9, r * 3.2]), grow)
    elif o['kind'] == 'arrows':
        for it in o['items']:
            r = it.get('r', o.get('r', 0.014))
            FC._polyarrow(bm, _swing_pts(it['pts'], it.get('pts2'), swing), r, None if it.get('nohead', o.get('nohead')) else it.get('head', o.get('head', [r * 9, r * 3.2])), grow * it.get('grow', 1.0))
    else:
        bm.free(); return
    for f in bm.faces: f.smooth = True
    old = ob.data; me = bpy.data.meshes.new(old.name); bm.to_mesh(me); bm.free()
    for m in old.materials: me.materials.append(m)
    ob.data = me; bpy.data.meshes.remove(old)

def run_spec(path):
    spec = json.load(open(path)); errs = FSP.validate(spec)
    if errs:
        log(event='spec-invalid', spec=os.path.basename(path), errors=errs); shutil.move(path, os.path.join(JOBDIR, 'done', os.path.basename(path) + '.invalid')); return 'invalid'
    r = spec.get('render', {}); profile = r.get('profile', DEFAULT_PROFILE); out = spec['out']; os.makedirs(out, exist_ok=True)
    prog_p = path + '.progress.json'
    done = set(json.load(open(prog_p)).get('done', [])) if os.path.exists(prog_p) else set()
    frames = [f for f in FSP.frame_list(spec['frames']) if f not in done]
    t_b0 = time.perf_counter(); c_b0 = time.process_time()
    sc, cam, suns = FC.scene_setup(r)
    base = os.path.dirname(os.path.abspath(path)); objs = {}
    for o in spec['objects']:
        objs[o['id']] = FC.build_object(o, base)
    static = FSP.static_hash(spec, CODE)
    if spec.get('save_blend'):   # inspection snapshot only; the JSON spec stays the source of truth
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(spec['save_blend']), compress=True, copy=True)
    log(event='spec-start', spec=spec['name'], frames=len(frames), objects=len(objs), build_s=round(time.perf_counter() - t_b0, 2),
        build_cpu=round(time.process_time() - c_b0, 2), profile=profile)
    cur_grow = {i: (o.get('grow', 1.0), o.get('swing', 0.0)) for i, o in ((o['id'], o) for o in spec['objects'])}
    base_loc = {i: tuple(objs[i].location) for i in objs}
    projf = open(os.path.join(out, spec['name'] + '.proj.jsonl'), 'a')
    for f in frames:
        aged = os.path.exists(os.path.join(os.path.dirname(HERE), 'blender.aged', '%d.json' % os.getppid()))
        why = FSP.should_yield(QDIR, MYPRIO, HELD_SINCE, time.time(), min_hold_s=1200 if aged else 120)  # aged-in slot: keep the 20-min turn
        if why:
            log(event='yield', spec=spec['name'], at_frame=f, why=why); projf.close(); return 'yield'
        t0 = time.perf_counter(); c0 = time.process_time()
        ck = FSP.camera_at(spec['camera'], f); FC.place_camera(cam, suns, ck)
        states = {}
        for o in spec['objects']:
            st = FSP.object_state(o, f, ck['eye']); states[o['id']] = st; ob = objs[o['id']]
            ob['fa_alpha'] = st['alpha']; ob.hide_render = st['alpha'] <= 0.001
            ob.location = [b + m for b, m in zip(base_loc[o['id']], st['move'])]
            if o['kind'] in ('arrow', 'arrows') and (abs(st['grow'] - cur_grow[o['id']][0]) > 1e-4 or abs(st['swing'] - cur_grow[o['id']][1]) > 1e-4):
                regrow(ob, o, st['grow'], st['swing']); cur_grow[o['id']] = (st['grow'], st['swing'])
            if hasattr(ob, 'update_tag'): ob.update_tag()
        key = FSP.frame_key(static, ck, states)
        dst = os.path.join(out, '%s-f%04d.png' % (spec['name'], f)); cached = os.path.join(CACHE, key + '.png')
        hit = os.path.exists(cached)
        if hit:
            shutil.copyfile(cached, dst)
        else:
            sc.frame_set(f)   # constraints (card Track-To) evaluate
            FS.apply(sc, profile)
            sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
            try: shutil.copyfile(dst, cached)
            except Exception: pass
        pj = {'f': f}
        for nm, pt in spec.get('proj', {}).items():
            p = world_to_camera_view(sc, cam, Vector(pt)); pj[nm] = [round(p.x, 6), round(p.y, 6), round(p.z, 4)]
        projf.write(json.dumps(pj) + '\n'); projf.flush()
        done.add(f); json.dump({'done': sorted(done)}, open(prog_p, 'w'))
        log(event='frame', spec=spec['name'], f=f, cache=hit, wall=round(time.perf_counter() - t0, 2), cpu=round(time.process_time() - c0, 2),
            border=FS.LAST.get('border'))
    projf.close()
    shutil.move(path, os.path.join(JOBDIR, 'done', os.path.basename(path)))
    if os.path.exists(prog_p): shutil.move(prog_p, os.path.join(JOBDIR, 'done', os.path.basename(prog_p)))
    log(event='spec-done', spec=spec['name']); return 'done'

def main():
    while True:
        specs = sorted(p for p in glob.glob(os.path.join(JOBDIR, '*.json')) if not p.endswith('.progress.json'))
        if not specs:
            log(event='idle-exit'); return 0
        res = run_spec(specs[0])
        FS.purge_orphans()
        if res == 'yield': return 75

if __name__ == '__main__':
    rc = main(); sys.stdout.flush(); os._exit(rc)
