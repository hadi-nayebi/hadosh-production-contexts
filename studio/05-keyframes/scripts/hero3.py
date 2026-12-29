"""Round 3 (Revision 8.4): the ONE hero cloud over the city in Acts 1-3 (05-keyframes).

Why: the production lead's decision after review-bible-v2 (section 1.3 step 1): the layered 40 km deck read as an
overcast ceiling of pancakes; the client asked for a literal cloud in the sky. In Acts 1-3 the token source is one
large cumulus body (soft rounded cauliflower crown, soft dark base with honey glow pools, sky visible around it) whose
base hangs over the city and whose east face is the wall of line 8. The spreading layer (r3lib.deck) is Act 4 only.

Design (stated masses, no noise; built with the bible's cloud2 rules: three generations of heads on each parent's
exposed cap, SDF union, squash 0.8 about the base, pouches under the base masses):
- the EAST FACE: five masses stacked in two tiers over the quay, so the flank toward the sea stands steep from the
  base (300 m) to the wall's top line (about 1,100 m), the height the column of rows climbs at lines 9-10;
- the BODY: six broad masses behind it over the new town, mid city and old town (base over the whole city core);
- the CROWN: two raised masses west of centre, so the silhouette has one tower (about 1,750 m) and reads as one
  cumulus from the sea, from her street and from above, never a slab.
Footprint (measured from the grown heads, printed by `python3.13 hero3.py`): see keyframes.md R3-C1.
The mesh is built once at one resolution and saved to bake/hero_cloud.blend (the same mesh in every frame: one
design); each frame appends it and gives it the act's cloud material (cloud2.mat_cloud2).
"""
import os, sys, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = '/home/claude/q4/wt/studio'
sys.path.insert(0, STUDIO + '/04-style/bible/scripts')
sys.path.insert(0, STUDIO + '/04-style/scripts')
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import cloud2  # noqa: E402  (05-keyframes copy)

BASE = 300.0
SQ = 0.80
ROOT = os.path.dirname(HERE)
BAKE = os.path.join(ROOT, 'bake', 'hero_cloud.blend')


def pre(z_post):
    """pre-squash height of a point that should end at z_post"""
    return BASE + (z_post - BASE) / SQ


# (x, y, z_centre pre-squash, r) metres. Face masses' east extents were set so the grown heads end near x = 60 (the
# layout's FACE_X); SHIFT_X below moves the whole cloud.
FACE = [(-345.0, -560.0, 470.0, 280.0), (-315.0, -10.0, 485.0, 300.0), (-345.0, 540.0, 470.0, 280.0),
        (-290.0, -300.0, pre(870.0), 270.0), (-285.0, 290.0, pre(880.0), 275.0)]
BODY = [(-860.0, -330.0, BASE + 0.60 * 600.0, 600.0), (-1480.0, 260.0, BASE + 0.60 * 640.0, 640.0),
        (-2020.0, -260.0, BASE + 0.58 * 480.0, 480.0), (-1150.0, -1000.0, BASE + 0.58 * 470.0, 470.0),
        (-720.0, 760.0, BASE + 0.58 * 460.0, 460.0), (-1720.0, 980.0, BASE + 0.58 * 420.0, 420.0)]
CROWN = [(-1180.0, -40.0, pre(1230.0), 520.0), (-1650.0, -380.0, pre(1080.0), 400.0)]
# R3-C4: two buttresses on the face (pillars of four masses each, unshifted y -400 and +260, eastmost about +120),
# so the strip and the column of rows (lines 7-11) run between them: each row comes out of one buttress and goes
# back into the other (line 11: "passing through again and again"), and no row ends in open sky
BUTTRESS = [(-25.0, yb, pre(zp), r) for yb in (-400.0, 260.0)
            for (zp, r) in ((420.0, 125.0), (640.0, 118.0), (860.0, 112.0), (1040.0, 100.0))]
