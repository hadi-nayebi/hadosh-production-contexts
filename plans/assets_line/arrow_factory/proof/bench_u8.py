"""Arrow-factory proof bench (Blender side). ONE Blender process renders the same real U8 requests under several
setting variants and records, per frame, CPU-seconds (all threads) and wall seconds split into
  build  = python scene build (lib.build + post + object creation)   [t0 -> render call]
  render = Cycles path tracing + denoise                               [render call -> composite_pre]
  comp   = compositor (fog glow) + save                                [composite_pre -> render call returns]
Variants change ONLY render settings, never the scene: so output differences are the cost of the speed lever.

run (through blender_lock only):
  blender -b --disable-autoexec --python bench_u8.py -- <variants,comma> <set> <outdir>
  set = reveal:<names>   (U8 B082.5 reveal arrow layers, reqs-arrows.json + render_reveal_snap.post)
        tile:<names>     (U8 CP1 library tiles, libsnap/cp1_requests.json, --res/--samples as the live tickets use)
Writes <outdir>/<variant>/<name>.png and appends JSON lines to <outdir>/bench.jsonl.
"""
import sys, os, json, time
argv = sys.argv[sys.argv.index('--') + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
variants, setspec, OUTROOT = argv[0].split(','), argv[1], argv[2]
os.makedirs(OUTROOT, exist_ok=True)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'libsnap'))
sys.path.insert(0, os.path.dirname(HERE))  # arrow_factory/ for factory_speed
import bpy
# render_reveal_snap parses argv at import (req_path, out): give it harmless values
_sv = list(sys.argv)
sys.argv = ['blender', '--', os.path.join(HERE, 'reqs-arrows.json'), os.path.join(OUTROOT, '_rr')]
import render_reveal_snap as RR
sys.argv = _sv
import u08_render_core as RC
import factory_speed as FS

T = {}
def _mark(key):
    def h(*a, **k):
        T[key] = (time.perf_counter(), time.process_time())
    return h
for hk, key in (('render_pre', 'rpre'), ('composite_pre', 'cpre'), ('composite_post', 'cpost'), ('render_post', 'rpost')):
    lst = getattr(bpy.app.handlers, hk, None)
    if lst is not None: lst.append(_mark(key))

class _RenderOps:
    def __init__(s, real, variant): s.real, s.variant = real, variant
    def render(s, **kw):
        FS.apply(bpy.context.scene, s.variant)
        T['call'] = (time.perf_counter(), time.process_time())
        r = s.real.render(**kw)
        T['ret'] = (time.perf_counter(), time.process_time())
        return r
    def __getattr__(s, a): return getattr(s.real, a)
class _Ops:
    def __init__(s, variant): s.render = _RenderOps(bpy.ops.render, variant)
    def __getattr__(s, a): return getattr(bpy.ops, a)
class _Bpy:
    def __init__(s, variant): s.ops = _Ops(variant)
    def __getattr__(s, a): return getattr(bpy, a)

kind, names = setspec.split(':', 1); names = names.split(',')
if kind == 'reveal':
    reqs = {r['name']: r for r in json.load(open(os.path.join(HERE, 'reqs-arrows.json')))}
    lib = RR.lib
else:
    reqs = {r['name']: r for r in json.load(open(os.path.join(HERE, 'libsnap', 'cp1_requests.json')))}
    import u08_lib_assemble as LA
    lib = LA.load(os.path.join(HERE, 'libsnap', 'u08_scene_lib.json'))

for v in variants:
    out = os.path.join(OUTROOT, v); os.makedirs(out, exist_ok=True); RC.OUT = out
    RC.bpy = _Bpy(v)
    for nm in names:
        req = json.loads(json.dumps(reqs[nm])); T.clear()
        if kind == 'tile':
            req['camera']['samples'] = 12
        t0 = (time.perf_counter(), time.process_time())
        shot, tl = lib.build(req)
        if kind == 'reveal': RR.post(shot, req.get('post'))
        if kind == 'tile': shot['res'] = [640, 360]
        RC.build(shot)
        t1 = (time.perf_counter(), time.process_time())
        FS.purge_orphans()
        c = T.get('cpre', T.get('ret'))
        rec = {'variant': v, 'set': kind, 'name': nm, 'res': shot['res'], 'samples': shot['samples'],
               'denoise': bool(shot.get('denoise')), 'glow_mix': shot.get('glow_mix'),
               'wall': round(t1[0] - t0[0], 2), 'cpu': round(t1[1] - t0[1], 2),
               'build_wall': round(T['call'][0] - t0[0], 2), 'build_cpu': round(T['call'][1] - t0[1], 2),
               'render_wall': round(c[0] - T['call'][0], 2), 'render_cpu': round(c[1] - T['call'][1], 2),
               'comp_wall': round(T['ret'][0] - c[0], 2), 'comp_cpu': round(T['ret'][1] - c[1], 2),
               'border': FS.LAST.get('border'), 'at': time.strftime('%F %T')}
        open(os.path.join(OUTROOT, 'bench.jsonl'), 'a').write(json.dumps(rec) + '\n')
        print('BENCH', json.dumps(rec), flush=True)
print('BENCH DONE', flush=True)
