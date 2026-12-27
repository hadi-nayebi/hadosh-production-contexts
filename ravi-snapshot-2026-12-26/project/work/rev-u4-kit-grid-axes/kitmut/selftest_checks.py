"""kit/selftest_checks.py: prove the unit builder's CHECKS before Blender runs them (CHECK-SELFTEST-REF, Dec 25 2026).

    python3 kit/selftest_checks.py [SPEC_DIR] [--relist]   (default unit1-build/spec; exit 1 on FAIL)
    build_unit.main() calls run(spec_dir) first and refuses to start unless it passes.

Every expectation build_unit.verify_* asserts comes from kit/check_expect (the same functions run in Blender).
Here each one is run, in plain Python, against
  POSITIVE control  the approved reference where the spec declares one, else the spec's own declared
                    layers (see below) -> must PASS;
  NEGATIVE controls known-bad versions of the expectation, derived from the spec under test, including
                    the three wrong expectations that stopped the GEN build on Dec 25 00:58-01:06
                    (pencil hybrid, dash shared count, hide listing without rails) -> each must FAIL.
Why: three of four GEN build stops that night were the check being wrong, each found one Blender session at a time
on the critical path. A check is code; it needs a positive and a negative control before it gates anything.

GENERALISED (U2-SELFTEST-GEN, Dec 25 2026): the case list is enumerated from the spec under test, never
from Unit 1 constants. Finite feature list, each read from the spec itself:
  - render range (render.json frame_start/frame_end) -> proof/hide frames are its quantiles;
  - a per-frame reference dump declared in INDEX.json inputs (a dump*.json whose content actually has
    per_frame objects with mw; Unit 1 declares one, Unit 2's evaluated dump is binary columns, so no
    per-frame reference) -> composition/camera/hide are compared against it at its own frames;
    without one, composition/camera/hide are proven spec-internally (completeness, finiteness, channel
    oracle, run complement/partition) and the vs-reference proof stays with that unit's round-trip /
    compare jobs, which already run every frame;
  - camera rig (camera.json rig) vs keyed camera (anim channels on the camera object);
  - pencil rig (an anim.json rigs entry whose asserts.ref declares the pencil reference);
  - ink-dash strokes (assets.json procedural entry pointing at a dash spec; its proof is the entry's
    'proof' path when declared, else the Unit 1 proof file when it exists and matches the stroke count
    -- a dash spec with no proof FAILS closed, it does not pass vacuously);
  - hide layer (the unit's own *-hide-render.json, spec_eval.hide_layer_name) and its schema
    (hidden_runs vs visible runs + always_visible/always_hidden);
  - fades layer (fades.json groups) vs none;
  - owner resolution (assets animated groups / declared animated_root vs layout parents):
    every anim owner in an animated group resolves to exactly one editable object under the
    override model (U2-BUILDER-DUP-OWNER), and every anim/static/look owner that must come
    from assets.library resolves to exactly one ID in that file's real census
    (kit/blend_census; U2-BUILDER-STATIC-OWNER).
A feature the spec does not declare gets no case: Unit 1 (rig + pencil + dash + reference) runs the
original 23 cases; Unit 2 (keyed camera, visible-runs hide, fades, no pencil/dash/reference) runs its
own applicable set. A feature DECLARED but missing/wrong-shape (pencil asserts.ref, dash spec, dash
proof) FAILS CLOSED with its case slots present as FAILs -- declaration present + target absent is
never fewer cases passing (REV-U2-SELFTEST-GEN). Declaration is read through the same oracle the
builder uses (check_expect.pencil_rig / dash_entry), so self-test and builder cannot disagree. Placeholder / two-hide-layer known-bads mutate a copy of the actual spec's own
INDEX/fades/intended-differences/hide files, so a broken layer fails on that spec, not on a fixture.
Plus, with --relist, the re-list (unit1-inventory/recheck_gen/recheck.py) own selftest when present.
"""
import copy, json, math, os, sys, time
import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import spec_eval as E      # noqa: E402
import check_expect as X   # noqa: E402
import ink_dash            # noqa: E402
import sparse_keys as SK   # noqa: E402
import arrow_layer as AL   # noqa: E402  (arrow-built object names: arrow_names)
import leader_rig as LR    # noqa: E402  (leader-built object names: leader_object_names)
import chunk_scope as CS   # noqa: E402  (builder-read file set + TODO semantics: NOT_SPEC/POST_BUILD/_todos)

P = lambda *a: os.path.join(ROOT, *a)
CAM_PX = 0.05              # camera rig vs reference keyed camera (roundtrip D tolerance)
PEN_TOL = 2e-5             # pencil tip/eraser world points vs reference dump (outside the drawing span)


def _quantile_frames(start, end):
    return sorted({start + round(q * (end - start)) for q in (0.0, 0.25, 0.5, 0.75, 1.0)})


def _declared_json(path, what):
    """(data, problem) for a file a declared feature points at. Missing path/file, invalid
    JSON or a non-object document is a problem (fail closed), never a silent no-case."""
    if not isinstance(path, str) or not path:
        return None, (what + ' declared but path missing/wrong shape', repr(path))
    if not os.path.exists(P(path)):
        return None, (what + ' declared but file missing', path)
    try:
        data = json.load(open(P(path)))
    except Exception as e:
        return None, (what + ' declared but unreadable/invalid JSON', path, str(e)[:120])
    if not isinstance(data, dict):
        return None, (what + ' declared but wrong shape (not a JSON object)', path)
    return data, None


def _pencil_shape(pr, path):
    """Finite shape the pencil cases dereference; anything else is declared-but-wrong-shape."""
    for k in ('pencil', 'tilt_child', 'eraser_local_z', 'frames', 'asserts'):
        if k not in pr:
            return ('pencil reference wrong shape, missing ' + k, path)
    if not (isinstance(pr['pencil'], str) and pr['pencil']
            and isinstance(pr['tilt_child'], str) and pr['tilt_child']):
        return ('pencil reference wrong shape, pencil/tilt_child not names', path)
    if not isinstance(pr['eraser_local_z'], (int, float)) or isinstance(pr['eraser_local_z'], bool):
        return ('pencil reference wrong shape, eraser_local_z not a number', path)
    if not isinstance(pr['frames'], dict) or not pr['frames']:
        return ('pencil reference wrong shape, frames not a non-empty object', path)
    A = pr['asserts']
    if not isinstance(A, dict):
        return ('pencil reference wrong shape, asserts not an object', path)
    for k in ('drawing_frames', 'frames'):
        v = A.get(k)
        if not (isinstance(v, (list, tuple)) and len(v) == 2
                and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)):
            return ('pencil reference wrong shape, asserts.' + k + ' not [start, end]', path)
    return None


def _arrow_built(d, layout):
    """(names, problems): every object the arrow layer builds for this spec, by the
    builders' own naming functions (arrow_layer.arrow_names over arrows.json map +
    history entries, leader_rig.leader_object_names over leaders.json items +
    more_items) -- KIT-CONSUMERS-ARROW-LAYER. Anim owners and hide rows naming these
    objects resolve to the layer's created objects, not to a library census or the
    layout (merged Unit 3: 63 anim-owner rows + 67 hide rows read unknown before).
    No arrows.json = no arrow layer (Unit 1/2): empty, no problem. Declared but
    malformed (arrows/leaders wrong shape, entry without id, duplicate built name,
    leaders without arrows, a built name already in layout) is a named problem,
    never a silent empty set. Hub/grid objects are not named here: no anim/hide row
    names them today (named limit)."""
    names, probs = set(), []

    def add(new, where):
        for n in new:
            if n in names:
                probs.append('arrow layer: %s builds %r twice' % (where, n))
            names.add(n)

    def entries(doc, where, lists):
        out = []
        if not isinstance(doc, dict):
            probs.append('arrow layer: %s is not an object: %r' % (where, doc))
            return out
        for lst in lists:
            v = doc.get(lst)
            if v is None:
                continue
            if not isinstance(v, list):
                probs.append('arrow layer: %s.%s is not a list: %r' % (where, lst, v))
                continue
            for i, e in enumerate(v):
                if not isinstance(e, dict) or not isinstance(e.get('id'), str) \
                        or not e['id'].strip():
                    probs.append('arrow layer: %s.%s[%d] has no id: %r'
                                 % (where, lst, i, e))
                    continue
                out.append(e['id'])
        return out

    ap = os.path.join(d, 'arrows.json')
    lp = os.path.join(d, 'leaders.json')
    if not os.path.exists(ap):
        if os.path.exists(lp):
            probs.append('arrow layer: leaders.json without arrows.json '
                         '(the layer is declared by arrows.json)')
        return names, probs
    try:
        arrows = json.load(open(ap))
    except Exception as e:
        return names, ['arrow layer: arrows.json unreadable: %s' % (e,)]
    ma = arrows.get('map_arrows') if isinstance(arrows, dict) else None
    if not isinstance(ma, dict):
        probs.append('arrow layer: arrows.map_arrows missing or not an object: %r' % (ma,))
        ma = {}
    for aid in entries(ma, 'arrows.map_arrows', ('items',)):
        add(AL.arrow_names(aid, 'map').values(), 'map arrow %r' % aid)
    for aid in entries(arrows, 'arrows', ('history_axis',)):
        add(AL.arrow_names(aid, 'history').values(), 'history arrow %r' % aid)
    if os.path.exists(lp):
        try:
            leaders = json.load(open(lp))
        except Exception as e:
            probs.append('arrow layer: leaders.json unreadable: %s' % (e,))
            leaders = None
        if leaders is not None:
            for lid in entries(leaders, 'leaders', AL.LEADER_LISTS):
                add(LR.leader_object_names(lid).values(), 'leader %r' % lid)
    clash = sorted(names & set((layout or {}).get('objects') or {}))
    if clash:
        probs.append('arrow layer: built name(s) already in layout %s '
                     '(the shot would hold two objects of one name)' % clash[:8])
    return names, probs


