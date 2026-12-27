"""U3-GEN-BUILD: every-frame compare of the Unit 3 GEN scene against the Blender-produced v6 dump.

Usage: python3 unit3-build/compare_gen_u3.py DUMPDIR --gen gen --ref v6 --out PROOF.json
Exit 0 = PASS, 1 = FAIL. The pin (draft/u3/compare.json) passes exactly these args.

Both dumps come from unit1-build/gen_proof_dump.py (depsgraph evaluated). The GEN dump may live in
its own directory (unit3-build/dump-gen/gen.*); --ref may name a path prefix (unit3-build/dump/v6).

Model (Unit 2 lesson, U2-COMPARE-BLINDSPOT): judge every DRAWN object's world matrix and object
colour on every frame of the GEN dump range. Drawn = render presence AND world scale > 1e-3
(kit/chunk_scope's rule): v6 hides by scaling to 1e-5 with hide_render False, GEN hides with
hide_render, so presence alone compares the hiding mechanism, not the picture. EMPTYs are not
judged: their rendered descendants are judged individually, so a moved parent shows in every child. The camera is judged
in pixels (projected reference points), because a rig reproduces the reference camera to ~0.03 px,
not to matrix equality.

Declared differences are DATA in unit3-build/spec/intended-differences.json:
  built_names  v6 name -> GEN name for objects the kit rebuilds (arrowheads, leaders). The GEN
               object is judged against the v6 object it replaces; where the entry also declares
               a geometry change (axis-head-size-lift / arrow-world-size: standard head dims,
               seated on the tray) the head is judged by that declared geometry instead of matrix
               equality: the arrow rig's draw-on scales (axial q, cross-section p) equal v6's
               on every frame, the head base rides the shaft end, axis = rod axis, settled cone
               length/base from arrows.json head_dims, lowest point >= tray.
  replaced_by  v6 rendered keys the GEN build replaces with kit objects (grid lines, rods, leader
               threads): each replacement is listed and must exist in GEN; the v6 key is not
               matrix-judged. Anything rendered in v6 in range that is neither in GEN nor declared
               here FAILS by name; anything rendered in GEN that v6 does not have and is not
               declared FAILS by name. No silent drops either way.
  entries whose span does not touch the GEN range are not judged (later chunks judge them).

Finite guard (REV-U3-COMPARE-NAN-FIX): every drawn rendered key on both sides must carry a finite
world matrix and colour on every frame of the GEN range, whatever branch or declaration covers it.
"""
import argparse, json, math, os, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
TOL = 2e-5          # world-matrix element tolerance (same as builder composition COMP_TOL)
COL_TOL = 1e-4
CAM_PX = 0.05       # camera projected-point tolerance (Unit 2 U2-CAM-RIG)
RENDERED = ('MESH', 'FONT', 'CURVE', 'LIGHT')


def err(v):
    """Every error value fails closed on non-finite input: abs(nan) > tol is False, so a NaN
    object colour once PASSed this judge (REV-U3-GEN-BUILD). Non-finite error = inf = FAIL."""
    v = float(v)
    return v if math.isfinite(v) else float('inf')


def _axis_err(vec, ref_vec):
    """Max component difference of two axis vectors, normalised. A degenerate or non-finite
    vector on either side is inf (FAIL by name), never a vacuous 0: dividing by max(norm, eps)
    would let a zero reference axis pass against a zero GEN axis."""
    n, rn = float(np.linalg.norm(vec)), float(np.linalg.norm(ref_vec))
    if not (math.isfinite(n) and math.isfinite(rn)) or n <= 1e-12 or rn <= 1e-12:
        return float('inf')
    return err(np.abs(vec / n - ref_vec / rn).max())


