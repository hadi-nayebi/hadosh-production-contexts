# CYCLES-LEAN + NATIVE-BENCH: one Blender session, all on /tmp COPIES, never saves a production file.
# blender -b --factory-startup -t 2 -P native_bench.py -- OUTDIR
# Steps: (A) measure compositor Gaussian blur kernel (impulse) -> calibrate bloom sizes
#        (B) Unit 6 lean copy: strip baked grid/axis objects, light reference + Cycles (converted) at 300/1500/1950
#        (C) Unit 3 / Unit 4 full Cycles with the same preset + speed settings, 3 frames each
import bpy, sys, os, time, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
KIT = os.path.join(PROJ, 'kit'); sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(PROJ, 'unit5-ravi-v1', 'work', 'project'))
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
REP = dict(started=time.strftime('%H:%M:%S'))
def save():
    json.dump(REP, open(os.path.join(OUT, 'native-bench.json'), 'w'), indent=1)
def rss():
    try:
        for l in open('/proc/self/status'):
            if l.startswith('VmRSS'): return int(l.split()[1]) // 1024
    except Exception: return None

import render_preset as RP

def speed_settings(scene):
    """Professional speed settings (Blender 4.3 manual, Cycles > Performance and Light Paths), same for every unit:
    persistent data (re-use BVH/sync between animation frames), no spatial splits (faster BVH build for simple
    geometry), one tile at 720p (tiling only saves memory), caustics off, light tree off when scene has no lights.
    Bounces/samples stay the Unit 1 preset (max_bounces 0, transparent 5, 3 samples)."""
    r = scene.render; c = scene.cycles
    r.use_persistent_data = True
    c.debug_use_spatial_splits = False
    c.use_auto_tile = False
    c.caustics_reflective = False; c.caustics_refractive = False
    if not any(o.type == 'LIGHT' and not o.hide_render for o in scene.objects):
        c.use_light_tree = False

def fix_relative_paths(orig_dir):
    """A /tmp copy keeps '//' paths relative to the original folder: point them back there."""
    n = 0
    for coll in (bpy.data.libraries, bpy.data.images, bpy.data.fonts, bpy.data.sounds):
        for d in coll:
            fp = getattr(d, 'filepath', '')
            if fp.startswith('//') and not getattr(d, 'packed_file', None):
                d.filepath = os.path.normpath(os.path.join(orig_dir, fp[2:])); n += 1
                try: d.reload()
                except Exception: pass
    return n

def render_frames(scene, frames, prefix):
    scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    times = {}
    for f in frames:
        scene.frame_set(f); scene.render.filepath = os.path.join(OUT, '%s_f%04d.png' % (prefix, f))
        t = time.time(); bpy.ops.render.render(write_still=True); times[f] = round(time.time() - t, 2)
    return times

# ---------------------------------------------------------------- (A) blur kernel
def blur_kernel():
    sc = bpy.data.scenes.new('impulse')
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.render.resolution_x = sc.render.resolution_y = 257
    sc.render.resolution_percentage = 100; sc.world = bpy.data.worlds.new('blk')
    img = bpy.data.images.new('imp', 257, 257, float_buffer=True); px = [0.0] * (257 * 257 * 4)
    c = (128 * 257 + 128) * 4; px[c:c + 4] = [1, 1, 1, 1]; img.pixels = px
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear()
    ii = t.nodes.new('CompositorNodeImage'); ii.image = img
    comp = t.nodes.new('CompositorNodeComposite')
    res = {}
    for size in (8, 24, 84):
        for n in [n for n in t.nodes if n.bl_idname == 'CompositorNodeBlur']: t.nodes.remove(n)
        bl = t.nodes.new('CompositorNodeBlur'); bl.filter_type = 'GAUSS'; bl.use_relative = False; bl.size_x = bl.size_y = size
        t.links.new(ii.outputs[0], bl.inputs['Image']); t.links.new(bl.outputs[0], comp.inputs['Image'])
        sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
        p = os.path.join(OUT, 'impulse_%d.exr' % size); sc.render.filepath = p
        bpy.ops.render.render(write_still=True, scene=sc.name)
        im = bpy.data.images.load(p); v = list(im.pixels)
        row = [v[(128 * 257 + x) * 4] for x in range(257)]; s = sum(row)
        var = sum(w * (x - 128) ** 2 for x, w in enumerate(row)) / s if s else 0
        res[size] = dict(sigma=round(math.sqrt(var), 3), size_over_sigma=round(size / math.sqrt(var), 3) if var else None)
        bpy.data.images.remove(im)
    bpy.data.scenes.remove(sc)
    return res

try:
    REP['blur_kernel'] = blur_kernel()
except Exception as e:
    REP['blur_kernel_error'] = repr(e)
save()

