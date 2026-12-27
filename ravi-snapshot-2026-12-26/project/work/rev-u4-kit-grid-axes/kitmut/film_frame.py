"""FILM_FRAME: the one coordinate system of Section Zero (Hadi, Dec 24, 2026 20:24 + 21:54).

One up direction (world Z) and one XY plane for the whole film. Any number of origins
(local, distant/common, ...) may exist; each origin is ONE Hub object, and everything
that belongs to that origin reads its position from the Hub:
  - the origin's grid (grid origin == Hub location, grid axes == FILM_FRAME axes),
  - the dashed axes crossing,
  - every arrow tail drawn from that origin.
No basis is ever built from a camera rotation. Cameras aim at objects, never the reverse.

Pure-python parts (FILM_X/Y/Z, basis checks, static code test) import without bpy.
"""
import math, re
from pathlib import Path

FILM_X = (1.0, 0.0, 0.0)   # SIZE in Units 4-6 data frames
FILM_Y = (0.0, 1.0, 0.0)   # HISTORY
FILM_Z = (0.0, 0.0, 1.0)   # SPEED == world up
HUB_PREFIX = 'Hub | '
TOL_DEG = 0.05             # grid/axis orientation tolerance vs FILM_FRAME
TOL_POS = 1e-4             # grid origin vs Hub / arrow tail tolerance (world units)


def _dot(a, b): return sum(x * y for x, y in zip(a, b))
def _norm(a):
    l = math.sqrt(_dot(a, a)); return tuple(x / l for x in a)
def angle_deg(a, b):
    """Signed-aware angle: 0 only when a points the SAME way as b (180 when flipped)."""
    c = max(-1.0, min(1.0, _dot(_norm(a), _norm(b)))); return math.degrees(math.acos(c))


def basis_ok(x, y, z, tol=TOL_DEG):
    """True when an object's X,Y,Z world axes are the FILM_FRAME axes (sign and identity checked)."""
    return all(angle_deg(a, b) <= tol for a, b in ((x, FILM_X), (y, FILM_Y), (z, FILM_Z)))


def worst_basis_error(x, y, z):
    return max(angle_deg(x, FILM_X), angle_deg(y, FILM_Y), angle_deg(z, FILM_Z))


# ---------------------------------------------------------------- bpy helpers
def hub(name, location=None, coll=None, scene=None):
    """Get or create the Hub empty for one origin. Rotation is identity, scale 1, always."""
    import bpy
    scene = scene or bpy.context.scene
    full = name if name.startswith(HUB_PREFIX) else HUB_PREFIX + name
    ob = bpy.data.objects.get(full)
    if ob is None:
        ob = bpy.data.objects.new(full, None)
        ob.empty_display_type = 'ARROWS'; ob.empty_display_size = .05
        (coll or scene.collection).objects.link(ob)
    ob.hide_render = True
    ob.rotation_mode = 'XYZ'; ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
    if location is not None:
        ob.location = location
    return ob


def hubs():
    import bpy
    return {o.name[len(HUB_PREFIX):]: o for o in bpy.data.objects if o.name.startswith(HUB_PREFIX)}


def hub_point(h, frame=None):
    import bpy
    if frame is not None: bpy.context.scene.frame_set(frame)
    return tuple(h.matrix_world.translation)


def object_axes(ob):
    m = ob.matrix_world.to_3x3()
    return tuple(tuple(m.col[i].normalized()) for i in range(3))


def _camera_ancestor(ob):
    p = ob.parent
    while p is not None:
        if p.type == 'CAMERA':
            return p
        p = p.parent
    return None