def load(prefix):
    h = json.load(open(prefix + '.json'))
    NF, NO = h['n_frames'], len(h['keys'])
    return h, {
        'mw': np.fromfile(prefix + '.mw.f32', dtype='<f4').reshape(NF, NO, 3, 4).astype(float),
        'col': np.fromfile(prefix + '.col.f32', dtype='<f4').reshape(NF, NO, 4).astype(float),
        'pres': np.fromfile(prefix + '.pres.u8', dtype='u1').reshape(NF, NO),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dumpdir'); ap.add_argument('--gen', required=True)
    ap.add_argument('--ref', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    gen_prefix = os.path.join(a.dumpdir, a.gen)
    ref_prefix = a.ref if os.path.exists(a.ref + '.json') else os.path.join(a.dumpdir, a.ref)
    gh, g = load(gen_prefix); rh, r = load(ref_prefix)
    decl = json.load(open(os.path.join(SPEC, 'intended-differences.json')))
    built = {k: v for k, v in decl.get('built_names', {}).items() if not k.startswith('_')}
    replaced = {k: v for k, v in decl.get('replaced_by', {}).items() if not k.startswith('_')}
    gen_keys = {k: i for i, k in enumerate(gh['keys'])}
    ref_keys = {k: i for i, k in enumerate(rh['keys'])}
    gf0, gf1 = gh['frames']; rf0 = rh['frames'][0]
    frames = list(range(gf0, gf1 + 1))
    fails = []          # (frame, key, kind, detail)
    judged = {'matrix': 0, 'presence': 0, 'colour': 0, 'head_geometry': 0, 'camera_px': 0}

    def gidx(f): return f - gf0
    def ridx(f): return f - rf0
    def drawn_mask(h, d):
        sc = np.linalg.norm(d['mw'][:, :, :3, :3], axis=2).max(2)
        # non-finite scale counts as drawn, so it is judged (and fails) instead of hidden
        return (d['pres'] == 1) & ((sc > 1e-3) | ~np.isfinite(sc))
    gdrawn, rdrawn = drawn_mask(gh, g), drawn_mask(rh, r)
    def present(h, d, f, i):
        fi = (f - h['frames'][0])
        m = gdrawn if h is gh else rdrawn
        return 0 <= fi < h['n_frames'] and bool(m[fi, i])

    # head-geometry entries: v6 heads whose declared difference is the standard head geometry
    head_entries = {}
    for e in decl['differences']:
        if e['id'] in ('axis-head-size-lift', 'arrow-world-size'):
            for o in e['objects']:
                head_entries[o] = e
    leader_objects = set()
    for e in decl['differences']:
        if e['id'] == 'leader-rig-ends':
            leader_objects = set(e['objects'])
    leaders_spec = {}
    _ls = json.load(open(os.path.join(SPEC, 'leaders.json')))
    for it in (_ls.get('items') or []) + (_ls.get('more_items') or []):
        leaders_spec[it['id']] = it

    def leader_fail(f, name):
        it = leaders_spec.get(name)
        if it is None:
            return 'no leaders.json item'
        M = g['mw'][gidx(f), gen_keys[name]]
        start = M[:3, 3]
        axis = M[:3, 1]; length = float(np.linalg.norm(axis))
        if not math.isfinite(length):
            return 'leader ends non-finite'
        if length <= 1e-9:
            return 'zero length'
        end = start + axis
        errs = {}
        for tag, pt, spec_end in (('start', start, it['from']), ('end', end, it['to'])):
            anchor = spec_end['obj']
            if anchor not in gen_keys:
                return 'anchor %r missing' % anchor
            A = np.vstack([g['mw'][gidx(f), gen_keys[anchor]], [0, 0, 0, 1]])
            want = (A @ np.append(spec_end['local'], 1.0))[:3]
            errs[tag] = err(np.linalg.norm(pt - want))
        # radius is baked into the mesh (unit_cylinder_y(radius)); object scale must stay 1 in X/Z
        errs['radius'] = err(max(abs(float(np.linalg.norm(M[:3, 0])) - 1.0), abs(float(np.linalg.norm(M[:3, 2])) - 1.0)))
        bad = {k: round(v, 6) for k, v in errs.items() if v > (0.05 if k == 'radius' else 2e-3)}
        return ('leader ends %s' % bad) if bad else None

    sign_objects = set()
    for e in decl['differences']:
        if e['id'] == 'workshop-sign-linked':
            sign_objects = set(e['objects'])
    bead_objects = set()
    for e in decl['differences']:
        if e['id'] == 'bead-on-arrow':
            bead_objects = set(e['objects'])

    def bead_fail(f, name):
        """U3-BEAD-ON-ARROW: the bead rides the built speedboat arrow, seated at hub
        height where v6 sat lower, so matrix equality would judge the lift as a defect
        and a bead left at the v6 height (off the GEN shaft) as correct. Judged by
        geometry instead: GEN position = GEN shaft tail + GEN axis x the v6
        along-distance (from the v6 Vector origin along the v6 shaft axis) + up x the
        v6 height above its hub; GEN basis = axis/perp/up frame x v6 basis norms.
        Presence is judged separately (the entry declares presence_judged), so a bead
        missing on a drawn frame still FAILs."""
        for need, keys in (('Shaft | speedboat', gen_keys), ('Shaft | speedboat', ref_keys),
                           ('Vector | speedboat', ref_keys)):
            if need not in keys:
                return '%r missing' % need
        Sm = g['mw'][gidx(f), gen_keys['Shaft | speedboat']]
        tail = Sm[:3, 3]; axis = Sm[:3, 0]
        n = float(np.linalg.norm(axis))
        if not math.isfinite(n) or n <= 1e-12:
            return 'bead geometry shaft axis degenerate'
        axis = axis / n
        Vm_shaft = r['mw'][ridx(f), ref_keys['Shaft | speedboat']]
        vaxis = Vm_shaft[:3, 2]; vn = float(np.linalg.norm(vaxis))
        if not math.isfinite(vn) or vn <= 1e-12:
            return 'bead geometry v6 shaft axis degenerate'
        vaxis = vaxis / vn
        hub = r['mw'][ridx(f), ref_keys['Vector | speedboat']][:3, 3]
        Bm = g['mw'][gidx(f), gen_keys[name]]; Vm = r['mw'][ridx(f), ref_keys[name]]
        along = float(np.dot(Vm[:3, 3] - hub, vaxis))
        want_pos = tail + axis * along + np.array([0.0, 0.0, Vm[2, 3] - hub[2]])
        perp = np.array([-axis[1], axis[0], 0.0])
        scales = np.linalg.norm(Vm[:3, :3], axis=0)
        want_basis = np.column_stack([axis * scales[0], perp * scales[1],
                                      np.array([0.0, 0.0, scales[2]])])
        errs = {'pos': float(np.linalg.norm(Bm[:3, 3] - want_pos)),
                'basis': float(np.abs(Bm[:3, :3] - want_basis).max())}
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: round(v, 6) for k, v in errs.items() if v > 1e-3}
        return ('bead geometry %s' % bad) if bad else None
    arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))
    hist = {x['id']: x for x in arrows['history_axis']}
    hist_place = arrows.get('history_axis_placement', {})

    # --- boat arrowheads (U3-C3-MAP-ARROWS-PREP, Dec 26 2026): v6 cone name -> GEN name, derived from
    # the v6 dump parentage (sdna-v6.json objects: Arrowhead.0NN parent == 'Head | <boat>'), checked
    # against settled head positions. Declared here while intended-differences.json is owned by the
    # lines fix; a built_names entry there for the same v6 name must agree, else FAIL by name. Every
    # map_arrows boat must have exactly one mapping, and a drawn v6 Arrowhead.NNN with no mapping
    # FAILs by name below -- never a KeyError, never silently unjudged (REV-U3-GEN-BUILD archive 4).
    BOAT_BUILT_NAMES = {
        'Arrowhead.002': 'Arrowhead | galleon', 'Arrowhead.003': 'Arrowhead | yacht',
        'Arrowhead.004': 'Arrowhead | runabout', 'Arrowhead.005': 'Arrowhead | canoe',
        'Arrowhead.006': 'Arrowhead | kayak', 'Arrowhead.007': 'Arrowhead | coracle',
        'Arrowhead.008': 'Arrowhead | longship', 'Arrowhead.009': 'Arrowhead | trireme',
        'Arrowhead.010': 'Arrowhead | carrack', 'Arrowhead.011': 'Arrowhead | hovercraft',
        'Arrowhead.012': 'Arrowhead | houseboat', 'Arrowhead.013': 'Arrowhead | speedboat',
    }
    map_items = {x['id']: x for x in arrows['map_arrows']['items']}
    boats_map = {b['boat']: b for b in json.load(open(os.path.join(SPEC, 'boats_map.json')))['boats']}
    hub = json.load(open(os.path.join(SPEC, 'sets.json')))['grid']['instance']['origin']
    mapped_boats = []
    for v6name, genname in sorted(BOAT_BUILT_NAMES.items()):
        boat = genname.split('| ', 1)[1] if genname.startswith('Arrowhead | ') else None
        if boat not in map_items:
            fails.append((gf0, v6name, 'boat-built-name-unknown-boat', genname)); continue
        if v6name in built and built[v6name] != genname:
            fails.append((gf0, v6name, 'boat-built-name-conflict',
                          'intended-differences %r vs compare %r' % (built[v6name], genname))); continue
        mapped_boats.append(boat)
        built.setdefault(v6name, genname)
    for boat in sorted(map_items):
        if mapped_boats.count(boat) != 1:
            fails.append((gf0, boat, 'boat-no-built-name',
                          'map_arrows boat has %d built_names mappings' % mapped_boats.count(boat)))

    def head_geometry_fail(f, v6name, genname):
        """Declared standard head, judged through its draw-on, not as a static arrow.

        Rig grammar (kit/arrow_layer, anim.json History vector scale keys, same keys v6 carries):
        the Vector root scales anisotropically -- local X by the draw-on fraction q (0 -> 1 over
        the grow), local Y/Z by the cross-section pop p (1e-5 -> 1 in 3 frames, then 1). So on a
        grow frame the evaluated cone is head_len*q long and base_d*p across: a squat cone at the
        shaft end, exactly as v6 draws it. What must hold every drawn frame: q and p equal v6's
        own basis scales (v6 head local Z = axial, X/Y = cross-section), shaft length =
        (length - head_len)*q, head base on the rod axis at the shaft end, cone tip at
        tail + length*q, axis = rod axis, cone seated (lowest point >= tray). At q = p = 1 these
        are the declared settled dims (head_len = 8.5*shaft_d capped, base = 0.80*head_len)."""
        rod_id = genname.split('| ', 1)[1]
        rod = 'Rod | ' + rod_id
        if rod not in gen_keys:
            return 'rod %r missing' % rod
        shaft_d = hist[rod_id]['shaft_d']; length = hist[rod_id]['length']
        head_len = min(8.5 * shaft_d, 0.35 * length); base_d = 0.80 * head_len
        Rm = g['mw'][gidx(f), gen_keys[rod]]; Hm = g['mw'][gidx(f), gen_keys[genname]]
        Vm = r['mw'][ridx(f), ref_keys[v6name]]
        # GEN head local +X = arrow direction; Rod origin = tail, basis X = shaft length;
        # Arrowhead origin = cone base centre, tip at +head_len in local X (mesh-baked dims).
        axis = Rm[:3, 0] / max(np.linalg.norm(Rm[:3, 0]), 1e-12)
        shaft_len = float(np.linalg.norm(Rm[:3, 0]))
        q = float(np.linalg.norm(Hm[:3, 0]))        # axial draw-on fraction
        p = float(np.linalg.norm(Hm[:3, 1]))        # cross-section pop
        haxis = Hm[:3, 0] / max(q, 1e-12)
        base_c = Hm[:3, 3]
        tip = Rm[:3, 3] + axis * length * q
        errs = {
            'axis': float(np.abs(haxis - axis).max()),
            'base_off_axis': float(np.linalg.norm((base_c - Rm[:3, 3]) - axis * np.dot(base_c - Rm[:3, 3], axis))),
            'base_at_shaft_end': abs(float(np.dot(base_c - Rm[:3, 3], axis)) - shaft_len),
            'tip_gap': float(np.linalg.norm((base_c + haxis * head_len * q) - tip)),
            'shaft_len': abs(shaft_len - (length - head_len) * q),
            'axial_scale_vs_v6': abs(q - float(np.linalg.norm(Vm[:3, 2]))),
            'cross_scale_vs_v6': abs(p - float(np.linalg.norm(Vm[:3, 0]))),
            'cross_z_vs_y': abs(float(np.linalg.norm(Hm[:3, 2])) - p),
            'rod_cross_vs_v6': abs(float(np.linalg.norm(Rm[:3, 1])) - float(np.linalg.norm(Vm[:3, 0]))),
        }
        # absolute placement (a whole-arrow shift must fail, not just head-vs-rod relations):
        place = hist_place.get(rod_id)
        if place:
            sx, sy = place['start']; ex, ey = place['end']
            want_tail = np.array([sx, sy, hist[rod_id]['surface_z'] + base_d / 2.0])
            want_axis = np.array([ex - sx, ey - sy, 0.0]); want_axis = want_axis / np.linalg.norm(want_axis)
            errs['tail_pos'] = float(np.linalg.norm(Rm[:3, 3] - want_tail))
            errs['axis_vs_placement'] = float(np.abs(axis - want_axis).max())
        low = base_c[2] - (base_d / 2.0) * p
        if not math.isfinite(low) or low < hist[rod_id]['surface_z'] - 1e-4:
            errs['sunk'] = hist[rod_id]['surface_z'] - low
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('head geometry %s' % bad) if bad else None


    def boat_plan(boat):
        """Declared boat arrow geometry: standard head (static overlap factor applied), tail at the
        hub on the seat height, axis from the story angle. One source: arrows.json + boats_map.json."""
        e = map_items[boat]
        ov = e.get('overlap')
        factor = ov['factor'] if ov and ov.get('timing') == 'static' else 1.0
        hl = min(8.5 * e['shaft_d'], 0.35 * e['length']) * factor
        hb = 0.80 * min(8.5 * e['shaft_d'], 0.35 * e['length']) * factor
        ang = math.radians(boats_map[boat]['angle_deg'])
        axis = np.array([math.cos(ang), math.sin(ang), 0.0])
        tail = np.array([hub[0], hub[1], e['surface_z'] + hb / 2.0 + e.get('clearance', 0.0)])
        return e, hl, hb, axis, tail

    def boat_shaft_fail(f, boat):
        """GEN shaft construction differs from v6 (origin at the tail, basis X = drawn shaft length,
        radius baked) so it is judged by geometry, not matrix equality: tail at the hub seat, axis =
        v6's own shaft axis (basis Z normalised) on that frame, cross-section basis 1, drawn-length
        fraction equal to v6's (shaft basis Z / length) on every drawn frame. The axis is judged
        against v6, never the story angle: a heading episode turns the arrow off its story angle
        (speedboat f3706-3847, -61.0 to -37.6 deg, deviation max 0.3079) and a correct GEN build
        of it FAILed the story-angle judge while a heading frozen at the story angle PASSed
        (U3-COMPARE-EPISODE-AXIS, Dec 26 2026). Outside episodes v6 sits on the story angle, so
        the two judges coincide there."""
        e, hl, hb, axis, tail = boat_plan(boat)
        Sm = g['mw'][gidx(f), gen_keys['Shaft | ' + boat]]
        Vm = r['mw'][ridx(f), ref_keys['Shaft | ' + boat]]
        drawn = float(np.linalg.norm(Sm[:3, 0]))
        errs = {
            'tail_pos': float(np.linalg.norm(Sm[:3, 3] - tail)),
            'shaft_axis': _axis_err(Sm[:3, 0], Vm[:3, 2]),
            # cross-section basis = root pop (Vector scale 1e-5 -> 1 over the first 2 drawn frames),
            # equal to v6's shaft cross basis on every frame, 1.0 once settled
            'shaft_cross': max(abs(float(np.linalg.norm(Sm[:3, 1])) - float(np.linalg.norm(Vm[:3, 0]))),
                               abs(float(np.linalg.norm(Sm[:3, 2])) - float(np.linalg.norm(Vm[:3, 1])))),
            'drawn_fraction_vs_v6': abs(drawn / (e['length'] - hl)
                                        - float(np.linalg.norm(Vm[:3, 2])) / e['length']) * e['length'],
        }
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('boat shaft geometry %s' % bad) if bad else None

    def boat_head_fail(f, boat, v6name):
        """GEN cone (origin = base centre, local +X = axis, mesh dims = declared head) judged through
        its pop: base on the GEN shaft end (tail + GEN shaft basis X, which is GEN axis x drawn),
        axis = v6's shaft axis on that frame (heading episodes, see boat_shaft_fail), basis pop
        equal to v6's head basis scale on every drawn frame, cone seated on the tray. Settled dims
        are the declared head_len/base_d (static overlap factor included, e.g. canoe/kayak x0.826
        in C3 as in v6)."""
        e, hl, hb, axis, tail = boat_plan(boat)
        shaft = 'Shaft | ' + boat
        if shaft not in gen_keys:
            return 'boat shaft %r missing' % shaft
        if shaft not in ref_keys:
            return 'v6 boat shaft %r missing' % shaft
        Sm = g['mw'][gidx(f), gen_keys[shaft]]
        Hm = g['mw'][gidx(f), gen_keys['Arrowhead | ' + boat]]
        Vm = r['mw'][ridx(f), ref_keys[v6name]]
        Vm_shaft = r['mw'][ridx(f), ref_keys[shaft]]
        p = float(np.linalg.norm(Hm[:3, 1]))
        errs = {
            'head_axis': _axis_err(Hm[:3, 0], Vm_shaft[:3, 2]),
            'base_at_shaft_end': float(np.linalg.norm(Hm[:3, 3] - (tail + Sm[:3, 0]))),
            'pop_vs_v6': abs(p - float(np.linalg.norm(Vm[:3, 0]))),
            'cross_z_vs_y': abs(float(np.linalg.norm(Hm[:3, 2])) - p),
            'axial_vs_pop': abs(float(np.linalg.norm(Hm[:3, 0])) - p),
        }
        low = Hm[2, 3] - (hb / 2.0) * p
        if not math.isfinite(low) or low < e['surface_z'] - 1e-4:
            errs['sunk'] = e['surface_z'] - low
        errs = {k: err(v) for k, v in errs.items()}
        bad = {k: v for k, v in errs.items() if v > 1e-3}
        return ('boat head geometry %s' % bad) if bad else None

    # --- finite guard, independent of every branch below (REV-U3-COMPARE-NAN-FIX must-fix):
    # some drawn objects get no error computed (presence difference declared, e.g. the sign drawn
    # in GEN but hidden in v6; replaced_by replacements judged by existence only; GEN-only declared
    # objects). A NaN there must still FAIL. Every DRAWN rendered key on both sides, every frame of
    # the GEN range: world matrix and object colour all finite, else one FAIL per key by name.
    judged['finite'] = 0
    for side, h, d, m, f0 in (('gen', gh, g, gdrawn, gf0), ('ref', rh, r, rdrawn, rf0)):
        lo, hi = gf0 - f0, gf1 - f0 + 1
        for name, i in (gen_keys if side == 'gen' else ref_keys).items():
            if h['types'][name] not in RENDERED:
                continue
            dm = m[lo:hi, i]
            if not dm.any():
                continue
            judged['finite'] += int(dm.sum())
            bad = dm & ~(np.isfinite(d['mw'][lo:hi, i]).all(axis=(1, 2)) &
                         np.isfinite(d['col'][lo:hi, i]).all(axis=1))
            if bad.any():
                fb = np.nonzero(bad)[0]
                fails.append((int(fb[0]) + gf0, name, 'non-finite',
                              '%s matrix/colour non-finite on %d drawn frame(s)' % (side, len(fb))))

    # --- story-order removals (U3-NO-ZAXIS-LEADER, Hadi Dec 26 2026 01:02/01:05): a difference entry may declare
    # `removed_v6` (v6 keys the story removes) and `must_not_draw_gen` (GEN keys the story forbids, e.g. the Z
    # spindle before the Z axis is introduced). Judged, never exempted: each such name drawn in GEN on ANY frame of
    # the range FAILs; a removed_v6 name absent from v6 FAILs (stale entry).
    removed_v6, forbid_gen = set(), set()
    for e in decl['differences']:
        removed_v6.update(e.get('removed_v6', [])); forbid_gen.update(e.get('must_not_draw_gen', []))
    judged['removed'] = 0
    for name in sorted(removed_v6):
        if name not in ref_keys:
            fails.append((gf0, name, 'removed-not-in-v6', 'stale removed_v6 entry'))
    for name in sorted(removed_v6 | forbid_gen):
        judged['removed'] += 1
        if name in gen_keys and gdrawn[:, gen_keys[name]].any():
            fb = np.nonzero(gdrawn[:, gen_keys[name]])[0]
            fails.append((int(fb[0]) + gf0, name, 'drawn-but-removed', 'drawn on %d GEN frame(s)' % len(fb)))

    # --- every rendered v6 key present in range: judged, mapped, or declared replaced
    declared_gen = set()
    for v6name, genname in built.items():
        declared_gen.add(genname)
    for v6name, gens in replaced.items():
        declared_gen.update(gens)
    for name, ri in ref_keys.items():
        if rh['types'][name] not in RENDERED:
            continue
        pres_frames = [f for f in frames if rdrawn[f - rf0, ri]]
        if not pres_frames:
            continue
        if name in removed_v6:              # judged above: must not be drawn in GEN
            continue
        if name in replaced:
            for gn in replaced[name]:
                if gn not in gen_keys:
                    fails.append((pres_frames[0], name, 'replacement-missing', gn))
            continue
        genname = built.get(name, name)
        if genname not in gen_keys:
            kind = ('boat-arrowhead-no-built-name' if re.fullmatch(r'Arrowhead\.\d+', name)
                    else 'missing-in-gen')
            fails.append((pres_frames[0], name, kind, genname)); continue
        gi = gen_keys[genname]
        for f in frames:
            rp = present(rh, r, f, ri); gp = present(gh, g, f, gi)
            judged['presence'] += 1
            if rp != gp:
                # presence may differ only where a declared entry covers this object+frame
                covered = any(name in e['objects'] and _span(e, f) and not e.get('presence_judged')
                              for e in decl['differences'])
                if not covered:
                    fails.append((f, name, 'presence', 'ref %s gen %s' % (rp, gp)))
                continue
            if not rp:
                continue
            if name in leader_objects:
                judged['leader'] = judged.get('leader', 0) + 1
                why = leader_fail(f, name)
                if why:
                    fails.append((f, name, 'leader-ends', why))
            elif name in sign_objects:
                judged['sign'] = judged.get('sign', 0) + 1
                if not (g['mw'][gidx(f), gi][1, 3] > 3.5):   # at the back of the workshop, drawn
                    fails.append((f, name, 'sign-place', 'y=%.3f' % g['mw'][gidx(f), gi][1, 3]))
            elif name in bead_objects:
                judged['bead'] = judged.get('bead', 0) + 1
                why = bead_fail(f, name)
                if why:
                    fails.append((f, name, 'bead-geometry', why))
            elif name.startswith('Shaft | ') and name.split('| ', 1)[1] in map_items:
                judged['boat_arrow'] = judged.get('boat_arrow', 0) + 1
                why = boat_shaft_fail(f, name.split('| ', 1)[1])
                if why:
                    fails.append((f, name, 'boat-shaft-geometry', why))
            elif name in head_entries and genname in gen_keys and _span(head_entries[name], f):
                judged['head_geometry'] += 1
                boat = genname.split('| ', 1)[1] if genname.startswith('Arrowhead | ') else None
                why = (boat_head_fail(f, boat, name) if boat in map_items
                       else head_geometry_fail(f, name, genname))
                if why:
                    fails.append((f, name, 'head-geometry', why))
            else:
                judged['matrix'] += 1
                e = err(np.abs(g['mw'][gidx(f), gi] - r['mw'][ridx(f), ri]).max())
                if e > TOL:
                    fails.append((f, name, 'matrix', 'err %.3e' % e))
            judged['colour'] += 1
            ce = err(np.abs(g['col'][gidx(f), gi] - r['col'][ridx(f), ri]).max())
            if ce > COL_TOL:
                fails.append((f, name, 'colour', 'err %.3e' % ce))

    # --- every rendered GEN key present in range must be declared or in v6
    for name, gi in gen_keys.items():
        if gh['types'][name] not in RENDERED:
            continue
        if not gdrawn[:, gi].any():
            continue
        if name in declared_gen or name in ref_keys:
            continue
        fails.append((gf0, name, 'undeclared-in-gen', ''))

    # --- camera in pixels: project reference origins through both cameras
    cam = rh['camera_key']
    gcam = gh.get('camera_key_exact') or cam   # the scene camera's own row (a linked set may carry a same-named rest camera first)
    rcam = rh.get('camera_key_exact') or cam
    if gcam in gen_keys and rcam in ref_keys:
        res = rh.get('res') or [1280, 720]
        lens_r = _chan(rh, r, cam + '|lens'); lens_g = _chan(gh, g, cam + '|lens')
        worst = (0.0, None)
        sample = [n for n, i in ref_keys.items() if rh['types'][n] in RENDERED]
        for f in frames:
            for name in sample[::37]:   # deterministic spread of reference points
                if not present(rh, r, f, ref_keys[name]):
                    continue
                p = r['mw'][ridx(f), ref_keys[name]][:3, 3]
                pr = _project(p, r['mw'][ridx(f), ref_keys[rcam]], lens_r, f, rf0, res)
                pg = _project(p, g['mw'][gidx(f), gen_keys[gcam]], lens_g, f, gf0, res)
                if pr is None or pg is None:
                    continue
                judged['camera_px'] += 1
                d = err(np.linalg.norm(np.array(pr) - np.array(pg)))
                if d > worst[0]:
                    worst = (d, (f, name))
        if worst[0] > CAM_PX:
            fails.append((worst[1][0], cam, 'camera-px', '%.4f px at %s' % (worst[0], worst[1][1])))
        cam_worst = worst[0] if math.isfinite(worst[0]) else 1e30
    else:
        cam_worst = None
        fails.append((gf0, cam, 'camera-missing', ''))

    verdict = 'PASS' if not fails else 'FAIL'
    proof = {'job': 'U3-COMPARE', 'verdict': verdict, 'n_fails': int(len(fails)),
             'frames': [gf0, gf1], 'gen_sha256': gh.get('sha256_before'),
             'ref_source_sha256': rh.get('sha256_before'), 'judged': judged,
             'camera_worst_px': cam_worst,
             'fails': [list(x) for x in fails[:200]]}
    with open(a.out, 'w') as fh:
        json.dump(proof, fh, indent=1)
    print('U3-COMPARE', verdict, 'fails', len(fails), 'frames', gf0, gf1, 'judged', judged,
          'camera worst px', cam_worst)
    for x in fails[:30]:
        print(' FAIL', x)
    return 0 if verdict == 'PASS' else 1


def _span(entry, f):
    s = entry.get('span', '')
    try:
        lo, hi = s.split('-'); return int(lo) <= f <= int(hi)
    except Exception:
        return False


def _chan(h, d, name):
    return None


def _project(p, cam_mw, lens, f, f0, res):
    if not (np.isfinite(p).all() and np.isfinite(cam_mw).all()):
        return (float('nan'), float('nan'))   # judged as inf px error, never skipped
    C = np.vstack([cam_mw, [0, 0, 0, 1]])
    q = np.linalg.inv(C) @ np.append(p, 1.0)
    if q[2] >= -0.1:
        return None
    # 35 mm lens, 36 mm sensor (spec camera data); focal in px
    focal = 35.0 / 36.0 * res[0]
    x = res[0] / 2.0 + focal * q[0] / -q[2]
    y = res[1] / 2.0 - focal * q[1] / -q[2]
    if abs(x - res[0] / 2.0) > res[0] / 2.0 + 100 or abs(y - res[1] / 2.0) > res[1] / 2.0 + 100:
        return None
    return (x, y)


if __name__ == '__main__':
    sys.exit(main())