# ---------------------------------------------------------------- (B) Unit 6 lean
U6 = '/tmp/u6v6-copy.blend'; U6L = '/tmp/u6lean.blend'
u6 = REP['u6'] = {}
bpy.ops.wm.open_mainfile(filepath=U6, load_ui=False)
u6['paths_fixed'] = fix_relative_paths(os.path.join(PROJ, 'unit6-ravi-v2', 'v6'))
sc = bpy.context.scene; u6['objects_before'] = len(bpy.data.objects); u6['rss_loaded_mb'] = rss()
strip = [o for o in bpy.data.objects if o.name.startswith(('Common grid', 'Origin grid'))
         or (o.name.startswith('Axis ') and len(o.name.split()) == 3)]
u6['stripped'] = len(strip)
for o in strip: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=U6L, compress=True, copy=True)
bpy.ops.wm.open_mainfile(filepath=U6L, load_ui=False)
fix_relative_paths(os.path.join(PROJ, 'unit6-ravi-v2', 'v6'))
sc = bpy.context.scene; u6['objects_lean'] = len(bpy.data.objects); u6['rss_lean_mb'] = rss()
u6['frame_range'] = [sc.frame_start, sc.frame_end]
FR6 = [300, 1500, 1950]
save()
# light reference on the SAME lean scene
try:
    import light
    r = light.Renderer(sc); lt = {}
    try:
        for f in FR6:
            sc.frame_set(f); t = time.time(); r.render(os.path.join(OUT, 'light_f%04d.png' % f)); lt[f] = round(time.time() - t, 3)
    finally:
        r.close()
    u6['light_s'] = lt
except Exception as e:
    u6['light_error'] = repr(e)
save()
import light_to_cycles as L
BK = REP.get('blur_kernel', {})
ratio = None
if BK:
    rs = [v['size_over_sigma'] for v in BK.values() if v.get('size_over_sigma')]
    ratio = sum(rs) / len(rs) if rs else None
u6['blur_size_over_sigma'] = ratio
t = time.time(); u6['convert'] = L.convert(sc, threads=2, cull_closed=True, blur_ratio=ratio)
u6['convert_s'] = round(time.time() - t, 2)
speed_settings(sc)
u6['cycles_s'] = render_frames(sc, FR6, 'cycles')
u6['rss_after_mb'] = rss()
# stray object hunt at f300: visible objects whose camera-projected bbox touches x 853-957, y 75-159 (top-left origin)
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc.frame_set(300); dg = bpy.context.evaluated_depsgraph_get(); W, H = 1280, 720; hits = []
for o in sc.objects:
    if o.type not in {'MESH', 'FONT', 'CURVE'}: continue
    ev = o.evaluated_get(dg)
    if ev.hide_render or not ev.visible_camera: continue
    pts = [world_to_camera_view(sc, sc.camera, ev.matrix_world @ Vector(c)) for c in ev.bound_box]
    if any(p.z <= 0 for p in pts): continue
    xs = [p.x * W for p in pts]; ys = [(1 - p.y) * H for p in pts]
    if max(xs) >= 853 and min(xs) <= 957 and max(ys) >= 75 and min(ys) <= 159:
        sc_ = ev.matrix_world.to_scale()
        hits.append(dict(name=o.name, type=o.type, alpha=round(ev.color[3], 6), scale=[round(x, 6) for x in sc_],
                         bbox_px=[round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))],
                         light_skips=bool(ev.color[3] <= 1e-5 or sc_.length_squared < 1e-24)))
u6['f300_topright_objects'] = hits[:40]
save()

# ---------------------------------------------------------------- (C) Units 3 and 4, full Cycles
for key, rel in (('u3', 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v7.blend'),
                 ('u4', 'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v6.blend')):
    d = REP[key] = {}
    try:
        src = os.path.join(PROJ, rel); tmp = '/tmp/bench_%s.blend' % key
        import shutil; shutil.copyfile(src, tmp)
        bpy.ops.wm.open_mainfile(filepath=tmp, load_ui=False)
        d['paths_fixed'] = fix_relative_paths(os.path.dirname(src))
        sc = bpy.context.scene; d['objects'] = len(bpy.data.objects); d['rss_mb'] = rss()
        d['frame_range'] = [sc.frame_start, sc.frame_end]; d['engine_before'] = sc.render.engine
        d['missing_libs'] = [l.filepath for l in bpy.data.libraries if not os.path.exists(bpy.path.abspath(l.filepath))]
        RP.apply(sc, threads=2); speed_settings(sc)
        a, b = sc.frame_start, sc.frame_end; fr = [a + (b - a) // 4, a + (b - a) // 2, a + 3 * (b - a) // 4]
        d['cycles_s'] = render_frames(sc, fr, key + '_cycles')
        d['rss_after_mb'] = rss()
    except Exception as e:
        d['error'] = repr(e)
    save()
REP['finished'] = time.strftime('%H:%M:%S'); save()
print('NATIVE-BENCH', json.dumps(REP))
