"""Expected values for the unit builder's asserts, as PURE functions (no bpy).

CHECK-SELFTEST-REF (Dec 25 2026, Hadi 01:13 "what are you still doing wrong"): three of four GEN build stops that
night were the CHECK being wrong, not the film (pencil expected side = hybrid composition; dash '6 at f674' shared by
both strokes; camera rails missing from the render-hidden listing). Each was found by one Blender run on the critical
path. Rule now: every expectation the build asserts lives here, build_unit.verify_* calls these same functions in
Blender, and kit/selftest_checks.py proves them in plain Python against the REFERENCE (FIX1 dumps + spec) and against
known-bad mutations BEFORE build_unit is allowed to start.

Method: test the oracle. A check is code; it needs a positive control (the approved reference passes) and negative
controls (each known-bad version fails) before it gates anything (mutation testing; worker_review lesson "validate
every scan by confirming it catches a known bug first").
"""
import math

import spec_eval as E

PROOF_FRAMES = (1, 300, 700, 1016, 1100, 1356)            # composition proof frames (outside the pencil drawing span)
HIDE_FRAMES = (1, 211, 232, 510, 985, 1113, 1356)         # REV-U1-SCALEHIDE render-visibility listing frames
COMP_TOL = 2e-5                                           # world-matrix tolerance (dumps rounded to 6 decimals)


# ------------------------------------------------------------------ composition
def composition_names(layout):
    """Objects the composition assert compares: everything but the camera, the replaced dash objects and the
    rig-flagged roots (those have their own asserts; their descendants stay in)."""
    return [n for n, o in layout['objects'].items() if o['type'] != 'CAMERA'
            and o['group'] != 'replaced:U1-DASH-METHOD' and not o.get('rig')]


def composition_aliases(assets, sets):
    """Spec object -> built object that plays it (desk-word roots and rigid-mover roots are instancer empties)."""
    alias = {v['root']: v['instancer'] for v in assets['desk_words']['words'].values()}
    for v in sets['groups']['rigid_movers'].values():
        alias[v['members'][0]] = 'Instance | ' + v['members'][0]
    return alias


def composition_targets(layout, anim, f, names):
    """Expected evaluated world matrix per object at frame f (spec_eval.composition_expected)."""
    return E.composition_expected(layout, anim, f, names)


def composition_intended(layout, n, f):
    """Reference differences that are intended fixes: U1-ARC-SIGN, the sign holds full size from f1124 (Hadi's
    never-disappears rule) instead of shrinking away in FIX1."""
    return f >= 1124 and (n == 'B007 | On the back bench' or layout['objects'][n]['parent'] in (
        'B007 | On the back bench', 'Models | base', 'Models | panel', 'Models | body'))


def rig_drawing_span(pencil_ref):
    """Span where the pencil rig intentionally differs from FIX1 (tip on the ink)."""
    return tuple(pencil_ref['asserts']['drawing_frames'])


# ------------------------------------------------------------------ camera
def camera_rig_objects(rig):
    """Every object kit/rigs.camera_dolly_rig creates, with its base render visibility. rigs.camera_dolly_rig names
    its objects from this function, so the declaration and the build cannot drift apart."""
    ctrl = rig.get('controller', 'Camera rig | controller')
    base = ctrl.split('|')[0].strip()
    return {ctrl: dict(kind='controller', hide_render=False),
            base + ' | camera rail': dict(kind='rail', hide_render=True),
            base + ' | aim rail': dict(kind='rail', hide_render=True),
            base + ' | aim': dict(kind='aim', hide_render=False)}


def rig_helpers(camera_spec):
    """Build-made objects that never render (permanently hide_render, never keyed): part of the expected listing."""
    return {n for n, o in camera_rig_objects(camera_spec['rig']).items() if o['hide_render']}