def _load(d):
    d = os.path.abspath(d)
    L = lambda n: json.load(open(os.path.join(d, n + '.json')))
    S = dict(dir=d, layout=L('layout'), anim=L('anim'), camera=L('camera'), assets=L('assets'),
             sets=L('sets'), render=L('render'), look=L('look'))
    S['index'] = L('INDEX') if os.path.exists(os.path.join(d, 'INDEX.json')) else {}
    S['hide_name'] = E.hide_layer_name(d)
    S['hide'] = L(S['hide_name']) if S['hide_name'] else None
    S['fades'] = L('fades') if os.path.exists(os.path.join(d, 'fades.json')) else None
    S['sound'] = L('sound') if os.path.exists(os.path.join(d, 'sound.json')) else None
    S['dictionary_rig'] = L('dictionary_rig') \
        if os.path.exists(os.path.join(d, 'dictionary_rig.json')) else None
    # ink-dash: declared by a procedural ink_dash entry (check_expect.dash_entry, the builder's
    # own declaration oracle). Declared but spec missing/wrong-shape -> dash_problem, and run()
    # keeps the dash case slots as FAILs; not declared -> no dash case at all.
    S['dash'] = S['dash_proof'] = None
    S['dash_declared'] = False; S['dash_problem'] = None
    try:
        ent = X.dash_entry(S['assets'])
    except Exception as e:
        ent = None; S['dash_declared'] = True
        S['dash_problem'] = ('ink-dash declaration wrong shape', str(e)[:160])
    if ent is not None:
        S['dash_declared'] = True
        ds, prob = _declared_json(ent.get('spec'), 'ink-dash spec')
        if prob:
            S['dash_problem'] = prob
        elif not (isinstance(ds.get('strokes'), list) and ds['strokes']
                  and all(isinstance(st, dict) and st.get('name') for st in ds['strokes'])):
            S['dash_problem'] = ('ink-dash spec wrong shape, no strokes', ent.get('spec'))
        elif 'replaces' in ds and not isinstance(ds['replaces'], list):
            S['dash_problem'] = ('ink-dash spec wrong shape, replaces not a list', ent.get('spec'))
        else:
            S['dash'] = ds
            # proof declared-but-missing/wrong-shape: dash_proof stays None and chk_dash
            # fails closed; never crash here and never drop the dash cases.
            proof = ent.get('proof') or 'unit1-fix2/proof/u1-dash-stroke-proof.json'
            try:
                if isinstance(proof, str) and os.path.exists(P(proof)):
                    pf = json.load(open(P(proof))).get('paths')
                    if isinstance(pf, dict) and len(pf) == len(ds['strokes']):
                        S['dash_proof'] = pf
            except Exception:
                S['dash_proof'] = None
    # pencil rig: declared by an anim rigs entry (check_expect.pencil_rig). Declared but
    # asserts.ref missing/wrong-shape -> pencil_problem, case slots kept as FAILs in run().
    S['pencil_ref'] = None
    S['pencil_declared'] = False; S['pencil_problem'] = None
    try:
        rig = X.pencil_rig(S['anim'])
    except Exception as e:
        rig = None; S['pencil_declared'] = True
        S['pencil_problem'] = ('pencil declaration wrong shape', str(e)[:160])
    if rig is not None:
        S['pencil_declared'] = True
        ref = rig['asserts'].get('ref') if isinstance(rig.get('asserts'), dict) else None
        pr, prob = _declared_json(ref, 'pencil reference')
        S['pencil_problem'] = prob or _pencil_shape(pr, ref)
        if S['pencil_problem'] is None:
            S['pencil_ref'] = pr
    # per-frame reference dump: declared in INDEX inputs, proven by its actual shape
    S['ref'] = S['ref_path'] = None
    for path in S['index'].get('inputs', {}):
        if 'dump' in os.path.basename(path).lower() and path.endswith('.json') \
                and os.path.exists(P(path)) and os.path.getsize(P(path)) < 20_000_000:
            try:
                cand = json.load(open(P(path)))
            except Exception:
                continue
            pf = cand.get('per_frame') if isinstance(cand, dict) else None
            if pf and all('objects' in v for v in pf.values()):
                S['ref'], S['ref_path'] = cand, path
                break
    start, end = S['render']['frame_start'], S['render']['frame_end']
    S['proof_frames'] = sorted(map(int, S['ref']['per_frame'])) if S['ref'] else _quantile_frames(start, end)
    S['hide_frames'] = sorted(set(S['proof_frames']) | set(_quantile_frames(start, end)))
    S['arrow_built'], S['arrow_problems'] = _arrow_built(d, S['layout'])
    S['features'] = dict(reference=S['ref_path'], camera_rig=bool(S['camera'].get('rig')),
                         pencil=S['pencil_declared'], dash=S['dash_declared'],
                         hide_layer=S['hide_name'], fades=bool(S['fades']),
                         arrow_layer=len(S['arrow_built']),
                         frame_start=start, frame_end=end)
    return S


# ------------------------------------------------------------------ checks: (S, expectation provider) -> (ok, evidence)
def chk_composition(S, targets=X.composition_targets, frames=None):
    lay, anim = S['layout'], S['anim']
    frames = frames or S['proof_frames']
    names = X.composition_names(lay)
    if S['pencil_ref']:
        span = X.rig_drawing_span(S['pencil_ref'])
        inside = [f for f in frames if span[0] <= f <= span[1]]
        if inside:
            return False, dict(proof_frames_inside_rig_span=inside, span=span)
    if not names:
        return False, 'no composition objects in spec'
    if S['ref'] is None:
        # spec-internal: every named object resolves through its parent chain to a finite world
        # matrix at every proof frame (vs-reference is the unit round-trip/compare job's proof)
        bad, n, worst = [], 0, 0.0
        rig = E.rig_subtree(lay)
        for f in frames:
            W = targets(lay, anim, f, names)
            if set(W) != set(names):
                bad.append((f, 'names differ', sorted(set(names) ^ set(W))[:4])); continue
            oracle = E.world_matrices(lay, anim, f, names)
            for nm in names:
                M = np.asarray(W[nm], float); n += 1
                if M.shape != (4, 4) or not np.isfinite(M).all() \
                        or float(np.abs(M[3] - [0, 0, 0, 1]).max()) > 1e-9:
                    bad.append((f, nm, 'not a finite world matrix')); continue
                if nm not in rig:   # rig subtree: reference composition, finite-only here
                    e = float(np.abs(M - oracle[nm]).max()); worst = max(worst, e)
                    if e > X.COMP_TOL:
                        bad.append((f, nm, round(e, 6)))
        return not bad, dict(compared=n, worst=worst, frames=frames, bad=bad[:6], reference=None)
    ref = S['ref']
    bad, worst, missing, n = [], 0.0, [], 0
    for f in frames:
        fr = ref['per_frame'].get(str(f))
        if fr is None:
            return False, dict(no_reference_frame=f)
        W = targets(lay, anim, f, names)
        for nm in names:
            if X.composition_intended(lay, nm, f):
                continue
            o = fr['objects'].get(nm)
            if o is None:
                missing.append(nm); continue
            e = float(np.abs(W[nm] - np.array(o['mw'])).max()); n += 1
            worst = max(worst, e)
            if e > X.COMP_TOL:
                bad.append((f, nm, round(e, 6)))
    return (not bad and not missing), dict(compared=n, worst=worst, bad=len(bad), first_bad=bad[:6], missing=missing[:6])


def _camera_name(S):
    return [n for n, o in S['layout']['objects'].items() if o['type'] == 'CAMERA'][0]


def _keyed_camera_oracle(S, f):
    """Camera loc/rot at f read straight from the spec's own channels (sparse_keys evaluator,
    layout rest + static + animated), independent of spec_eval's parent/mpi composition path."""
    cn = _camera_name(S); o = S['layout']['objects'][cn]
    v = dict(location=list(o['loc']), rotation_euler=list(o['rot_euler']))
    for s in S['anim'].get('static', []):
        if s['owner'] == cn and s['path'] in v:
            v[s['path']][s['index']] = s['value']
    for c in S['anim']['channels']:
        if c['owner'] == cn and c['path'] in v:
            v[c['path']][c['index']] = SK.eval_fcurve(c['keys'], f, c.get('extend', 'CONSTANT'))
    return v


def chk_camera(S, provider=None, frames=None):
    """provider(S, f) -> expected camera world matrix; default is the spec's own declaration
    (dolly rig matrix, or layout+anim composition for a keyed camera)."""
    cam, lay = S['camera'], S['layout']
    frames = frames or S['proof_frames']
    cn = _camera_name(S)
    if provider is None:
        provider = (lambda S_, f: E.camera_rig_matrix(cam, f)) if cam.get('rig') \
            else (lambda S_, f: E.world_matrices(lay, S['anim'], f, [cn])[cn])
    if cam.get('rig') and S['ref'] is not None:
        ref = S['ref']; worst = (0.0, None)
        for f in frames:
            fr = ref['per_frame'][str(f)]['objects']
            A = np.array(fr[cn]['mw']); B = provider(S, f)
            for nm, o in fr.items():
                if nm == cn: continue
                p = np.array(o['mw'])[:3, 3]
                a = E.project(A, p)
                if a is None or not (-100 < a[0] < 1380 and -100 < a[1] < 820): continue
                b = E.project(B, p)
                e = 1e9 if b is None else float(np.abs(a - b).max())
                if e > worst[0]: worst = (e, f)
        return worst[0] <= CAM_PX, dict(worst_px=worst[0], frame=worst[1], tol=CAM_PX)
    if cam.get('rig'):
        # No reference dump: the expectation is the spec's own rail, evaluated by
        # spec_eval.camera_rig_matrix (one source of truth -- straight lerp for Unit 1,
        # curved Bezier rails by arc length for Units 2/3). The old model only required
        # the position inside the start/end box, i.e. a straight dolly segment: Unit 3's
        # rail bulges 2.36 u outside that box, so the correct camera failed at f1022
        # (KIT-CHECK-CAMERA-CURVED-RAIL), while a wrong rotation/aim inside the box
        # passed. Full-matrix compare at COMP_TOL, same as the keyed branch below.
        bad, worst = [], 0.0
        for f in frames:
            M = np.asarray(provider(S, f), float)
            if M.shape != (4, 4):
                bad.append((f, 'not a 4x4 matrix', list(M.shape))); continue
            if not np.isfinite(M).all():
                bad.append((f, 'not finite')); continue
            e = float(np.abs(M - E.camera_rig_matrix(cam, f)).max())
            worst = max(worst, e)
            if e > X.COMP_TOL:
                bad.append((f, 'off the spec rail', round(e, 6)))
        return not bad, dict(frames=frames, worst=worst, bad=bad[:4],
                             reference=None, oracle='spec rail (spec_eval rig eval)')
    bad, worst = [], 0.0
    for f in frames:
        M = np.asarray(provider(S, f), float); v = _keyed_camera_oracle(S, f)
        want = E.trs(v['location'], v['rotation_euler'], [1, 1, 1])
        e = float(np.abs(M - want).max()); worst = max(worst, e)
        if e > X.COMP_TOL:
            bad.append((f, round(e, 6)))
    return not bad, dict(frames=frames, worst=worst, bad=bad[:4], oracle='spec camera channels')