def _shaft_tail(ob, hub_pos, head=None):
    """World position of a shaft's tail end cap, or None if degenerate.
    With a head object: the cap farthest from the head (motion_audit G9 method).
    Without: the end cap nearer the hub (pass the head when the tip could sit
    near the hub, so the tail is never guessed)."""
    from mathutils import Vector
    data = ob.data
    if data is not None and getattr(data, 'vertices', None) and len(data.vertices):
        local = [v.co for v in data.vertices]
    else:
        local = [Vector(c) for c in ob.bound_box]
    if not local:
        return None
    W = [ob.matrix_world @ v for v in local]
    if head is not None:
        tip = head.matrix_world.translation
        ds = [(w - tip).length for w in W]; dm = max(ds)
        if dm <= 1e-9:
            return None
        cap = [w for w, d in zip(W, ds) if d >= dm - max(1e-7, 1e-5 * dm)]
        return sum(cap, Vector()) / len(cap)
    # diameter endpoints define the shaft's long axis in world space
    a = max(W, key=lambda w: (w - W[0]).length)
    b = max(W, key=lambda w: (w - a).length)
    axis = b - a
    if axis.length <= 1e-9:
        return None
    axis.normalize()
    projs = [w.dot(axis) for w in W]
    lo, hi = min(projs), max(projs)
    tol = max(1e-7, 1e-5 * (hi - lo))
    ends = []
    for target in (lo, hi):
        cap = [w for w, pr in zip(W, projs) if abs(pr - target) <= tol]
        ends.append(sum(cap, Vector()) / len(cap))
    return min(ends, key=lambda e: (e - hub_pos).length)


def check_scene(grid_hubs, frames, hub_shafts=None, scene=None, tol_pos=TOL_POS):
    """Assert the geometry of the origins the story chose to show.

    grid_hubs: {grid object name: hub name} for each grid that is shown.
    hub_shafts: {hub name: [shaft, ...]} where each shaft is an object name or
      a (shaft name, head name) pair
      ('Shaft | x' auto-pairs with an existing 'Head | x'). Every hub whose grid is checked must list
      its shafts, so grid centre == arrow tails is proven, not assumed. A hub
      with arrows but no grid (story choice) may be listed here alone and is
      checked the same way. Nothing here forces or forbids an origin or a grid;
      it only checks what the caller passes, and empty input FAILS (no vacuous
      pass). Returns a list of failures (empty == pass).

    Per frame: grid axes == FILM_FRAME (signed), grid origin == its Hub,
    Hub rotation identity, every listed shaft's tail == its Hub within tol_pos.
    Once: no grid/hub/shaft/head is parented (directly or transitively) to a
    camera, and none has a constraint or driver that reads a camera."""
    frames = list(frames) if frames else []
    fails = []
    if not grid_hubs:
        fails.append(('empty-grid-hubs',))
    if not frames:
        fails.append(('empty-frames',))
    if not hub_shafts:
        fails.append(('empty-hub-shafts',))
    grid_hubs = grid_hubs or {}
    hub_shafts = hub_shafts or {}
    for h in sorted(set(grid_hubs.values()) - set(hub_shafts)):
        fails.append(('hub-without-shafts', h))
    for h, shafts in hub_shafts.items():
        if not shafts:
            fails.append(('hub-without-shafts', h))
    seen_shaft = {}
    for h, shafts in hub_shafts.items():
        for spec in shafts or []:
            name = spec[0] if isinstance(spec, (tuple, list)) else spec
            if name in seen_shaft and seen_shaft[name] != h:
                fails.append(('shaft-two-hubs', name, seen_shaft[name], h))
            seen_shaft[name] = h
    if fails:  # structural failure: verdict is FAIL, no need to open the scene
        return fails
    import bpy
    scene = scene or bpy.context.scene
    hub_names = sorted(set(grid_hubs.values()) | set(hub_shafts))
    grids = {g: bpy.data.objects.get(g) for g in grid_hubs}
    hubs_o = {h: bpy.data.objects.get(HUB_PREFIX + h) for h in hub_names}
    shafts_o = {}
    for h, shafts in hub_shafts.items():
        lst = []
        for spec in shafts or []:
            sname, hname = (spec[0], spec[1]) if isinstance(spec, (tuple, list)) else (spec, None)
            if hname is None and ' | ' in sname:  # film naming: Shaft | x pairs with Head | x
                guess = 'Head | ' + sname.split(' | ', 1)[1]
                if bpy.data.objects.get(guess) is not None:
                    hname = guess
            so = bpy.data.objects.get(sname)
            ho = bpy.data.objects.get(hname) if hname else None
            if so is None:
                fails.append(('missing-shaft', h, sname))
            if hname and ho is None:
                fails.append(('missing-head', h, hname))
            lst.append((sname, so, ho))
        shafts_o[h] = lst
    for g, h in grid_hubs.items():
        if grids[g] is None or hubs_o[h] is None:
            fails.append(('missing', g, h))
    for h in hub_names:
        if hubs_o[h] is None and h not in grid_hubs.values():
            fails.append(('missing-hub', h))
    checked = []
    for ob in list(grids.values()) + list(hubs_o.values()):
        if ob is not None and ob not in checked:
            checked.append(ob)
    for lst in shafts_o.values():
        for _, so, ho in lst:
            for ob in (so, ho):
                if ob is not None and ob not in checked:
                    checked.append(ob)
    for ob in checked:
        anc = _camera_ancestor(ob)
        if anc is not None:
            fails.append(('camera-parent', ob.name, anc.name))
        for c in ob.constraints:
            tgt = getattr(c, 'target', None)
            if tgt is not None and tgt.type == 'CAMERA':
                fails.append(('camera-constraint', ob.name, c.name))
        ad = ob.animation_data
        if ad:
            for d in ad.drivers:
                for v in d.driver.variables:
                    for t in v.targets:
                        if t.id is not None and getattr(t.id, 'type', '') == 'CAMERA':
                            fails.append(('camera-driver', ob.name, d.data_path))
    tail_checked = set()
    for f in frames:
        scene.frame_set(f)
        for g, h in grid_hubs.items():
            go, ho = grids[g], hubs_o[h]
            if go is None or ho is None:
                continue
            e = worst_basis_error(*object_axes(go))
            if e > TOL_DEG:
                fails.append(('grid-basis', g, f, round(e, 3)))
            d = (go.matrix_world.translation - ho.matrix_world.translation).length
            if d > tol_pos:
                fails.append(('grid-off-hub', g, h, f, round(d, 6)))
        for h in hub_names:
            ho = hubs_o[h]
            if ho is None:
                continue
            eh = worst_basis_error(*object_axes(ho))
            if eh > TOL_DEG:
                fails.append(('hub-basis', h, f, round(eh, 3)))
            hub_pos = ho.matrix_world.translation
            for sname, so, head in shafts_o.get(h, []):
                if so is None:
                    continue
                scale = so.matrix_world.to_scale()
                if so.hide_render or max(abs(scale.x), abs(scale.y), abs(scale.z)) <= 1e-7:
                    continue  # not shown this frame; must be checked on some frame (below)
                tail = _shaft_tail(so, hub_pos, head)
                if tail is None:
                    fails.append(('tail-unresolvable', h, sname, f))
                    continue
                tail_checked.add((h, sname))
                d = (tail - hub_pos).length
                if d > tol_pos:
                    fails.append(('arrow-tail-off-hub', h, sname, f, round(d, 6)))
    for h, lst in shafts_o.items():
        for sname, so, _ in lst:
            if so is not None and (h, sname) not in tail_checked:
                fails.append(('shaft-never-checked', h, sname))
    return fails