# ------------------------------------------------------------------ hide_render listing
def hide_listing(plan, helpers, f, carrier=lambda n: n):
    """Names render-hidden at frame f in the built scene: carriers inside their hidden runs + static rig helpers."""
    tab = list(plan['keyed'].items()) + list(plan['driven'].items())
    return {carrier(n) for n, r in tab if E.in_runs(r, f)} | set(helpers)


# ------------------------------------------------------------------ ink-dash strokes
def dash_expectations(ds, proof, L_of=None):
    """{stroke name: {frame: islands}} for verify_dash, from the pure node-group mirror (kit/ink_dash), with each
    stroke's draw-on frames and FIX1 drawn-dash counts at its own start/end as hard consistency asserts.
    L_of(i, st) gives the stroke length (built curve in Blender, proof length in plain Python)."""
    import ink_dash
    out = {}
    for i, st in enumerate(ds['strokes'], 1):
        ref = proof[str(i)]
        L = ref['L'] if L_of is None else L_of(i, st)
        f0, f1 = ref['drawon_frames']
        assert [f0, f1] == [st['reveal_keys'][0][0], st['reveal_keys'][1][0]], ('draw-on frames', st['name'])
        tab = {}
        for f in ink_dash.check_frames(st):
            exp = ink_dash.expected_islands(st, L, f)
            if f <= f0 or f >= f1:  # outside draw-on the reference is FIX1 itself
                fx = ref['dashes_drawn_fix1'][0] if f <= f0 else ref['dashes_drawn_fix1'][-1]
                assert exp == fx, ('mirror disagrees with FIX1', st['name'], f, exp, fx)
            tab[f] = exp
        out[st['name']] = tab
    return out


def dash_reference_islands(proof_path_entry, f):
    """Islands the approved stroke shows at frame f inside draw-on: one tube per started dash of the new even sweep
    (dashes_drawn_new, approved in U1-DASH-METHOD), i.e. ceil(drawn) — equal to FIX1 at both ends."""
    f0, _ = proof_path_entry['drawon_frames']
    x = proof_path_entry['dashes_drawn_new'][f - f0]
    return int(math.ceil(x - 1e-9))


# ------------------------------------------------------------------ every-frame GEN vs FIX1 compare (U1-COMPARE-FAILS)
def dash_first_drawn(ds, proof):
    """{stroke name: first frame its node group outputs geometry} (first frame with >= 1 island, pure mirror).
    Before it the GN output is empty; from it on the depsgraph lists the stroke's evaluated MESH component as an
    instance of the CURVE object (a curve object whose Geometry Nodes output a mesh), so an evaluated dump sees that
    component appear exactly here (Alt 1 f664, Alt 2 f668 in the 01:30 session)."""
    import ink_dash
    out = {}
    for i, st in enumerate(ds['strokes'], 1):
        L = proof[str(i)]['L']
        f0, f1 = st['reveal_keys'][0][0], st['reveal_keys'][1][0]
        out[st['name']] = next((f for f in range(f0, f1 + 1) if ink_dash.expected_islands(st, L, f) > 0), None)
    return out


def pencil_tol_px(pencil_ref, f):
    """Projected tolerance the reviewed U1-PENCIL-PATH method accepts at frame f (pencil-ref asserts, the same
    numbers build_unit.verify_pencil asserts): drawing_px inside the drawing span, other_px elsewhere."""
    A = pencil_ref['asserts']
    return A['drawing_px'] if A['drawing_frames'][0] <= f <= A['drawing_frames'][1] else A['other_px']


def pencil_points(M_tip, M_tilt, eraser_local_z):
    """World points verify_pencil measures on the rigid pencil: the tip (rig root origin) and the eraser end
    (tilt child local z). The pencil is a thin rigid body between them, so every point of it moves by at most the
    larger of the two (rigid motion is affine along the segment)."""
    import numpy as np
    tip = np.asarray(M_tip)[:3, 3]
    er = (np.vstack([np.asarray(M_tilt)[:3], [0, 0, 0, 1]]) @ np.array([0, 0, eraser_local_z, 1.0]))[:3]
    return tip, er