def chk_pencil(S, pref=None):
    """pencil reference (declared in the spec's anim rigs) vs the reference dump at proof frames
    inside the pencil assert range and outside the drawing span; without a per-frame reference,
    vs the spec composition the rig reproduces."""
    pr = pref or S['pencil_ref']
    lo, hi = pr['asserts']['frames']; span = X.rig_drawing_span(pr)
    fr_ = [f for f in S['proof_frames'] if lo <= f <= hi and not (span[0] <= f <= span[1])]
    if not fr_:
        return False, 'no proof frame to compare the pencil reference with'
    worst = 0.0
    for f in fr_:
        r = pr['frames'][str(f)] if str(f) in pr['frames'] else pr['frames'][f]
        if S['ref'] is not None:
            o = S['ref']['per_frame'][str(f)]['objects']
            tip = np.array(o[pr['pencil']]['mw'])[:3, 3]
            er = (np.array(o[pr['tilt_child']]['mw']) @ np.array([0, 0, pr['eraser_local_z'], 1.0]))[:3]
        else:
            W = X.composition_targets(S['layout'], S['anim'], f, [pr['pencil'], pr['tilt_child']])
            tip, er = X.pencil_points(W[pr['pencil']], W[pr['tilt_child']], pr['eraser_local_z'])
        worst = max(worst, float(np.abs(tip - np.array(r['tip'])).max()),
                    float(np.abs(er - np.array(r['eraser'])).max()))
    return worst <= PEN_TOL, dict(frames=fr_, worst=worst, tol=PEN_TOL)


def chk_dash(S, expectations=X.dash_expectations):
    if S['dash_proof'] is None:
        return False, 'spec declares ink-dash strokes but no dash proof (declare procedural proof)'
    try:
        tab = expectations(S['dash'], S['dash_proof'])
    except AssertionError as e:
        return False, dict(expectation_raised=str(e)[:200])
    bad, n = [], 0
    for i, st in enumerate(S['dash']['strokes'], 1):
        pe = S['dash_proof'][str(i)]; f0, f1 = pe['drawon_frames']
        for f in ink_dash.check_frames(st):          # every frame verify_dash measures must have an expectation
            exp = tab.get(st['name'], {}).get(f)
            if f0 <= f <= f1:
                want = X.dash_reference_islands(pe, f)
            else:
                want = int(pe['dashes_drawn_fix1'][0] if f < f0 else pe['dashes_drawn_fix1'][-1])
            n += 1
            if exp != want:
                bad.append((st['name'][-30:], f, exp, want))
    return not bad, dict(compared=n, bad=bad[:8])


def _hide_plan(S):
    dm = S['sets'].get('groups', {}).get('rigged_assets', {}).get('dictionary', {}).get('members', [])
    return E.hide_plan(S['hide'], S['assets'], S['sets'],
                       S['dash'] or dict(replaces=[], strokes=[]), dm,
                       frame_end=S['render']['frame_end'])


def _rig_helpers(S):
    return X.rig_helpers(S['camera']) if S['camera'].get('rig') else set()


def _built_hidden_model(S, plan, f):
    """What the built scene's render-hidden listing is made of, from the build's own declarations: every keyed
    carrier inside its runs + every object a kit rig declares with base hide_render True (never keyed)."""
    decl = X.camera_rig_objects(S['camera']['rig']) if S['camera'].get('rig') else {}
    return {n for n, r in list(plan['keyed'].items()) + list(plan['driven'].items()) if E.in_runs(r, f)} | \
           {n for n, o in decl.items() if o['hide_render']}


def _complement(visible, start, end):
    """Independent visible->hidden complement (the oracle hide_plan is checked against)."""
    out, nxt = [], start
    for a, b in visible:
        if a > nxt:
            out.append([nxt, a - 1])
        nxt = max(nxt, b + 1)
    if nxt <= end:
        out.append([nxt, end])
    return out


def chk_hide(S, listing=None):
    listing = listing or (lambda plan, f: X.hide_listing(plan, _rig_helpers(S), f))
    plan = _hide_plan(S)
    start, end = S['render']['frame_start'], S['render']['frame_end']
    bad = [('arrow layer', p) for p in S.get('arrow_problems') or []]
    # (a) the expected listing accounts for every object the build makes render-hidden
    for f in S['hide_frames']:
        want, model = listing(plan, f), _built_hidden_model(S, plan, f)
        if want != model:
            bad.append(('listing', f, sorted(model - want)[:4], sorted(want - model)[:4]))
    # (b) helpers are static: no hide keys planned on them
    for n in _rig_helpers(S):
        if n in plan['keyed'] or n in plan['driven']:
            bad.append(('rig helper keyed', n))
    objs = S['hide']['objects']
    if objs and all('runs' in v for v in objs.values()):
        # visible-runs schema: partition of the layout, complement oracle per object, always_* honoured
        av, ah = S['hide'].get('always_visible', []), S['hide'].get('always_hidden', [])
        part = set(objs) | set(av) | set(ah)
        # partition = layout objects + arrow-layer-built objects (hide rows on arrow
        # rigs/leaders name objects the layer creates, never layout entries)
        built = S.get('arrow_built') or set()
        if set(S['layout']['objects']) - part or part - set(S['layout']['objects']) - built:
            bad.append(('hide partition != layout + arrow-built',
                        len(set(S['layout']['objects']) - part),
                        len(part - set(S['layout']['objects']) - built)))
        inst = {v['members'][0]: 'Instance | ' + v['members'][0]
                for v in S['sets'].get('groups', {}).get('rigid_movers', {}).values()}
        for n, v in objs.items():
            want = _complement(v['runs'], start, end)
            if plan['keyed'].get(inst.get(n, n)) != want:
                bad.append(('keyed runs != visible complement', n))
        for n in ah:
            if plan['keyed'].get(inst.get(n, n)) != [[start, end]]:
                bad.append(('always_hidden not keyed hidden', n))
        for n in av:
            if inst.get(n, n) in plan['keyed']:
                bad.append(('always_visible keyed', n))
    else:
        # hidden-runs schema: every hide object is dropped (replaced) or keyed on its carrier
        # with exactly its runs; dash strokes carry the replaced objects' runs
        replaced = set((S['dash'] or {}).get('replaces', []))
        if set(plan['dropped']) != replaced & set(objs):
            bad.append(('dropped != replaced hide objects', sorted(set(plan['dropped']) ^ (replaced & set(objs)))[:4]))
        inst = {v['root']: v['instancer']
                for v in S['assets'].get('desk_words', {}).get('words', {}).values()}
        inst.update({v['members'][0]: 'Instance | ' + v['members'][0]
                     for v in S['sets'].get('groups', {}).get('rigid_movers', {}).values()})
        dm = set(S['sets'].get('groups', {}).get('rigged_assets', {}).get('dictionary', {}).get('members', []))
        for n, v in objs.items():
            if n in replaced:
                continue
            carrier = n if n in dm else inst.get(v.get('root'), n)
            if plan['keyed'].get(carrier) != [list(x) for x in v['hidden_runs']]:
                bad.append(('hide object carrier runs differ', n, carrier))
        # (c) the runs agree with the reference where one is declared: it rendered nothing for
        # objects inside their runs (hide_render or ~0 world scale), and showed the ones outside
        if S['ref'] is not None:
            rb = []
            for nm, v in objs.items():
                for f in S['proof_frames']:
                    fr = S['ref']['per_frame'].get(str(f), {}).get('objects', {})
                    if nm not in fr or X.composition_intended(S['layout'], nm, f):
                        continue
                    m = np.array(fr[nm]['mw'])[:3, :3]
                    gone = bool(fr[nm].get('hide')) or float(np.linalg.norm(m, axis=0).min()) < 1e-3
                    if gone != E.in_runs(v['hidden_runs'], f):
                        rb.append((nm, f, 'reference gone' if gone else 'reference shown'))
            bad += [('runs vs reference',) + r for r in rb]
    return not bad, dict(keyed=len(plan['keyed']), helpers=sorted(_rig_helpers(S)),
                         arrow_built=len(S.get('arrow_built') or ()),
                         layer=S['hide_name'], bad=bad[:8], n_bad=len(bad))


def chk_relist(S):
    rd = P('unit1-inventory', 'recheck_gen')
    if not os.path.exists(os.path.join(rd, 'recheck.py')):
        return True, 'no re-list for this unit'
    sys.path.insert(0, rd)
    import recheck as RC
    Sp = RC.spec_all(); Ex = RC.expected(Sp)
    INV = RC.J('unit1-inventory/INV-METHOD-U1.json'); REV = RC.J('unit1-inventory/REV-INV-U1.json')
    st = RC.selftest(Sp, Ex, INV, REV)
    bad = [d for d, ok, ev in st if not ok]
    return not bad, dict(selftest='%d/%d' % (len(st) - len(bad), len(st)), failed=bad)


# ------------------------------------------------------------------ known-bad expectations (negative controls)
def _hybrid_targets(lay, anim, f, names):
    """Dec 25 00:58 wrong expectation: rig subtree composed from layout+anim (re-parented root + replaced channels)."""
    return E.world_matrices(lay, anim, f, names)


def _perturbed_targets(S):
    """Wrong expectation for a spec with no rig subtree: the first composition object's matrix
    shifted 0.02 u (derived from the spec's own first name, never a Unit 1 name)."""
    first = X.composition_names(S['layout'])[0]
    def targets(lay, anim, f, names):
        W = X.composition_targets(lay, anim, f, names)
        if first in W:
            W[first] = np.array(W[first], float); W[first][0, 3] += 0.02
        return W
    return targets


def _shared_count_dash(S):
    """Dec 25 01:01 wrong expectation, generalised: one shared island count (the strokes' final
    reference count) at every stroke's own end frame, instead of each stroke's own count there."""
    ends = {S['dash_proof'][str(i)]['drawon_frames'][1] for i in range(1, len(S['dash']['strokes']) + 1)}
    shared = max(S['dash_proof'][str(i)]['dashes_drawn_fix1'][-1]
                 for i in range(1, len(S['dash']['strokes']) + 1))
    def expectations(ds, proof):
        return {st['name']: {f: (shared if f in ends else ink_dash.expected_islands(st, proof[str(i)]['L'], f))
                             for f in ink_dash.check_frames(st)} for i, st in enumerate(ds['strokes'], 1)}
    return expectations


