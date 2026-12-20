"""Arrow-factory speed levers (Blender side). Shared by the factory worker and the proof bench.
Each lever changes render SETTINGS only, never scene content. apply(scene, profile) is called right before every render.

Profiles (comma-free names used by bench + worker):
  old        no change (exactly the per-frame settings the caller made) = baseline
  persist    old + Blender kept alive across frames (the bench/worker process itself) + orphan purge
  emisnone   persist + emission_sampling NONE on every material (emissive arrows/dots/cores do not act as lights;
             on the black/transparent void they light nothing visible) + render.use_persistent_data
  nodenoise  emisnone without denoise            (diagnostic only: denoise cost)
  noglare    emisnone without the compositor     (diagnostic only: fog-glow cost)
  border     emisnone + render region cropped to the projected bbox of all geometry (+margin) - pixels outside it are
             empty void/transparent anyway; compositor (glow) still runs on the full frame
  bounces    emisnone + light paths for emissive/glossy tubes (max 4, diffuse 1, glossy 2, transmission 0, volume 0,
             transparent 8 kept for alpha fades)
  fast       emisnone + border + bounces          (factory default candidate, adopted only if pixel parity passes)
"""
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

LAST = {}
BORDER_MARGIN_PX = 6

def _levers(profile):
    p = profile
    s = set()
    if p in ('emisnone', 'nodenoise', 'noglare', 'border', 'bounces', 'fast'): s |= {'emis', 'pdata'}
    if p == 'nodenoise': s.add('nodenoise')
    if p == 'noglare': s.add('noglare')
    if p in ('border', 'fast'): s.add('border')
    if p in ('bounces', 'fast'): s.add('bounces')
    return s

def projected_border(sc):
    """Normalised (xmin, xmax, ymin, ymax) of every renderable object's bound box seen by the camera, or None
    (full frame) when anything straddles/sits behind the camera plane."""
    cam = sc.camera; W, H = sc.render.resolution_x, sc.render.resolution_y
    xs, ys = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in sc.objects:
        if ob.type not in ('MESH', 'CURVE', 'SURFACE', 'FONT', 'META') or ob.hide_render: continue
        oe = ob.evaluated_get(dg)
        for c in oe.bound_box:
            p = world_to_camera_view(sc, cam, oe.matrix_world @ Vector(c))
            if p.z <= cam.data.clip_start: return None
            xs.append(p.x); ys.append(p.y)
    if not xs: return (0.0, 0.0, 0.0, 0.0)
    mx, my = BORDER_MARGIN_PX / W, BORDER_MARGIN_PX / H
    b = (max(0.0, min(xs) - mx), min(1.0, max(xs) + mx), max(0.0, min(ys) - my), min(1.0, max(ys) + my))
    if b[1] <= b[0] or b[3] <= b[2]: return (0.0, 0.0, 0.0, 0.0)
    return b

def apply(sc, profile):
    L = _levers(profile); LAST.clear(); LAST['profile'] = profile
    for m in bpy.data.materials:   # always set explicitly: cached materials outlive a profile in one process
        try: m.cycles.emission_sampling = 'NONE' if 'emis' in L else 'AUTO'
        except Exception: pass
    sc.render.use_persistent_data = 'pdata' in L
    if 'nodenoise' in L: sc.cycles.use_denoising = False
    if 'noglare' in L: sc.use_nodes = False
    c = sc.cycles
    if 'bounces' in L:
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 4, 1, 2, 0, 0
    else:  # Blender 4.2 defaults (what every existing caller renders with)
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 12, 4, 4, 12, 0
    c.transparent_max_bounces = 8
    sc.render.use_border = False; sc.render.use_crop_to_border = False
    if 'border' in L:
        b = projected_border(sc)
        if b is not None:
            if b[1] - b[0] <= 0 or b[3] - b[2] <= 0:
                # nothing visible: render a 2x2 px corner instead of the whole frame (output stays full-size, empty)
                b = (0.0, 2.0 / sc.render.resolution_x, 0.0, 2.0 / sc.render.resolution_y)
            sc.render.use_border = True; sc.render.use_crop_to_border = False
            sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
            LAST['border'] = [round(x, 4) for x in b]
    sc.render.use_motion_blur = False

def purge_orphans():
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for d in list(coll):
            if d.users == 0: coll.remove(d)