# ---------------------------------------------------------- static code test
_CAM = r'(?:\w*(?:cam|camera)\w*|\w+\.camera)'
CAMERA_BASIS_PATTERNS = [
    r'TURN\s*=.*(camera|cam|rotation_wxyz|unit4_end)',
    _CAM + r'\.(matrix_world|rotation_euler|rotation_quaternion)\S*\s*@',
    r'@\s*' + _CAM + r'\.(matrix_world|rotation)',
    r'back\s*=\s*Q4\s*@',
    _CAM + r'\.matrix_world\.(to_3x3|to_quaternion|to_euler)\s*\(',
    _CAM + r'\.matrix_world\.col\s*\[',
    r'\b(Quaternion|Euler|Matrix)\s*\(.*' + _CAM + r'\.(rotation_euler|rotation_quaternion|matrix_world)',
    _CAM + r'\.rotation_euler\.(to_matrix|to_quaternion)\s*\(',
    r'rotation_wxyz',
    r'\bfork\s*\([^)]*(cam|camera)',
    # plain assignment of a camera rotation to a variable (not to an object's
    # own rotation, which is text facing the camera: rotation only, allowed)
    r'^\s*(?![\w.]+\.rotation_(euler|quaternion)\s*=)[\w.]+\s*=\s*' + _CAM +
    r'\.(rotation_euler|rotation_quaternion)(?:\.\w+\(\))?\s*$',
]