def _omitted_listing(S):
    """Dec 25 01:05 wrong expectation, generalised: the render-hidden listing omits what the build
    hides statically (camera rails) -- or, with no rig, the first keyed carrier hidden at a hide
    frame, derived from this spec's own plan."""
    plan = _hide_plan(S)
    omit = _rig_helpers(S)
    if not omit:
        omit = {next(n for n, r in sorted(plan['keyed'].items())
                     if any(E.in_runs(r, f) for f in S['hide_frames']))}
    return (lambda plan_, f: X.hide_listing(plan_, _rig_helpers(S), f) - omit), sorted(omit)


def _no_eps_dash(ds, proof):
    """Mirror without the node group's 1e-6 zero-length cutoff (U1-GEN-DASH second bug)."""
    old = ink_dash.EPS; ink_dash.EPS = 0.0
    try:
        return X.dash_expectations(ds, proof)
    finally:
        ink_dash.EPS = old


def _hybrid_pencil_ref(S):
    pr = copy.deepcopy(S['pencil_ref'])
    for f in list(pr['frames']):
        W = E.world_matrices(S['layout'], S['anim'], int(f), [pr['pencil'], pr['tilt_child']])
        pr['frames'][f]['tip'] = [float(x) for x in W[pr['pencil']][:3, 3]]
    return pr


def _shifted_camera(S):
    """Wrong camera expectation derived from the spec: rig end moved 0.02 u, or keyed camera
    matrix shifted 0.02 u."""
    if S['camera'].get('rig'):
        c = copy.deepcopy(S['camera'])
        c['rig']['end'] = [c['rig']['end'][0] + 0.02, c['rig']['end'][1], c['rig']['end'][2]]
        return lambda S_, f: E.camera_rig_matrix(c, f)
    cn = _camera_name(S)
    def provider(S_, f):
        M = np.array(E.world_matrices(S['layout'], S['anim'], f, [cn])[cn], float)
        M[0, 3] += 0.02
        return M
    return provider


def _spec_dir(files):
    """Synthetic spec dir under work/ (never /tmp) for the spec-layer tests; caller cleans up."""
    import shutil, tempfile
    os.makedirs(P('work'), exist_ok=True)
    d = tempfile.mkdtemp(prefix='spec-layer-', dir=P('work'))
    for n, v in files.items():
        json.dump(v, open(os.path.join(d, n + '.json'), 'w'))
    return d, shutil.rmtree


def _actual_spec_copy(S, mutate):
    """Copy of the actual spec's layer files refuse_placeholder/hide_layer_name read, mutated.
    Returns (accepted, evidence): accepted True means the builder would NOT refuse (known-bad)."""
    files = {}
    for n in ('INDEX', 'fades', 'intended-differences', S['hide_name']):
        if n and os.path.exists(os.path.join(S['dir'], n + '.json')):
            files[n] = json.load(open(os.path.join(S['dir'], n + '.json')))
    mutate(files)
    d, rm = _spec_dir(files)
    try:
        try:
            E.refuse_placeholder(d); E.hide_layer_name(d)
            return True, 'accepted'
        except AssertionError as e:
            return False, str(e)[:160]
    finally:
        rm(d, ignore_errors=True)


def placeholder_todo_problems(d):
    """Unfilled TODO values in the spec copy's OWN builder-read files plus the adjacent
    spec-*-fill.json files (KIT-SELFTEST-PLACEHOLDER-KNOWNBADS). A chunk-scoped copy judges
    like the full spec: chunk_scope refuses any TODO left in range, so the selftest probe
    walks the same file set with the same semantics (every *.json except chunk_scope.NOT_SPEC
    and the SCOPE.json record; '_' note keys skipped; POST_BUILD rows are proof outputs,
    listed by chunk_scope, not refused). Adjacent fills are evidence documents whose prose
    notes may mention TODO (live: spec-hub-fill.json consumers note 'TODO_DUMP refused'), so
    there only an unfilled VALUE counts: a string starting with TODO. Malformed JSON and a
    missing dir are problems by name, never a silent pass. Information only: the caller
    records the result beside the build; nothing here refuses Blender or delivery."""
    import glob
    d = os.path.abspath(d)
    if not os.path.isdir(d):
        return ['spec dir missing: %s' % d]
    p = []
    for f in sorted(os.listdir(d)):
        if not f.endswith('.json') or f in CS.NOT_SPEC or f == 'SCOPE.json':
            continue
        try:
            data = json.load(open(os.path.join(d, f)))
        except Exception as e:
            p.append('%s unreadable/invalid JSON: %s' % (f, str(e)[:120]))
            continue
        for path, v in CS._todos(data):
            if (f[:-5], path) in CS.POST_BUILD:
                continue
            p.append('%s.%s = %s' % (f, path, v[:70]))
    for q in sorted(glob.glob(os.path.join(os.path.dirname(d), 'spec-*-fill.json'))):
        try:
            data = json.load(open(q))
        except Exception as e:
            p.append('%s unreadable/invalid JSON: %s' % (os.path.basename(q), str(e)[:120]))
            continue
        for path, v in CS._todos(data):
            if v.lstrip().startswith('TODO'):
                p.append('%s.%s = %s' % (os.path.basename(q), path, v[:70]))
    return p


