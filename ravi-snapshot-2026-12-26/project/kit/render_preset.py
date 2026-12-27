"""One render preset for every unit, plus the rule for the fast tray path and the look-match test.

Settings are the ones Units 1 and 2 already share (work/cut13/opening/workshop/studio.py, line 99-101).
Pixel filter (KIT-FILTER, Dec 25 2026): Cycles reads scene.cycles.pixel_filter_type / filter_width
(Blender 4.3 addons_core/cycles/properties.py lines 849-862; Film > Pixel Filter panel cycles/ui.py line 768-782).
render.filter_size is the EEVEE/Workbench film filter (bl_ui/properties_render.py line 689) and Cycles ignores it,
so the old 1.15 setting and check never touched a Cycles render. 1.5 Blackman-Harris is what locked Unit 1 renders with.
Environment rule (Hadi, Dec 23 2026): the same environment must LOOK the same everywhere, so a shot may use the
fast tray rasterizer (opening/fast) only if a look-match frame shows no visible difference from Cycles.
"""

PRESET = dict(engine='CYCLES', device='CPU', samples=3, use_denoising=False, max_bounces=0,
              use_adaptive_sampling=False, transparent_max_bounces=5, resolution=(1280, 720), percent=100,
              fps=30, pixel_filter_type='BLACKMAN_HARRIS', filter_width=1.5, view_transform='Standard', motion_blur=False, dof=False, lens_mm=35)

def apply(scene, threads=2):
    """Apply the preset. threads: at most 2 on the 1.5-core machine (Ravi's render rule)."""
    p = PRESET; r = scene.render; c = scene.cycles
    r.engine = p['engine']; c.device = p['device']; c.samples = p['samples']; c.use_denoising = p['use_denoising']
    c.max_bounces = p['max_bounces']; c.use_adaptive_sampling = p['use_adaptive_sampling']
    c.transparent_max_bounces = p['transparent_max_bounces']
    r.resolution_x, r.resolution_y = p['resolution']; r.resolution_percentage = p['percent']; r.fps = p['fps']
    c.pixel_filter_type = p['pixel_filter_type']; c.filter_width = p['filter_width']
    scene.view_settings.view_transform = p['view_transform']
    r.use_motion_blur = p['motion_blur']; r.use_persistent_data = True
    r.threads_mode = 'FIXED'; r.threads = max(1, min(2, threads))
    if scene.camera and scene.camera.data:
        # Film-wide default is no DOF; a shot whose camera.json declares DOF (Hadi 18:28 Dec 26 2026, Unit 4
        # workshop: "the background must be blurry") carries scene['sz_camera_dof'], set by build_unit L6_camera.
        scene.camera.data.dof.use_dof = bool(scene.get('sz_camera_dof', p['dof']))
    return check(scene)

def check(scene):
    """List of (setting, ok, value) comparing a scene with the preset (video-agnostic consistency)."""
    p = PRESET; r = scene.render; c = scene.cycles
    rows = [('engine', r.engine == p['engine'], r.engine), ('samples', c.samples == p['samples'], c.samples),
            ('resolution', (r.resolution_x, r.resolution_y) == p['resolution'], (r.resolution_x, r.resolution_y)),
            ('percent', r.resolution_percentage == p['percent'], r.resolution_percentage), ('fps', r.fps == p['fps'], r.fps),
            ('filter type', c.pixel_filter_type == p['pixel_filter_type'], c.pixel_filter_type),
            ('filter width', abs(c.filter_width - p['filter_width']) < 1e-6, c.filter_width),
            ('view', scene.view_settings.view_transform == p['view_transform'], scene.view_settings.view_transform),
            ('motion blur off', r.use_motion_blur == p['motion_blur'], r.use_motion_blur),
            ('denoise off', c.use_denoising == p['use_denoising'], c.use_denoising)]
    if scene.camera and scene.camera.data:
        want = bool(scene.get('sz_camera_dof', p['dof']))   # spec-declared DOF (camera.json), else preset
        rows.append(('dof off', scene.camera.data.dof.use_dof == want, scene.camera.data.dof.use_dof))
    return rows

# ---- fast tray path
FAST_PATH_RULE = ('A shot may use the fast tray rasterizer only when (1) the camera holds still, (2) only tray actors '
                  'move over a Cycles plate of the empty workshop, and (3) look_match() on a sample frame of that '
                  'environment passes. Otherwise render it in Cycles.')

def may_use_fast_path(camera_moves, only_tray_actors, look_match_passed):
    return (not camera_moves) and only_tray_actors and bool(look_match_passed)

LOOK_MATCH = dict(mean_max=1.5, p99_max=12, big_pct_max=0.5, big_level=24)   # 8-bit levels / percent of pixels

def look_match(png_fast, png_cycles, region=None, exclude=None):
    """Compare one frame rendered both ways. Returns dict(ok, mean, p99, big_pct). region=(x0,y0,x1,y1) optional.
    exclude: optional list of (x0,y0,x1,y1) pixel boxes left out of the statistics; use ONLY for an intended,
    documented change (e.g. SET-TRUTH-U1 sign), boxes computed from scene geometry, never hand-picked.
    Pure numpy + PIL/imageio-free loader via Blender if available, else PIL."""
    import numpy as np
    def load(p):
        try:
            from PIL import Image
            return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
        except ImportError:
            import bpy
            im = bpy.data.images.load(p); w, h = im.size
            a = (np.array(im.pixels[:]).reshape(h, w, 4)[::-1, :, :3] * 255).round().astype(np.int16)
            bpy.data.images.remove(im); return a
    a, b = load(png_fast), load(png_cycles)
    if a.shape != b.shape:
        raise ValueError('size mismatch %s vs %s' % (a.shape, b.shape))
    if region:
        x0, y0, x1, y1 = region; a, b = a[y0:y1, x0:x1], b[y0:y1, x0:x1]
    d = np.abs(a - b).max(axis=2)
    if exclude:
        keep = np.ones(d.shape, bool)
        for x0, y0, x1, y1 in exclude:
            keep[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = False
        d = d[keep]
    res = dict(mean=float(d.mean()), p99=float(np.percentile(d, 99)), big_pct=float((d > LOOK_MATCH['big_level']).mean() * 100))
    res['ok'] = res['mean'] <= LOOK_MATCH['mean_max'] and res['p99'] <= LOOK_MATCH['p99_max'] and res['big_pct'] <= LOOK_MATCH['big_pct_max']
    return res