def _logical_lines(text):
    """Yield (first_line_no, joined_line): physical lines joined while brackets
    are open or the line ends in a continuation, so an assignment split across
    lines is scanned as one statement."""
    buf, start, depth = [], None, 0
    for i, line in enumerate(text.splitlines(), 1):
        if start is None:
            start = i
        buf.append(line)
        depth += sum(line.count(c) for c in '([{') - sum(line.count(c) for c in ')]}')
        cont = line.rstrip().endswith(('\\', '@', '+', '=', ',', '(', '[', '{'))
        if depth <= 0 and not cont or len(buf) >= 10:
            yield start, ' '.join(x.strip() for x in buf)
            buf, start, depth = [], None, 0
    if buf:
        yield start, ' '.join(x.strip() for x in buf)


def no_camera_basis(paths):
    """Static test: no builder file derives a geometry basis from a camera rotation.
    Returns [(file, line_no, line)] offenders. Lines tagged '# camera-aim-ok' (camera aiming AT
    world objects) are allowed."""
    bad = []
    for p in paths:
        p = Path(p)
        for i, line in _logical_lines(p.read_text(errors='replace')):
            if 'camera-aim-ok' in line or line.lstrip().startswith('#'):
                continue
            for pat in CAMERA_BASIS_PATTERNS:
                if re.search(pat, line, re.I):
                    bad.append((str(p), i, line.strip()))
                    break
    return bad


if __name__ == '__main__':
    # pure-python self test
    assert basis_ok(FILM_X, FILM_Y, FILM_Z)
    assert not basis_ok((0, 1, 0), (1, 0, 0), (0, 0, -1)), 'swapped/flipped frame must fail'
    assert not basis_ok((1, 0, 0), (0, 1, 0), (0, 0, -1)), 'Z down must fail'
    assert abs(angle_deg((0, 0, 1), (-.172, -.809, .562)) - 55.8) < .3
    import tempfile, os
    with tempfile.TemporaryDirectory(prefix='film-frame-') as d:
        bad = os.path.join(d, 'bad.py'); good = os.path.join(d, 'good.py')
        Path(bad).write_text("TURN=Q(exitcam['unit4_end'][-1]['rotation_wxyz'])@Q3.inverted()\nback=Q4@Z\n")
        Path(good).write_text("from kit.film_frame import FILM_Z\nO=(0,0,0)\n")
        assert len(no_camera_basis([bad])) == 2 and not no_camera_basis([good])
        # the 6 spellings REV-J1 found missed: each must be flagged
        missed = [
            "basis = cam.matrix_world.to_3x3()",
            "q = Quaternion(camera.rotation_quaternion)",
            "e = Euler(cam_obj.rotation_euler)",
            "up = camera.matrix_world.col[1]",
            "TURN = (\n    Q(camera.rotation_quaternion) @ Q3.inverted())",
            "m = Matrix(cam.rotation_euler.to_matrix())",
        ]
        for src in missed:
            f = os.path.join(d, 'probe.py'); Path(f).write_text(src + "\n")
            assert len(no_camera_basis([f])) == 1, src
        # legitimate camera use must not be flagged: aiming, position reads,
        # text facing the camera (rotation only)
        Path(good).write_text(
            "cam.rotation_euler = (1.57, 0, 0)\n"
            "eye = scene.camera.matrix_world.translation\n"
            "tag.rotation_quaternion = cam.rotation_quaternion\n"
            "scene.camera = cam\n")
        assert not no_camera_basis([good]), no_camera_basis([good])
        # empty inputs fail, never a vacuous pass (no bpy needed for these)
        assert ('empty-grid-hubs',) in check_scene({}, [1], {'O': ['Shaft | a']})
        assert ('empty-frames',) in check_scene({'Grid': 'O'}, [], {'O': ['Shaft | a']})
        assert ('empty-hub-shafts',) in check_scene({'Grid': 'O'}, [1])
        assert ('hub-without-shafts', 'O') in check_scene({'Grid': 'O'}, [1], {'P': ['Shaft | a']})
        print('film_frame selftest PASS')