def _todo_planted(where):
    """Known-bad: a TODO planted in a builder-read chunk file (where='spec') or in an
    adjacent spec-*-fill.json (where='fill') must be named by placeholder_todo_problems.
    Returns (accepted, evidence) like _actual_spec_copy: accepted True is a miss."""
    import shutil, tempfile
    os.makedirs(P('work'), exist_ok=True)
    root = tempfile.mkdtemp(prefix='todo-plant-', dir=P('work'))
    try:
        d = os.path.join(root, 'spec')
        os.makedirs(d)
        json.dump(dict(order=['sets']), open(os.path.join(d, 'INDEX.json'), 'w'))
        if where == 'spec':
            json.dump(dict(planted='TODO_DUMP:unfilled'), open(os.path.join(d, 'sets.json'), 'w'))
        else:
            json.dump(dict(groups=[]), open(os.path.join(d, 'sets.json'), 'w'))
            json.dump(dict(hub=dict(point='TODO_DUMP:unfilled')),
                      open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
        probs = placeholder_todo_problems(d)
        return not probs, probs
    finally:
        shutil.rmtree(root, ignore_errors=True)


def chk_spec_layers_authored(S):
    """REV-U2-SPEC item 2 positive, on the actual spec: its own hide layer is discovered (never
    hardcoded), no placeholder layer is present, an authored fades layer carries groups; plus the
    visible-runs schema planned on a synthetic layer (complement hidden runs, always_hidden keyed,
    always_visible unkeyed), whichever schema this unit uses."""
    assert E.hide_layer_name(S['dir']) == S['hide_name']
    assert E.refuse_placeholder(S['dir'])
    todo = placeholder_todo_problems(S['dir'])
    assert not todo, ('unfilled TODO in spec copy or adjacent fill', todo)
    if S['fades'] is not None:
        assert S['fades'].get('groups'), 'fades layer with no groups'
    d, rm = _spec_dir({'INDEX': dict(order=['render', 'u2-hide-render', 'fades']),
                       'fades': dict(status='authored', groups=[dict(id='F-1')]),
                       'u2-hide-render': dict(objects={'A': dict(runs=[[10, 20]], group='g')},
                                              always_visible=['B'], always_hidden=['C'])})
    try:
        assert E.hide_layer_name(d) == 'u2-hide-render' and E.refuse_placeholder(d)
        plan = E.hide_plan(json.load(open(os.path.join(d, 'u2-hide-render.json'))),
                           dict(procedural=[]), dict(groups={}), dict(replaces=[], strokes=[]),
                           frame_end=30)
        assert plan['keyed'] == {'A': [[1, 9], [21, 30]], 'C': [[1, 30]]}, plan['keyed']
        return True, dict(layer=S['hide_name'], fades_groups=len((S['fades'] or {}).get('groups', [])))
    finally:
        rm(d, ignore_errors=True)


def _fade_fixture(S):
    """The spec's own fades layer when present, else a one-group fixture; report/materials that
    correctly apply it, with the material name derived from a member when the spec has one."""
    fs = S['fades'] or dict(groups=[dict(id='F-1', kind='enter', first=100, last=201)])
    mat = 'Inlay'
    for g in fs.get('groups', []):
        for m in g.get('members') or []:
            mats = S['layout']['objects'].get(m, {}).get('materials') or []
            if mats:
                mat = mats[0]; break
    report = [dict(id=g['id']) for g in fs.get('groups', [])]
    return fs, report, mat


def chk_fades_applied(S):
    """U2-DISSOLVE flag positive: the spec's fades layer (or fixture) + matching apply report +
    ensured materials pass; no fades layer passes with no report; fade presence merge mirrors
    add_presence at the group's own first frame (enter: shown from first; exit: hidden after last)."""
    fs, report, mat = _fade_fixture(S)
    assert not E.fades_applied_problems(fs, report, {mat: 'added'})
    assert not E.fades_applied_problems(None, None)
    start, end = S['render']['frame_start'], S['render']['frame_end']
    g = fs['groups'][0]; first, last = g.get('first', 100), g.get('last', 201)
    if g.get('kind') == 'exit':
        assert E.merge_hidden_runs([], [(first, 0), (last + 1, 1)], end) == [[last + 1, end]]
    else:
        assert E.merge_hidden_runs([[start, first]], [(first - 1, 1), (first, 0)], end) == \
            ([[start, first - 1]] if first > start else [])
    return True, dict(groups=len(fs['groups']), material=mat)


def _all_channels(S):
    return S['anim']['channels'] + S['anim']['static'] + S['look']['params']


def _resolution_layers_censuses(S, assets=None, census=None,
                                censuses_override=None, compute_census=True):
    """(layers, censuses, census_problems) for builder_resolution: the
    spec layers build_unit consumes + the real census of every library
    it links. One construction, shared by the positive check and the
    declared-but-missing guard enumeration below, so they cannot drift."""
    import blend_census
    assets = assets or S['assets']
    if census is None and compute_census:
        try:
            census = blend_census.census(P(assets.get('library') or ''))
        except Exception as e:
            census = None
            probs = ['assets.library census unreadable: %s' % (e,)]
        else:
            probs = []
    else:
        probs = []
    censuses = dict(assets=census)
    lib_paths = dict(
        sets=(S['sets'].get('library') or {}).get('path'),
        dictionary=(S.get('dictionary_rig') or {}).get('asset'),
        desk_words=(S['assets'].get('desk_words') or {}).get('library'))
    for role, path in lib_paths.items():
        if path:
            try:
                censuses[role] = blend_census.census(P(path))
            except Exception as e:
                probs.append('%s library census unreadable: %s' % (role, e))
                censuses[role] = None
    if censuses_override is not None:
        censuses.update(censuses_override)
    layers = dict(assets=assets, sets=S['sets'], layout=S['layout'],
                  library_paths=dict(
                      assets=P(assets.get('library') or ''),
                      **{role: P(path) for role, path in lib_paths.items()
                         if path}),
                  anim=S['anim'], look=S['look'], camera=S['camera'],
                  arrow_built=sorted(S.get('arrow_built') or ()),
                  hide_plan=_hide_plan(S) if S['hide'] else None,
                  fades=S['fades'], dictionary_rig=S.get('dictionary_rig'),
                  dash=S['dash'], pencil_ref=S['pencil_ref'],
                  sound=S.get('sound'),
                  sound_files={st['src'] for st in
                               (S.get('sound') or {}).get('strips') or []
                               if os.path.exists(st.get('src') or '')})
    return layers, censuses, probs


def _builder_resolution_guard_mutations(S):
    """Known-bad enumeration (U2-BUILDER-HIDE-CARRIER-2, REV-...-HIDE-
    CARRIER): one mutation per optional guard in builder_resolution --
    a declared feature losing a name build_unit dereferences must fail
    BY NAME, never silently drop the class, and malformed look params
    must be named problems, never dropped or a crash. Mutations apply
    only where this unit declares the feature (dash/rigid movers are
    Unit 1; the core guards run on every unit). Returns (ok, evidence)
    in neg() convention: ok=False means every mutation was caught."""
    layers, censuses, _probs = _resolution_layers_censuses(S)
    base, _counts = X.builder_resolution(copy.deepcopy(layers), censuses)
    muts = []

    def mut(name, token, fn):
        muts.append((name, token, fn))

    mut('sets.library.collection removed', 'sets.library.collection',
        lambda L: L['sets']['library'].pop('collection'))
    # KIT-SETS-OPTIONAL-2: declared-absent set refusals, by name.
    mut('sets.library null no reason', 'library_reason is missing',
        lambda L: L['sets'].__setitem__('library', None))
    mut('sets.library true', 'must be an object {path, collection} or null',
        lambda L: L['sets'].__setitem__('library', True))
    if (S['sets'].get('groups') or {}).get('rigid_movers'):
        mut('sets.library null with rigid movers',
            'rigid_movers declares movers',
            lambda L: L['sets'].update(library=None,
                                       library_reason='no set'))
    if S.get('dictionary_rig'):
        mut('dictionary_rig.control_object removed',
            'dictionary_rig.control_object',
            lambda L: L['dictionary_rig'].pop('control_object'))
    mut('camera.object removed', 'camera.object',
        lambda L: L['camera'].pop('object'))
    if S['dash']:
        mut('dash.parent removed', 'dash.parent',
            lambda L: L['dash'].pop('parent'))
        mut('dash.material removed', 'dash.material',
            lambda L: L['dash'].pop('material'))
    if (S['sets'].get('groups') or {}).get('rigid_movers'):
        def rigid_unparseable(L):
            v = next(iter(L['sets']['groups']['rigid_movers'].values()))
            v.pop('collection', None)
            v['how'] = 'no quoted collection here'
        mut('rigid mover collection unparseable in how', 'rigid_movers',
            rigid_unparseable)
    mut('look param non-dict', 'look_owners',
        lambda L: L['look']['params'].append('garbage'))
    mut('look owner None', 'look param 0 owner',
        lambda L: L['look']['params'][0].__setitem__('owner', None))
    mut('look owner empty string', 'look param 0 owner',
        lambda L: L['look']['params'][0].__setitem__('owner', ''))
    caught, misses = {}, {}
    for name, token, fn in muts:
        L = copy.deepcopy(layers)
        fn(L)
        try:
            probs, _c = X.builder_resolution(L, censuses)
        except Exception as e:      # a crash is not a named problem
            misses[name] = 'raised %r' % (e,)
            continue
        new = [p for p in probs if p not in base and token in p]
        if new:
            caught[name] = new[0]
        else:
            misses[name] = 'no new problem naming %r' % token
    # KIT-SETS-OPTIONAL-2 positive: declared-absent set (Unit 5 shape)
    # owes no sets_collection problem and no sets census.
    L = copy.deepcopy(layers)
    L['sets'].update(library=None, library_reason='inside the computer')
    L['sets']['groups']['rigid_movers'] = {}
    probs, _c = X.builder_resolution(
        L, {k: v for k, v in censuses.items() if k != 'sets'})
    bad = [p for p in probs if 'sets_collection' in p
           or 'no sets census' in p]
    if bad:
        misses['sets.library null + reason accepted'] = bad[0]
    else:
        caught['sets.library null + reason accepted'] = 'no sets problem'
    return bool(misses), dict(mutations=[n for n, _t, _f in muts],
                              caught=caught, misses=misses)


def chk_owner_resolution(S, assets=None, census=None, censuses_override=None):
    """U2-BUILDER-DUP-OWNER positive: every anim owner in an animated group
    resolves to exactly one editable object under the override model
    (check_expect.owner_resolution_problems: members + layout ancestors per
    hierarchy; one hierarchy for a declared animated_root, else per group).
    GEN 08:02 Dec 25 2026 died in L4_anim on 2 editable 'Assignment | canoe'
    because Printed surfaces overrides pulled their 02.xx parent chain.
    U2-BUILDER-STATIC-OWNER: every anim/static/look owner that must come
    from assets.library also resolves to exactly one ID in that file's
    real census (kit/blend_census, plain Python, before admission) --
    GEN 08:33 died on static material owner 'Size | smaller' x0 because
    extraction orphaned it; a spec-seeded fake cannot see a missing
    library ID, the census can. An unreadable library fails by name."""
    assets = assets or S['assets']
    owners = [c['owner'] for c in S['anim']['channels'] + S['anim']['static']
              if c.get('owner_kind') != 'MATERIAL']
    probs = list(S.get('arrow_problems') or [])
    probs += X.owner_resolution_problems(assets, S['layout'], owners)
    if census is None:
        import blend_census
        try:
            census = blend_census.census(P(assets.get('library') or ''))
        except Exception as e:
            probs.append('assets.library census unreadable: %s' % (e,))
            census = None
    if census is not None:
        probs += X.channel_owner_census_problems(
            _all_channels(S), assets, S['layout'], census)
    # U2-BUILDER-HIDE-CARRIER: EVERY name build_unit resolves (hide carriers,
    # fade control/members, desk words, rig controls, composition names,
    # collections, sound srcs -- check_expect.builder_resolution finite
    # class list) gated against the real censuses of every library the
    # builder links. GEN 08:48 died in L4b_hide on hide carrier
    # 'B006 | next step' x0 (Unit 1 leftover classified static_set, in no
    # linked library); each earlier gate covered only the class that had
    # just died. A library that cannot be censused fails by name.
    layers, censuses, census_probs = _resolution_layers_censuses(
        S, assets, census, censuses_override, compute_census=False)
    probs += census_probs
    res_probs, res_counts = X.builder_resolution(layers, censuses)
    probs += res_probs
    # U2-BUILDER-STATIC-PLACE: composition placement derivable from the
    # library census (parent + unkeyed basis; GEN 09:45 B001/B007 err
    # ~3.5 parentless in u2_props) and every font in every linked
    # library resolves to an existing file (Oswald path remapped to a
    # missing unit2-ravi-v1 path). Live censuses only; the contract
    # census in roundtrip cannot know file placement/fonts.
    place_probs, place_counts = X.placement_problems(
        assets, S['layout'], S['anim'], censuses, layers['library_paths'],
        camera_object=(S.get('camera') or {}).get('object'))
    probs += place_probs
    font_probs, font_counts = X.font_problems(censuses,
                                              layers['library_paths'])
    probs += font_probs
    return not probs, dict(owners=len(set(owners)),
                           resolution=res_counts,
                           placement=place_counts, fonts=font_counts,
                           channels=len(_all_channels(S)),
                           census_objects=len((census or {}).get('objects') or []),
                           census_materials=len((census or {}).get('materials') or []),
                           problems=probs[:8],
                           animated_root=assets.get(
                               'animated_root', {}).get('collection')
                           if isinstance(assets.get('animated_root'), dict)
                           else None)


def _census_missing_material(S):
    """Known-bad census: the real assets.library census with one scoped
    static/look material owner removed (the 08:33 'Size | smaller' shape:
    owner in spec, absent from the library file)."""
    import blend_census
    census = blend_census.census(P(S['assets'].get('library') or ''))
    members = {n for v in S['assets']['groups'].values() for n in v['members']}
    users = {}
    for n, o in S['layout']['objects'].items():
        for m in o.get('materials') or []:
            users.setdefault(m, []).append(n)
    scoped = sorted({c['owner'] for c in _all_channels(S)
                     if c.get('owner_kind') == 'MATERIAL'
                     and users.get(c['owner'])
                     and all(u in members for u in users[c['owner']])})
    assert scoped, 'no scoped material owner to remove'
    census = dict(census, materials=[m for m in census['materials']
                                     if m != scoped[0]])
    return census


def _censuses_missing_carrier(S):
    """Known-bad censuses (U2-BUILDER-HIDE-CARRIER, GEN 08:48 shape): the
    real censuses with one hide carrier removed from the assets census and
    one static_set layout object removed from the sets census -- names in
    the spec that no linked library holds ('B006 | next step' x0)."""
    import blend_census
    plan = _hide_plan(S)
    members = {n for v in S['assets']['groups'].values() for n in v['members']}
    carriers = sorted(n for n in plan['keyed'] if n in members)
    assert carriers, 'no hide carrier in assets groups to remove'
    ca = blend_census.census(P(S['assets'].get('library') or ''))
    ca = dict(ca, objects=[o for o in ca['objects'] if o != carriers[0]])
    static = sorted(n for n, o in S['layout']['objects'].items()
                    if o.get('group') == 'static_set')
    assert static, 'no static_set object to remove'
    cs = blend_census.census(P((S['sets'].get('library') or {}).get('path') or ''))
    cs = dict(cs, objects=[o for o in cs['objects'] if o != static[0]])
    return dict(assets=ca, sets=cs)


def _censuses_parentless_and_bad_font(S):
    """Known-bad censuses (U2-BUILDER-STATIC-PLACE, GEN 09:45 shape):
    one assets member whose layout parent is in another library reads
    parentless in the assets census (extraction deleted the set copy
    without re-parenting), and one assets font filepath points at a
    missing file (relative-to-open-file remap)."""
    import blend_census
    objs = S['layout']['objects']
    members = {n for v in S['assets']['groups'].values() for n in v['members']}
    cross = sorted(n for n in members if objs[n].get('parent')
                   and objs[n]['parent'] not in members)
    assert cross, 'no cross-library parented assets member to orphan'
    ca = blend_census.census(P(S['assets'].get('library') or ''))
    ca = copy.deepcopy(ca)
    for e in ca['object_parents']:
        if e['name'] == cross[0]:
            e['parent'] = None
            e['parent_library'] = None
    fonts = [f for f in ca['fonts'] if f['filepath'] != '<builtin>']
    assert fonts, 'no non-builtin assets font to break'
    fonts[0]['filepath'] = '//no-such-dir/NoSuchFont.ttf'
    return dict(assets=ca)


def _placement_font_guard_mutations(S):
    """Known-bad enumeration (U2-BUILDER-STATIC-PLACE-2,
    REV-U2-BUILDER-STATIC-PLACE; U2-BUILDER-LABEL-PLACE(-2)): the
    placement FONT uniform-ratio exception is bounded
    (zero/negative/huge census size passed), a census label rescale
    must be DECLARED in layout (label_rescale) with the exact factor
    or composition expects the pre-rescale scale (GEN 10:12, 6 Ink
    labels err 0.045-0.082), scale agreement is within COMP_TOL not
    the 1e-3 loc/rot tol (census 0.8009 vs declared 0.8 passed;
    near-boundary 5e-4 size/factor perturbations per declared label
    must fail by name, 1e-5 is the within-tol control), extract_spec
    declares label_rescale only where the gate accepts it (assets
    group, scale unkeyed; every other FONT shape enumerated, stale
    declarations pruned), and font evidence is per library (a None
    census / empty fonts list for one library passed while others
    supplied fonts). One mutation per guard, each must fail BY NAME
    against the live base problems; boundary ratios at the declared
    bounds WITH matching declaration and a declared-fontless empty
    list are positive controls (no new problem). Returns
    (ok, evidence) in neg() convention: ok=False = all caught."""
    layers, censuses, _probs = _resolution_layers_censuses(S)
    paths = layers['library_paths']
    cam_obj = (S.get('camera') or {}).get('object')
    base_p, _c = X.placement_problems(S['assets'], S['layout'],
                                      S['anim'], censuses, paths,
                                      camera_object=cam_obj)
    base_f, _c = X.font_problems(censuses, paths)
    keyed = {}
    for c in S['anim']['channels'] + S['anim']['static']:
        if c.get('owner_kind') == 'OBJECT':
            keyed.setdefault(c['owner'], set()).add(c.get('path'))
    cand = None
    for n, o in S['layout']['objects'].items():
        if o.get('type') != 'FONT' or 'scale' in keyed.get(n, ()) \
                or 'label_rescale' in o:
            continue
        role = X._source_role(o.get('group'), S['assets'])
        if role not in ('assets', 'sets'):
            continue
        hits = [e for e in (censuses.get(role) or {}).get(
            'object_parents') or [] if e['name'] == n]
        if len(hits) == 1 and hits[0].get('parent') == o.get('parent') \
                and not any(n in p for p in base_p):
            cand = (n, role)
            break
    assert cand, 'no clean unkeyed FONT assets/sets object to mutate'
    name, role = cand
    want = S['layout']['objects'][name]['scale']
    caught, misses = {}, {}

    def check(label, probs, base, token, expect_new=True):
        new = [p for p in probs if p not in base and token in p]
        if bool(new) == expect_new:
            caught[label] = new[0] if new else 'no new problem (control)'
        else:
            misses[label] = 'new problems naming %r: %r' % (token, new)

    def place_with(size, layout=None):
        cs = copy.deepcopy(censuses)
        for e in cs[role]['object_parents']:
            if e['name'] == name:
                e['size'] = size
        probs, _c = X.placement_problems(
            S['assets'], layout or S['layout'], S['anim'], cs, paths,
            camera_object=cam_obj)
        return probs

    def layout_with(obj, factor):
        lay = copy.deepcopy(S['layout'])
        if factor is None:
            lay['objects'][obj].pop('label_rescale', None)
        else:
            lay['objects'][obj]['label_rescale'] = factor
        return lay

    def place_layout(lay):
        probs, _c = X.placement_problems(
            S['assets'], lay, S['anim'], censuses, paths,
            camera_object=cam_obj)
        return probs

    def place_obj_size(obj, obj_role, size):
        cs = copy.deepcopy(censuses)
        for e in cs[obj_role]['object_parents']:
            if e['name'] == obj:
                e['size'] = size
        probs, _c = X.placement_problems(
            S['assets'], S['layout'], S['anim'], cs, paths,
            camera_object=cam_obj)
        return probs

    for factor in (0, -1, 100, 0.49, 2.01):
        check('FONT ratio %s undeclared' % factor,
              place_with([w * factor for w in want]), base_p, name)
        check('FONT ratio %s declared' % factor,
              place_with([w * factor for w in want],
                         layout_with(name, factor)), base_p, name)
    for factor in X.FONT_LABEL_RESCALE_BOUNDS + (0.8,):
        check('FONT ratio %s within bounds declared (control)' % factor,
              place_with([w * factor for w in want],
                         layout_with(name, factor)), base_p, name,
              expect_new=False)
    check('FONT ratio 0.8 undeclared (GEN 10:12 shape)',
          place_with([w * 0.8 for w in want]), base_p, name)
    check('label_rescale 0.8 declared, census ratio 1',
          place_layout(layout_with(name, 0.8)), base_p, name)
    for bad in ('0.8', True, None, float('nan'), float('inf')):
        lay = copy.deepcopy(S['layout'])
        lay['objects'][name]['label_rescale'] = bad
        check('label_rescale malformed %r' % (bad,),
              place_layout(lay), base_p, name)
    # every declared label: removing or perturbing its declaration
    # must fail by name (enumeration over the live declared set)
    for n, o in sorted(S['layout']['objects'].items()):
        if 'label_rescale' not in o:
            continue
        check('declared label %s declaration removed' % n,
              place_layout(layout_with(n, None)), base_p, n)
        check('declared label %s factor perturbed' % n,
              place_layout(layout_with(n, o['label_rescale'] * 1.1)),
              base_p, n)
        # near-boundary (REV-U2-BUILDER-LABEL-PLACE): a factor wrong
        # by 5e-4 relative, or a census size off by 5e-4, passed at
        # the old 1e-3 scale tol and GEN verify (COMP_TOL 2e-5)
        # would discover it -- each must fail by name now
        for sign in (1, -1):
            check('declared label %s factor perturbed %+g relative'
                  % (n, sign * 5e-4),
                  place_layout(layout_with(
                      n, o['label_rescale'] * (1 + sign * 5e-4))),
                  base_p, n)
        n_role = X._source_role(o.get('group'), S['assets'])
        n_size = next(e['size'] for e in censuses[n_role]['object_parents']
                      if e['name'] == n)
        check('declared label %s census size +5e-4' % n,
              place_obj_size(n, n_role, [v + 5e-4 for v in n_size]),
              base_p, n)
    # near-boundary on the undeclared candidate too: census 0.8009
    # vs declared 0.8 is the reviewer's exact shape (want scale ~0.75
    # here, so +5e-4/+3e-5 absolute on size); +1e-5 is within
    # COMP_TOL and must stay clean (control, tolerance is not zero)
    check('FONT census size declared x layout +5e-4',
          place_with([w * 0.8 + 5e-4 for w in want],
                     layout_with(name, 0.8)), base_p, name)
    check('FONT census size declared x layout +3e-5 (just over COMP_TOL)',
          place_with([w * 0.8 + 3e-5 for w in want],
                     layout_with(name, 0.8)), base_p, name)
    check('FONT census size declared x layout +1e-5 (within COMP_TOL, '
          'control)',
          place_with([w * 0.8 + 1e-5 for w in want],
                     layout_with(name, 0.8)), base_p, name,
          expect_new=False)
    check('FONT factor perturbed +5e-4 relative, census exact 0.8',
          place_with([w * 0.8 for w in want],
                     layout_with(name, 0.8 * (1 + 5e-4))), base_p, name)
    check('FONT census size layout +5e-4 undeclared',
          place_with([w + 5e-4 for w in want]), base_p, name)
    check('FONT census size layout +1e-5 undeclared (within COMP_TOL, '
          'control)',
          place_with([w + 1e-5 for w in want]), base_p, name,
          expect_new=False)
    non_font = next(n for n, o in S['layout']['objects'].items()
                    if o.get('type') != 'FONT'
                    and X._source_role(o.get('group'), S['assets'])
                    in ('assets', 'sets')
                    and 'scale' not in keyed.get(n, ())
                    and not any(n in p for p in base_p))
    check('label_rescale on non-FONT %s' % non_font,
          place_layout(layout_with(non_font, 0.8)), base_p, non_font)
    keyed_font = next((n for n, o in S['layout']['objects'].items()
                       if 'scale' in keyed.get(n, ())
                       and X._source_role(o.get('group'), S['assets'])
                       in ('assets', 'sets')), None)
    assert keyed_font, 'no scale-keyed assets/sets object to mutate'
    check('label_rescale on scale-keyed %s' % keyed_font,
          place_layout(layout_with(keyed_font, 0.8)), base_p, keyed_font)
    other_role = next((n for n, o in S['layout']['objects'].items()
                       if X._source_role(o.get('group'), S['assets'])
                       not in ('assets', 'sets', 'unknown')), None)
    assert other_role, 'no dictionary/desk/rigid object to mutate'
    check('label_rescale on non-assets/sets %s' % other_role,
          place_layout(layout_with(other_role, 0.8)), base_p, other_role)
    check('FONT non-uniform ratios in bounds declared 0.8',
          place_with([want[0] * 0.8, want[1] * 0.8, want[2] * 0.9],
                     layout_with(name, 0.8)),
          base_p, name)
    neg_layout = layout_with(name, 0.8)
    neg_layout['objects'][name]['scale'] = [-w for w in want]
    check('FONT census+layout both negative, ratio 0.8',
          place_with([-w * 0.8 for w in want], neg_layout), base_p, name)
    # mpi transpose (KIT-CHECK-EXPECT-MPI-TRANSPOSE): census parentinv
    # is raw DNA float[4][4] column-major, layout mpi row-major. Every
    # live assets/sets object whose mpi is asymmetric beyond the 1e-3
    # tol: storing its layout mpi transposed (column-major) must fail
    # by name, and so must a census parentinv rewritten row-major.
    # Untransposed comparison passed both wrong storages and failed
    # the 4 correct re-parented Unit 3 objects.
    mpi_asym = []
    for n, o in sorted(S['layout']['objects'].items()):
        if X._source_role(o.get('group'), S['assets']) \
                not in ('assets', 'sets'):
            continue
        m = o.get('mpi')
        if not (isinstance(m, list) and len(m) == 4
                and all(isinstance(r, list) and len(r) == 4 for r in m)
                and all(X._finite_number(x) for r in m for x in r)):
            continue
        if max(abs(m[r][c] - m[c][r])
               for r in range(4) for c in range(4)) <= 1e-3:
            continue
        role = X._source_role(o.get('group'), S['assets'])
        hits = [e for e in (censuses.get(role) or {}).get(
            'object_parents') or [] if e['name'] == n]
        if len(hits) == 1 and hits[0].get('parent') == o.get('parent'):
            mpi_asym.append((n, role))
    for n, role in mpi_asym:
        lay = copy.deepcopy(S['layout'])
        m = lay['objects'][n]['mpi']
        lay['objects'][n]['mpi'] = [[m[c][r] for c in range(4)]
                                    for r in range(4)]
        check('layout mpi stored column-major %s' % n,
              place_layout(lay), base_p, n)
        cs = copy.deepcopy(censuses)
        for e in cs[role]['object_parents']:
            if e['name'] == n:
                pi = e['parentinv']
                # row-major rewrite of the column-major DNA value:
                # rows of the true matrix flattened row by row
                e['parentinv'] = [pi[c * 4 + r]
                                  for r in range(4) for c in range(4)]
        probs, _c = X.placement_problems(
            S['assets'], S['layout'], S['anim'], cs, paths,
            camera_object=cam_obj)
        check('census parentinv rewritten row-major %s' % n,
              probs, base_p, n)
    # camera-parent exception (KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION):
    # every live object the library un-parents from the shot camera
    # (census parent None, layout parent = camera.json object, the
    # merge-declared exception) is exempt only in that exact shape.
    # Layout parent mutated to any other object, census parent set to
    # a different object, parent_library set, and camera_object
    # unnamed/wrong/malformed/naming a non-camera object must each
    # fail by name; the live shape is the positive control (in base).
    cam_exc = []
    for n, o in sorted(S['layout']['objects'].items()):
        if not cam_obj or o.get('parent') != cam_obj:
            continue
        role = X._source_role(o.get('group'), S['assets'])
        hits = [e for e in (censuses.get(role) or {}).get(
            'object_parents') or [] if e['name'] == n]
        if len(hits) == 1 and hits[0].get('parent') is None \
                and not hits[0].get('parent_library'):
            cam_exc.append((n, role))
    if cam_exc:
        other = next(n for n, o in sorted(S['layout']['objects'].items())
                     if n != cam_obj and n not in [x for x, _r in cam_exc]
                     and X._source_role(o.get('group'), S['assets'])
                     == 'assets')
        for n, role in cam_exc:
            lay = copy.deepcopy(S['layout'])
            lay['objects'][n]['parent'] = other
            check('camera exception %s layout parent %s' % (n, other),
                  place_layout(lay), base_p, n)
            for label, mutate in (
                    ('census parent %s' % other,
                     lambda e: e.__setitem__('parent', other)),
                    ('census parent_library set',
                     lambda e: e.__setitem__('parent_library',
                                             '//elsewhere.blend'))):
                cs = copy.deepcopy(censuses)
                for e in cs[role]['object_parents']:
                    if e['name'] == n:
                        mutate(e)
                probs, _c = X.placement_problems(
                    S['assets'], S['layout'], S['anim'], cs, paths,
                    camera_object=cam_obj)
                check('camera exception %s %s' % (n, label),
                      probs, base_p, n)
            for bad_cam in (None, 'No Such Camera', '', 42, other):
                probs, _c = X.placement_problems(
                    S['assets'], S['layout'], S['anim'], censuses, paths,
                    camera_object=bad_cam)
                check('camera exception %s camera_object %r'
                      % (n, bad_cam), probs, base_p, n)
        # camera layout entry not a dict (REV-KIT-PLACEMENT-CAMERA-
        # PARENT-EXCEPTION must-fix): named camera_object problem, no
        # exception, never a raise judging nothing.
        for bad_entry in (['x'], 0, 'unit_camera'):
            lay = copy.deepcopy(S['layout'])
            lay['objects'][cam_obj] = bad_entry
            probs, counts = X.placement_problems(
                S['assets'], lay, S['anim'], censuses, paths,
                camera_object=cam_obj)
            check('camera exception camera entry %r' % (bad_entry,),
                  probs, base_p, cam_obj)
            check('camera exception camera entry %r no exception'
                  % (bad_entry,),
                  [] if counts.get('camera_parent_exception') else
                  ['placement: camera_object %r refused' % (cam_obj,)],
                  [], cam_obj)
    for r in sorted(censuses):
        def fonts_with(fn, fontless=(), paths2=None):
            cs = copy.deepcopy(censuses)
            fn(cs)
            probs, _c = X.font_problems(cs, paths2 or paths,
                                        fontless=fontless)
            return probs
        check('%s census None' % r,
              fonts_with(lambda cs, r=r: cs.__setitem__(r, None)),
              base_f, r)
        check('%s census None declared fontless still fails' % r,
              fonts_with(lambda cs, r=r: cs.__setitem__(r, None),
                         fontless={r}), base_f, r)
        check('%s fonts []' % r,
              fonts_with(lambda cs, r=r: cs[r].__setitem__('fonts', [])),
              base_f, r)
        check('%s fonts [] declared fontless (control)' % r,
              fonts_with(lambda cs, r=r: cs[r].__setitem__('fonts', []),
                         fontless={r}), base_f, r, expect_new=False)
        check('%s fonts key removed' % r,
              fonts_with(lambda cs, r=r: cs[r].pop('fonts', None)),
              base_f, r)
        check('%s census removed, path declared' % r,
              fonts_with(lambda cs, r=r: cs.pop(r)), base_f, r)
        p2 = {k: v for k, v in paths.items() if k != r}
        check('%s path removed, census declared' % r,
              fonts_with(lambda cs: None, paths2=p2), base_f, r)
    probs, _c = X.font_problems(censuses, paths, fontless='assets')
    check('fontless declaration is a bare string', probs, base_f,
          'fontless')
    probs, _c = X.font_problems(censuses, paths, fontless=3)
    check('fontless declaration is not iterable', probs, base_f,
          'fontless')
    # extract declaration scope (U2-BUILDER-LABEL-PLACE-2): the
    # extractor must only write label_rescale where the gate accepts
    # it. Synthetic FONT shapes through the real
    # declare_label_rescale; expected declared set is exact, stale
    # declarations outside scope are pruned, malformed shapes raise
    # by name instead of declaring what the gate refuses.
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        'u2_extract_spec', P('unit2-build', 'extract_spec.py'))
    _es = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_es)

    def shape(n, typ='FONT', group='g', scale=(1.0, 1.0, 1.0), stale=False):
        o = dict(type=typ, group=group, scale=list(scale))
        if stale:
            o['label_rescale'] = 0.8
        return n, o

    shapes = dict([
        shape('assets unkeyed rescaled'),
        shape('assets unkeyed near-boundary'),
        shape('assets unkeyed within tol'),
        shape('assets scale-keyed channel', stale=True),
        shape('assets scale static', stale=True),
        shape('assets scale material-owned'),
        shape('static_set FONT', group='static_set', stale=True),
        shape('dictionary FONT', group='rigged_assets:dictionary',
              stale=True),
        shape('desk FONT', group='desk_words:WORDS', stale=True),
        shape('builder FONT', group='unit_camera', stale=True),
        shape('replaced FONT', group='replaced:dash', stale=True),
        shape('unknown group FONT', group='nope', stale=True),
        shape('assets non-FONT', typ='MESH', stale=True),
        shape('assets FONT not in census', stale=True),
    ])
    cen_rows = [dict(name=n, size=[0.8, 0.8, 0.8]) for n in shapes
                if n != 'assets FONT not in census']
    for r in cen_rows:
        if r['name'] == 'assets unkeyed near-boundary':
            r['size'] = [1.0005, 1.0005, 1.0005]
        if r['name'] == 'assets unkeyed within tol':
            r['size'] = [1.00001, 1.00001, 1.00001]
    ex_layout = dict(objects=copy.deepcopy(shapes))
    ex_anim = dict(
        channels=[dict(owner='assets scale-keyed channel',
                       owner_kind='OBJECT', path='scale'),
                  dict(owner='assets scale material-owned',
                       owner_kind='MATERIAL', path='scale')],
        static=[dict(owner='assets scale static',
                     owner_kind='OBJECT', path='scale')])
    declared = _es.declare_label_rescale(
        ex_layout, dict(groups={'g': {}}), ex_anim, cen_rows)
    want_declared = {'assets unkeyed rescaled': 0.8,
                     'assets unkeyed near-boundary': 1.0005,
                     'assets scale material-owned': 0.8}
    in_layout = {n: o['label_rescale'] for n, o in
                 ex_layout['objects'].items() if 'label_rescale' in o}
    if set(declared) == set(want_declared) \
            and set(in_layout) == set(want_declared) \
            and all(abs(declared[n] - f) < 1e-12
                    and abs(in_layout[n] - f) < 1e-12
                    for n, f in want_declared.items()):
        caught['extract declares only gate-accepted FONT shapes'] = \
            sorted(declared)
    else:
        misses['extract declares only gate-accepted FONT shapes'] = \
            'declared %r in layout %r, want %r' % (
                declared, in_layout, want_declared)
    ex_layout2 = dict(objects=copy.deepcopy(shapes))
    declared2 = _es.declare_label_rescale(
        ex_layout2, dict(groups={'g': {}}), ex_anim, None)
    if not declared2 and not any('label_rescale' in o for o in
                                 ex_layout2['objects'].values()):
        caught['extract census absent prunes all, declares none'] = 'ok'
    else:
        misses['extract census absent prunes all, declares none'] = \
            repr(declared2)
    for label, size, scale in (
            ('extract factor x100 refused by name', [100.0] * 3, [1.0] * 3),
            ('extract non-uniform ratio refused by name',
             [0.8, 0.8, 0.9], [1.0] * 3),
            ('extract zero layout scale refused by name',
             [0.8] * 3, [0.0] * 3)):
        bad_layout = dict(objects={'bad label': dict(
            type='FONT', group='g', scale=list(scale))})
        try:
            _es.declare_label_rescale(
                bad_layout, dict(groups={'g': {}}),
                dict(channels=[], static=[]),
                [dict(name='bad label', size=list(size))])
            misses[label] = 'declared without raising'
        except AssertionError as e:
            if 'bad label' in str(e):
                caught[label] = str(e)[:120]
            else:
                misses[label] = 'raised unnamed: %r' % (e,)
    return bool(misses), dict(font_object=name, role=role,
                              libraries=sorted(censuses),
                              caught=sorted(caught), misses=misses)