FACE = FACE + BUTTRESS
# R3-C3: the whole cloud stands 700 m west of the first design, so its east face rises over the mid city's edge,
# about 650 m west of her block (not over the quay): from her window and her street the cloud is a body standing over
# the city up the river (face, base edge and crown seen at an angle), never a ceiling overhead (review-bible-v2 1.3
# step 2: no base nearer than about 1 km off a street camera's upward view; 200 m was tried first and read as a lid
# in KF02 and KF10). The new town's towers stand in front of the face from the sea (a scale cue); the threads to her
# roof and the port office arc in from the base's east edge (KF10, KF17)
# and 500 m north, so from her window, her street and the sea cameras of Act 1 (all looking north-west, bearings
# 305-320) the cloud stands up the river ahead of the lens, and from the thesis camera (KF17) the station (bearing 301)
# and the cloud's face (321) stand side by side
SHIFT_X = -700.0
SHIFT_Y = 500.0
FACE = [(x + SHIFT_X, y + SHIFT_Y, z, r) for (x, y, z, r) in FACE]
BODY = [(x + SHIFT_X, y + SHIFT_Y, z, r) for (x, y, z, r) in BODY]
CROWN = [(x + SHIFT_X, y + SHIFT_Y, z, r) for (x, y, z, r) in CROWN]
MASSES = FACE + BODY + CROWN
# honey glow pools (x, y, radius): at most three, round, inside a pouch, where the words rise into the base (review
# 1.3 step 4): over the new town by her block, over the mid city, over the old town
POOLS = [(-920.0, 620.0, 150.0), (-1600.0, 170.0, 170.0), (-2180.0, 760.0, 170.0)]
GLOW_POOLS = POOLS


def heads(gens=None):
    return cloud2.grow(MASSES, BASE, gens=gens or cloud2.GENS, centre=(-1100.0 + SHIFT_X, SHIFT_Y, 700.0))


def footprint_margin(x, y):
    """metres inside the hero cloud's base footprint (negative outside): the union of the base masses' discs at the
    condensation level, each widened by its pouch (used by the rain: a thread falls only where the base is overhead)"""
    m = -1e9
    for (mx, my, mz, r) in MASSES:
        h = mz - BASE
        if h >= r:
            continue
        rb = math.sqrt(r * r - h * h) * 1.05
        m = max(m, rb - math.hypot(x - mx, y - my))
    return m


_FP = {}


