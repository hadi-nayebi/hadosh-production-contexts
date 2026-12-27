"""RENDER-SPEED one-session test (Blender 4.3.2, headless, /tmp copies only; production files untouched).
Run:  blender -b --factory-startup -t 2 --python speed_test.py   (inside one admitted slot; cap ~15 min)
Measures s/frame for each candidate setting on the SAME frames and writes PNGs for look-match.
Sources (Blender 4.3 manual): Render > Cycles > Render Settings > Light Paths / Performance;
World > Settings > Surface > Sampling Method ("None" when the world does not light the scene);
Render > Output > Format > Render Region ("Crop to Render Region" off); Render > Layers > View Layers.
"""
import bpy, os, sys, time, json, shutil
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import render_preset as RP
OUT = os.path.join(PROJ, 'origin-grid/stability/render-speed/out'); os.makedirs(OUT, exist_ok=True)
REP = {}

def rend(sc, tag, f):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, '%s_f%04d.png' % (tag, f))
    t = time.time(); bpy.ops.render.render(write_still=True); return round(time.time() - t, 2)

def speed(sc, threads):
    RP.apply(sc, threads=threads)
    c = sc.cycles; c.use_spatial_splits = False; c.use_auto_tile = False; c.caustics_reflective = c.caustics_refractive = False
    try: c.use_light_tree = False
    except Exception: pass

# ---- Unit 3 (two view layers 'Paper profile' + 'Solid hull' composited by keel.py for f126-146 only)
U3 = os.path.join(PROJ, 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v9.blend')
if not os.path.exists(U3): U3 = U3.replace('v9', 'v8')
shutil.copy(U3, '/tmp/rs-u3.blend'); bpy.ops.wm.open_mainfile(filepath='/tmp/rs-u3.blend')
sc = bpy.context.scene; F = 2042; r = REP['u3'] = {'file': U3}
speed(sc, 2); r['A_two_layers_t2'] = [rend(sc, 'u3A', F) for _ in range(2)]          # 2nd = persistent-data warm frame
layers = [v for v in sc.view_layers if v.use]; r['layers_used'] = [v.name for v in layers]
mix = sc.node_tree.nodes.get('Crossfade') if sc.node_tree else None
fac = mix.inputs[0].default_value if mix else None; r['crossfade_fac_at_F'] = fac
if len(layers) == 2 and fac is not None:
    keep = layers[1] if fac >= 0.5 else layers[0]
    for v in layers: v.use = (v == keep)
    sc.render.use_compositing = False                                                # single layer straight to output
r['B_one_layer_t2'] = [rend(sc, 'u3B', F) for _ in range(2)]
speed(sc, 4); r['C_one_layer_t4'] = [rend(sc, 'u3C', F) for _ in range(2)]
# region render: middle 30% of the frame (Unit 1 crop2 measured 21-30% mean area)
rr = sc.render; rr.use_border = True; rr.use_crop_to_border = False
rr.border_min_x, rr.border_max_x, rr.border_min_y, rr.border_max_y = 0.2, 0.75, 0.25, 0.80
r['D_region30_t4'] = [rend(sc, 'u3D', F) for _ in range(2)]; rr.use_border = False

# ---- Unit 6 v6 converted from 'light' (world importance map measured 3.1 s/frame in CYCLES-LEAN)
import light_to_cycles as L
U6 = os.path.join(PROJ, 'unit6-ravi-v2/v6/Direction-06-Ravi-v6.blend')
shutil.copy(U6, '/tmp/rs-u6.blend'); bpy.ops.wm.open_mainfile(filepath='/tmp/rs-u6.blend')
sc = bpy.context.scene; F = 1500; r = REP['u6'] = {'file': U6}
L.convert(sc, threads=2, cull_closed=True, blur_ratio=3.032); speed(sc, 2)
r['A_lean_t2'] = [rend(sc, 'u6A', F) for _ in range(2)]
sc.world.cycles.sampling_method = 'NONE'                                             # world does not light (0 bounces, emission look)
r['B_worldMIS_off_t2'] = [rend(sc, 'u6B', F) for _ in range(2)]
hid = 0                                                                              # alpha-0 objects: invisible in 'light', black stacks in Cycles
for o in sc.objects:
    a = o.color[3] if hasattr(o, 'color') else 1
    if a <= 0.0 and not o.hide_render and not (o.animation_data and o.animation_data.action): o.hide_render = True; hid += 1
r['alpha0_static_hidden'] = hid
speed(sc, 4); sc.world.cycles.sampling_method = 'NONE'
r['C_worldMIS_off_t4'] = [rend(sc, 'u6C', F) for _ in range(2)]
json.dump(REP, open(os.path.join(OUT, 'speed-test.json'), 'w'), indent=1); print('RESULT', json.dumps(REP))