def _dup_hierarchy_assets(S):
    """Known-bad: no animated_root, and the animated group holding the most
    anim owners duplicated as a second group -- its owners resolve to two
    editable objects each (the 08:02 duplicate-override shape)."""
    bad = copy.deepcopy(S['assets'])
    bad.pop('animated_root', None)
    owners = {c['owner'] for c in S['anim']['channels'] + S['anim']['static']
              if c.get('owner_kind') != 'MATERIAL'}
    cand = [(len(set(v['members']) & owners), g)
            for g, v in bad['groups'].items() if v.get('animated')]
    assert cand and max(cand)[0] > 0, 'no animated group holds an anim owner'
    g = max(cand)[1]
    bad['groups']['zz-duplicate-hierarchy'] = copy.deepcopy(bad['groups'][g])
    return bad


def run(spec_dir=None, verbose=False, relist=False):
    """relist=False is the build gate (build_unit's own verify_* expectations). relist=True also runs the
    re-list selftest (~100 s; a re-list check is not a build check, so it does not gate the build).
    Cases are enumerated from the spec's declared features (module docstring)."""
    t0 = time.time()
    S = _load(spec_dir or P('unit1-build', 'spec'))
    res = []

    def pos(name, fn):
        try:
            ok, ev = fn()
        except Exception as e:            # an expectation that crashes on the reference is a failing check
            ok, ev = False, 'raised %r' % e
        res.append(dict(kind='reference must PASS', check=name, ok=bool(ok), evidence=ev))

    def neg(name, fn):
        try:
            caught, ev = fn()
            caught = not caught
        except Exception as e:
            caught, ev = True, 'raised %r' % e
        res.append(dict(kind='known-bad must FAIL', check=name, ok=bool(caught), evidence=ev))

    pos('composition (proof frames vs %s)' % ('declared reference dump' if S['ref'] else 'spec completeness'),
        lambda: chk_composition(S))
    pos('camera %s vs %s' % ('rig' if S['camera'].get('rig') else 'keyed',
                              'declared reference dump' if S['camera'].get('rig') and S['ref'] else 'spec rail/channels'),
        lambda: chk_camera(S))
    def declared_broken(kind, name, problem):
        # declared-but-missing/wrong-shape: the feature's case slot stays, as a FAIL naming
        # the problem -- never a silently smaller passing run (REV-U2-SELFTEST-GEN).
        res.append(dict(kind=kind, check=name, ok=False,
                        evidence=dict(declared_but_broken=problem)))
    if S['pencil_ref']:
        pos('pencil reference vs %s' % ('declared reference dump' if S['ref'] else 'spec composition'),
            lambda: chk_pencil(S))
    elif S['pencil_declared']:
        declared_broken('reference must PASS',
                        'pencil reference vs declared asserts.ref', S['pencil_problem'])
    if S['dash']:
        pos('dash islands vs approved stroke / reference ends', lambda: chk_dash(S))
    elif S['dash_declared']:
        declared_broken('reference must PASS',
                        'dash islands vs approved stroke / reference ends', S['dash_problem'])
    if S['hide']:
        pos('hide_render listing incl. rig helpers; runs vs %s' % ('reference' if S['ref'] else 'spec partition/complement'),
            lambda: chk_hide(S))
    pos('spec layers: authored fades accepted, own hide layer discovered/planned',
        lambda: chk_spec_layers_authored(S))
    pos('fades applied: report + ensured materials pass; presence merge mirrors add_presence',
        lambda: chk_fades_applied(S))
    pos('owner resolution: every anim owner in an animated group = one editable object, '
        'every builder-resolved name = one ID in its library census',
        lambda: chk_owner_resolution(S))
    if relist:
        pos('re-list selftest (synthetic good + mutations)', lambda: chk_relist(S))
    if E.rig_subtree(S['layout']):
        neg('KNOWN-BAD 00:58 rig parts expected from hybrid layout+anim',
            lambda: chk_composition(S, _hybrid_targets))
    else:
        neg('KNOWN-BAD composition target shifted 0.02 u (first spec object)',
            lambda: chk_composition(S, _perturbed_targets(S)))
    if S['pencil_ref']:
        span = X.rig_drawing_span(S['pencil_ref'])
        neg('KNOWN-BAD proof frame inside the pencil drawing span',
            lambda: chk_composition(S, frames=(S['proof_frames'][0], (span[0] + span[1]) // 2,
                                                S['proof_frames'][-1])))
        neg('KNOWN-BAD pencil reference from hybrid layout', lambda: chk_pencil(S, _hybrid_pencil_ref(S)))
    elif S['pencil_declared']:
        declared_broken('known-bad must FAIL',
                        'KNOWN-BAD proof frame inside the pencil drawing span', S['pencil_problem'])
        declared_broken('known-bad must FAIL',
                        'KNOWN-BAD pencil reference from hybrid layout', S['pencil_problem'])
    if S['dash']:
        neg('KNOWN-BAD 01:01 dash shared count at every stroke end frame',
            lambda: chk_dash(S, _shared_count_dash(S)))
        neg('KNOWN-BAD dash mirror without the 1e-6 cutoff', lambda: chk_dash(S, _no_eps_dash))
    elif S['dash_declared']:
        declared_broken('known-bad must FAIL',
                        'KNOWN-BAD 01:01 dash shared count at every stroke end frame', S['dash_problem'])
        declared_broken('known-bad must FAIL',
                        'KNOWN-BAD dash mirror without the 1e-6 cutoff', S['dash_problem'])
    if S['hide']:
        listing, omit = _omitted_listing(S)
        neg('KNOWN-BAD 01:05 hide listing omitting %s' % (omit[:2],),
            lambda: chk_hide(S, listing))
    neg('KNOWN-BAD camera expectation shifted 0.02 u', lambda: chk_camera(S, _shifted_camera(S)))
    neg('KNOWN-BAD fades-placeholder.json layer added to this spec', lambda: _actual_spec_copy(
        S, lambda files: files.__setitem__('fades-placeholder', dict(status='PLACEHOLDER'))))
    neg('KNOWN-BAD INDEX lists fades-placeholder in this spec', lambda: _actual_spec_copy(
        S, lambda files: files.__setitem__('INDEX', dict(
            files.get('INDEX', {}), order=list(files.get('INDEX', {}).get('order', [])) + ['fades-placeholder']))))
    neg('KNOWN-BAD fades.json status PLACEHOLDER in this spec', lambda: _actual_spec_copy(
        S, lambda files: files.__setitem__('fades', dict(files.get('fades', {}),
                                                         status='PLACEHOLDER - events not authored'))))
    neg('KNOWN-BAD intended-differences PLACEHOLDER entry in this spec', lambda: _actual_spec_copy(
        S, lambda files: files.__setitem__('intended-differences', dict(differences=list(
            files.get('intended-differences', {}).get('differences', [])) + [dict(id='FADES-PLACEHOLDER')]))))
    neg('KNOWN-BAD second hide-render layer added to this spec', lambda: _actual_spec_copy(
        S, lambda files: files.__setitem__('zz-hide-render', {})))
    neg('KNOWN-BAD TODO planted in an in-range chunk file', lambda: _todo_planted('spec'))
    neg('KNOWN-BAD TODO planted in adjacent spec-*-fill.json', lambda: _todo_planted('fill'))
    fs, report, mat = _fade_fixture(S)
    neg('KNOWN-BAD fades layer present but not applied', lambda: (
        not E.fades_applied_problems(fs, None, {}), E.fades_applied_problems(fs, None, {})))
    neg('KNOWN-BAD fades applied, materials not ensured', lambda: (
        not E.fades_applied_problems(fs, report, None), E.fades_applied_problems(fs, report, None)))
    neg('KNOWN-BAD fade material linked-unprepared', lambda: (
        not E.fades_applied_problems(fs, report, {mat: 'linked-unprepared'}),
        E.fades_applied_problems(fs, report, {mat: 'linked-unprepared'})))
    wrong = [dict(r, id=r['id'] + '-OTHER') for r in report]
    neg('KNOWN-BAD applied fade group id differs', lambda: (
        not E.fades_applied_problems(fs, wrong, {mat: 'present'}),
        E.fades_applied_problems(fs, wrong, {mat: 'present'})))
    neg('KNOWN-BAD duplicate override hierarchy (owners resolve twice)',
        lambda: chk_owner_resolution(S, _dup_hierarchy_assets(S)))
    neg('KNOWN-BAD assets.library census missing a static/look material owner',
        lambda: chk_owner_resolution(S, census=_census_missing_material(S)))
    neg('KNOWN-BAD census missing a hide carrier + a static-set object',
        lambda: chk_owner_resolution(S, censuses_override=_censuses_missing_carrier(S)))
    neg('KNOWN-BAD census parentless cross-library member + missing font file',
        lambda: chk_owner_resolution(
            S, censuses_override=_censuses_parentless_and_bad_font(S)))
    neg('KNOWN-BAD builder_resolution declared-but-missing names '
        '(per-guard enumeration)',
        lambda: _builder_resolution_guard_mutations(S))
    neg('KNOWN-BAD placement FONT ratio unbounded + font evidence '
        'aggregate (per-guard enumeration)',
        lambda: _placement_font_guard_mutations(S))
    failed = [r['check'] for r in res if not r['ok']]
    out = dict(verdict='PASS' if not failed else 'FAIL', passed=len(res) - len(failed), total=len(res),
               failed=failed, seconds=round(time.time() - t0, 2), spec=S['dir'],
               features=S['features'], results=res)
    if verbose:
        for r in res:
            print('%-4s %-19s %s :: %s' % ('ok' if r['ok'] else 'FAIL', r['kind'], r['check'], json.dumps(r['evidence'], default=str)[:260]))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    spec = args[0] if args else P('unit1-build', 'spec')
    o = run(spec, verbose=True, relist='--relist' in sys.argv)
    proof_dir = os.path.join(os.path.dirname(os.path.abspath(spec)), 'proof')
    if os.path.isdir(proof_dir):
        json.dump(o, open(os.path.join(proof_dir, 'selftest-checks.json'), 'w'), indent=1, default=str)
    print('SELFTEST CHECKS', o['verdict'], '%d/%d' % (o['passed'], o['total']), '%.1fs' % o['seconds'], o['failed'] or '')
    sys.exit(0 if o['verdict'] == 'PASS' else 1)