def inside(x, y):
    """the baked base footprint (bake/hero_cloud.npz): is the cloud's base overhead at (x, y)?"""
    if 'g' not in _FP:
        _FP['g'] = np.load(BAKE.replace('.blend', '.npz'))
    g = _FP['g']
    i = int((x - g['gx'][0]) // 25.0); j = int((y - g['gy'][0]) // 25.0)
    if i < 0 or j < 0 or i >= len(g['gx']) or j >= len(g['gy']):
        return False
    return bool(g['occ'][i, j])


def face_x(z, y0, y1):
    """the east face's eastmost x between heights z (post-squash, m) over y0..y1"""
    if 'g' not in _FP:
        _FP['g'] = np.load(BAKE.replace('.blend', '.npz'))
    g = _FP['g']
    i = int((z - g['zs'][0]) // 25.0)
    js = [j for j, y in enumerate(g['ys']) if y0 <= y + 50 <= y1]
    return float(g['east'][i, js].max())


def stats(H):
    a = np.array([h[:4] for h in H])
    lo = (a[:, :3] - a[:, 3:4]).min(0); hi = (a[:, :3] + a[:, 3:4]).max(0)
    top_post = BASE + (hi[2] - BASE) * SQ
    print('HEADS', len(H), 'rmin %.1f' % a[:, 3].min(), 'x %.0f..%.0f' % (lo[0], hi[0]), 'y %.0f..%.0f' % (lo[1], hi[1]),
          'top post-squash %.0f' % top_post, flush=True)
    # east extent by height band (post-squash)
    for z0 in range(300, 1900, 200):
        zz = a[:, 2]
        zpost = BASE + (zz - BASE) * SQ
        sel = (zpost > z0) & (zpost < z0 + 200)
        if sel.any():
            print('  z %4d-%4d east %.0f' % (z0, z0 + 200, (a[sel, 0] + a[sel, 3]).max()))


def build(voxel=7.0, rmin=18.0):
    H = [h for h in heads() if h[3] >= rmin]
    stats(H)
    t0 = time.time()
    # base_band 0.18 (bible 0.16) and lobe_sag 0.08 (0.12): at city scale the bible's pouch sag (0.12 r = 70 m) pulls the
    # whole foot band down as a vertical skirt shaded as a downward face: a lighter slab under the cloud from the sea;
    # a sag (35-50 m) under a wider roll band (65-110 m) keeps rounded hanging pouches (the base is never a flat plate
    # from below) without folding the band into a skirt (sag < band everywhere).
    # height 900: the value-by-height steps use a cell's height, so the crown is not lit like the foot
    ob = cloud2.cloud_mesh('hero_cloud', H, BASE, voxel=voxel, pools=POOLS, squash=SQ, base_band=0.18, lobe_sag=0.08, height=900.0)
    print('MESH verts %d holes %d %.1f s' % (len(ob.data.vertices), ob['boundary_edges'], time.time() - t0), flush=True)
    return ob


def load(name='hero_cloud'):
    """append the baked hero cloud into the current scene (built by `python3.13 hero3.py --bake` if missing)"""
    with bpy.data.libraries.load(BAKE, link=False) as (src, dst):
        dst.meshes = ['hero_cloud']
    me = dst.meshes[0]
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.clear()
    return ob


if __name__ == '__main__':
    if '--bake' in sys.argv:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        ob = build()
        V = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        print('BBOX', V.min(0).round(), V.max(0).round(), flush=True)
        # the base footprint as a 25 m grid (where the mesh comes within 60 m of the condensation level), and the
        # east face's profile (its eastmost x per 25 m of height and per 100 m of y): the rain and the rows use them
        low = V[V[:, 2] < BASE + 60.0]
        gx = np.arange(-2700.0, 200.0, 25.0); gy = np.arange(-1700.0, 1700.0, 25.0)
        occ = np.zeros((len(gx), len(gy)), bool)
        ix = np.clip(((low[:, 0] - gx[0]) / 25.0).astype(int), 0, len(gx) - 1)
        iy = np.clip(((low[:, 1] - gy[0]) / 25.0).astype(int), 0, len(gy) - 1)
        occ[ix, iy] = True
        from scipy.ndimage import binary_fill_holes, binary_closing
        occ = binary_fill_holes(binary_closing(occ, iterations=2))
        zs = np.arange(BASE - 100.0, 1800.0, 25.0); ys = np.arange(-1700.0, 1700.0, 100.0)
        east = np.full((len(zs), len(ys)), -9999.0)
        iz = ((V[:, 2] - zs[0]) / 25.0).astype(int); jy = ((V[:, 1] - ys[0]) / 100.0).astype(int)
        ok = (iz >= 0) & (iz < len(zs)) & (jy >= 0) & (jy < len(ys))
        np.maximum.at(east, (iz[ok], jy[ok]), V[ok, 0])
        pts = V[np.random.default_rng(7).choice(len(V), 40000, replace=False)]      # for path3's image-speed measure
        np.savez(BAKE.replace('.blend', '.npz'), gx=gx, gy=gy, occ=occ, zs=zs, ys=ys, east=east, pts=pts)
        print('FOOT cells', int(occ.sum()), 'area %.2f km2' % (occ.sum() * 625 / 1e6), flush=True)
        for o in list(bpy.data.objects):
            if o is not ob:
                bpy.data.objects.remove(o)
        os.makedirs(os.path.dirname(BAKE), exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.data.libraries.write(BAKE, {ob.data}, compress=True)
        print('SAVED', BAKE, os.path.getsize(BAKE) // 1e6, 'MB', flush=True)
    else:
        stats(heads())
        print('footprint at origin %.0f, at her block (0,64) %.0f, office (-1350,-5) %.0f, plant (-60,-805) %.0f' % (
            footprint_margin(0, 0), footprint_margin(0, 64), footprint_margin(-1350, -5), footprint_margin(-60, -805)))
