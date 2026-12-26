"""INV-U2-DUMP plain-Python acceptance of an evaluated render-state dump (gen_proof_dump.py output) and an
inventory dump (unit1-inventory/inv_method/dump_build.py output). No Blender.

  python3 unit2-build/check_dump.py DUMPDIR LABEL --frames N --sha SHA256 [--inv INV.json]
      [--exclude-clear-copies N]
  python3 unit2-build/check_dump.py --selftest      (reference pass + known-bad fails, on Unit 1's existing dumps)

PASS needs: eval_mode == 'depsgraph'; not_evaluated empty; sha256_before == sha256_after == --sha; n_frames == N;
every binary file's byte size == its declared shape; no late keys; camera_key_exact present; inventory dump (if
given) lists objects + F-curves for the same frame range. Exit 0 PASS, 1 FAIL (every failure printed).

Named exclusion class (U2-DUMP-ACCEPT, corrected U2-DUMP-ACCEPT-2, Dec 25 2026): Unit 2's reference carries 297
'Clear plate' copies in collection 'Dissolve | linked surfaces'. That collection is excluded from view layer
'ViewLayer' ONLY (unit2-ravi-v1/work/project/opening/dissolve.py L23); the second enabled view layer
'Under the prints' excludes 'Printed surfaces' instead (L24) and DOES render the copies. The compositor mixes the
two layers (Composite <- MixRGB <- 2 Render Layers) with the keyed Mix Fac F-curve, so on every frame where Fac > 0
the copies reach the picture. gen_proof_dump.py evaluates one depsgraph (the 'ViewLayer' layer), so neither the
'Under the prints' state nor the Fac channel is in the evaluated dump. The waiver therefore does NOT say the copies
are "never picture": it names the dump's BOUNDARY. --exclude-clear-copies N waives not_evaluated ONLY for that
class, and only when the inventory dump proves every excluded object (name 'Clear plate | <base>', <base> in the
inventory, the copy in 'Dissolve | linked surfaces' and not visible, sharing <base>'s data (data name == <base>,
users >= 2), 'dissolves' + 'background' custom props; count == N, unique names, the Dissolve collection is exactly
that set) AND the scene is exactly the shape dissolve.py builds: view layers exactly ['ViewLayer', 'Under the
prints'], both enabled, no other layer; compositor node types exactly Composite + MixRGB + RLayers; the Mix Fac
F-curve 'nodes["Mix"].inputs[0].default_value' present with change intervals. Those Fac change intervals are
printed and written to <DUMPDIR>/<LABEL>-acceptance.json as OUT-OF-DUMP frames: the dump does not cover the picture
on those frames (Fac > 0 lies inside them; dissolve.py keys Fac only at span frames +-1 with 0 at both borders, so
it holds 0 between intervals - a code fact, not dumped). Anything else in not_evaluated still FAILs; without the
flag, not_evaluated must be empty (per-name waiver, never a blanket one).

Every animation source the inventory dump records for the compositor tree is covered (U2-DUMP-ACCEPT-3, after
REV-U2-DUMP-ACCEPT-2): the waiver FAILs when the tree has any driver (a driver overrides the keyed value) or any NLA
track (NLA evaluates above/instead of the action), when the tree's action has any F-curve other than the Mix Fac,
when the Fac curve has modifiers, or when the measured Fac is non-zero at the first or last dumped frame
(v_first/v_last) or below 0 anywhere (vmin). Fac is sampled by fc.evaluate on every frame, so the change intervals
are measured, not notes.

Every OTHER source that can change Fac, view-layer use or compositor state (U2-DUMP-ACCEPT-4, after
REV-U2-DUMP-ACCEPT-3). FINITE LIST, field by field of the inventory dump schema (dump_build.py), each CHECKED or
UNPROVEN - a review checks this list, not an open question:
  S1 scene.anim (scene action F-curves, drivers, NLA). The scene owns view_layers[*].use, use_nodes, render.* and
     can drive node_tree.nodes[...] by path. CHECKED: must be null/empty (live: null); anything there FAILs.
  S2 compositor_nodes.anim (tree action F-curves, drivers, NLA). CHECKED above: only the one Mix Fac F-curve, no
     drivers, no NLA, no modifiers.
  S3 Mix Fac F-curve values v_first, v_last, vmin, vmax. CHECKED: each a finite real number (not bool, not NaN/inf;
     NaN fails every comparison open), v_first == v_last == 0, vmin >= 0, vmax > 0.
  S4 scene.view_layers [name, use] read at one frame. CHECKED: exact shape, both True; held for all frames by S1.
  S5 scene.compositor (use_nodes) read at one frame. CHECKED: must be True; held for all frames by S1.
  S6 compositor_nodes.types / .groups. CHECKED: types exactly the 3 (no group node, so no nested tree can act);
     groups must be empty.
  S7 scene.handlers frame_change_pre/_post, render_pre/_post (Python run per frame can set anything). CHECKED: each
     must be present and empty (missing = FAIL). load_post runs once before the dump, so its effect is already in the
     dumped state (it is not a per-frame source).
  S8 sequencer (with non-sound strips the sequencer output replaces the compositor picture). CHECKED: top-level
     'sequencer' must be a list containing only SOUND strips (live: []); missing = FAIL.
  S9 owners: only the scene ID and the compositor node tree ID own these RNA paths, so drivers/F-curves on any
     other ID cannot write them (Blender drivers write their owner's path). Covered by S1 + S2.
  NOT DUMPED (-> UNPROVEN items 5-10 below): Python side effects outside handlers (text blocks registered as modules -
  the dump records text names/lengths only, not use_module; add-ons; driver-namespace functions), and Fac between
  whole frames (sub-frame values matter only with motion blur, recorded False, and the compositor runs per frame).
  Static settings from the RNA of the four node types (CompositorNodeRLayers, CompositorNodeMixRGB,
  CompositorNodeComposite: inputs[*].is_linked / links, .mute, RLayers.scene, RLayers.layer) and RenderSettings
  post-processing (use_compositing, use_sequencer, use_single_layer) that change Fac or the composited picture and are
  not in the dump (U2-DUMP-ACCEPT-5, after REV-U2-DUMP-ACCEPT-4): a link INTO the Mix Fac socket (a linked input
  ignores its default value and F-curve), node mute (muted Mix passes Image 1; muted Composite/RLayers), render.
  use_compositing (off = compositor skipped), render.use_single_layer (renders only the active layer) and each
  RLayers node's .scene (may read another scene). use_sequencer is harmless while S8 holds (sound-only strips).
  BOUNDARY: this list (S1-S9 + these not-dumped items) is the complete set this checker accounts for; plain-Python
  checking stops here (Ravi, 05:36 EST Dec 25 2026) and every UNPROVEN item is closed by one read in
  U2-VERIFY-COMP-LINKS, never by widening this file.

UNPROVEN (named, never claimed; also written to the acceptance JSON 'unproven'; verify item U2-VERIFY-COMP-LINKS in
the next admitted Unit 2 Blender session, U2-GEN-BUILD):
  1. compositor node COUNTS: the inventory dump stores node types as a de-duplicated set, so a third Render Layers
     node or a second Mix node is invisible here;
  2. Mix Image-1 wiring: Fac 0 outputs Image 1, so the picture outside the intervals is 'ViewLayer' only if Image 1 is
     fed by the 'ViewLayer' Render Layers node (dissolve.py L56-57 code fact), not dumped;
  3. Fac == 0 between intervals: the intervals record change only; the held 0 between them is a dissolve.py L60-68
     code fact (v_first == v_last == 0 and vmin >= 0 bound it, but a flat non-zero plateau between two intervals
     would still show as change at its edges only);
  4. per-view-layer collection exclude flags (which collections each layer excludes): dissolve.py L19-24, not dumped;
  5. Python side effects outside frame/render handlers (see NOT DUMPED);
  6. Fac between whole frames (see NOT DUMPED);
  7. a link into the Mix Fac socket (inputs[0].is_linked): dissolve.py L56-58 build exactly 3 links, code fact;
  8. node mute on Composite, Mix and both Render Layers nodes: not set by dissolve.py, not dumped;
  9. render.use_compositing: dissolve.py L47 sets True, code fact, not dumped;
  10. render.use_single_layer and each Render Layers node's .scene: not dumped.
"""
UNPROVEN = [
    'compositor node counts: inventory dump stores node types de-duplicated; a third Render Layers or second Mix node '
    'is invisible (verify: dump node list with counts in the next admitted session)',
    'Mix Image-1 <- ViewLayer Render Layers wiring: Fac 0 outputs Image 1; dissolve.py L56-57 code fact, not dumped '
    '(verify: dump links, RLayers.layer, Mix blend_type/use_alpha)',
    'Fac == 0 between change intervals: dissolve.py L60-68 code fact; intervals record change only (verify: Fac value '
    'per frame in the next admitted session or U2-INV-FADES-18 measured read)',
    'per-view-layer collection exclude flags: dissolve.py L19-24 code fact, not dumped (verify: dump each layer\'s '
    'layer_collection exclude flags)',
    'Python side effects outside frame/render handlers: text blocks registered as modules (dump records text names '
    'and lengths only, not use_module), add-ons, driver-namespace functions (verify: U2-VERIFY-COMP-LINKS reads Fac, '
    'layer use and use_nodes per frame AFTER scene.frame_set, which includes any such effect)',
    'Fac between whole frames: sub-frame values matter only with motion blur (recorded False); not dumped',
    'link into the Mix Fac socket: a linked input ignores its default value and F-curve; dissolve.py L56-58 build '
    'exactly 3 links (code fact), not dumped (verify: link set exactly 3, Mix.inputs[0].is_linked False)',
    'node mute on Composite, Mix and both Render Layers nodes: muted Mix passes Image 1; not dumped (verify: no node '
    'muted)',
    'render.use_compositing: off skips the compositor; dissolve.py L47 sets True (code fact), not dumped (verify: True '
    'on every frame after frame_set)',
    'render.use_single_layer and Render Layers .scene: single-layer renders only the active layer, a Render Layers '
    'node can read another scene; not dumped (verify: use_single_layer False every frame, each RLayers.scene == scene)',
]
UNPROVEN_KEYS = ['node counts', 'Image-1', 'between change intervals', 'exclude flags', 'Python side effects',
                 'between whole frames', 'Mix Fac socket', 'node mute', 'use_compositing', 'use_single_layer']
VERIFY_JOB = 'U2-VERIFY-COMP-LINKS'
CLEAR_PREFIX = 'Clear plate | '
CLEAR_COLLECTION = 'Dissolve | linked surfaces'
LAYERS = [['ViewLayer', True], ['Under the prints', True]]
COMP_TYPES = ['CompositorNodeComposite', 'CompositorNodeMixRGB', 'CompositorNodeRLayers']
FAC_PATH = 'nodes["Mix"].inputs[0].default_value'
import json, math, os, sys, shutil, tempfile

DT = {'mw.f32': 4, 'col.f32': 4, 'pres.u8': 1, 'ch.f32': 4}


def clear_copy_fails(ne, n_expected, iv):
    """Prove not_evaluated is exactly the named Clear-copy class, from inventory evidence. [] = proven."""
    if not isinstance(ne, list):
        return ['not_evaluated missing or not a list: %r' % (ne,)]
    fails = []
    if len(ne) != n_expected:
        fails.append('clear-copy exclusion count %d != expected %d' % (len(ne), n_expected))
    if len(set(ne)) != len(ne):
        fails.append('clear-copy exclusion has duplicate names: %r'
                     % sorted(x for x in set(ne) if ne.count(x) > 1))
    if iv is None:
        return fails + ['clear-copy exclusion needs the inventory dump (--inv) as evidence']
    objs = {o.get('name'): o for o in iv.get('objects') or [] if isinstance(o, dict)}
    dissolve = {name for name, o in objs.items()
                if any(isinstance(c, (list, tuple)) and c and c[0] == CLEAR_COLLECTION
                       for c in o.get('collections') or [])}
    if dissolve != set(ne):
        fails.append('inventory %r collection != excluded set: only-in-inventory %r, only-excluded %r'
                     % (CLEAR_COLLECTION, sorted(dissolve - set(ne)), sorted(set(ne) - dissolve)))
    for name in ne:
        o = objs.get(name)
        if not isinstance(name, str) or not name.startswith(CLEAR_PREFIX):
            fails.append('excluded object is not a Clear copy by name: %r' % (name,)); continue
        base = name[len(CLEAR_PREFIX):]
        if o is None:
            fails.append('excluded Clear copy %r not in inventory' % name); continue
        if base not in objs:
            fails.append('Clear copy %r has no counterpart %r in inventory' % (name, base))
        if o.get('visible'):
            fails.append('Clear copy %r is visible in inventory' % name)
        data = o.get('data') or {}
        if data.get('name') != base or (data.get('users') or 0) < 2:
            fails.append('Clear copy %r does not share counterpart data (data %r users %r)'
                         % (name, data.get('name'), data.get('users')))
        props = o.get('custom_props') or {}
        if 'dissolves' not in props or 'background' not in props:
            fails.append('Clear copy %r lacks dissolves/background custom props' % name)
    fails += layer_shape_fails(iv)
    return fails


def layer_shape_fails(iv):
    """The scene must be exactly dissolve.py's two-layer + keyed-Mix shape, else the waiver is unproven."""
    sc = iv.get('scene') if isinstance(iv, dict) else None
    if not isinstance(sc, dict):
        return ['clear-copy exclusion: inventory has no scene section']
    fails = []
    vl = sc.get('view_layers')
    if not isinstance(vl, list) or [list(x) if isinstance(x, (list, tuple)) else x for x in vl] != LAYERS:
        fails.append('clear-copy exclusion: view layers %r != exactly %r' % (vl, LAYERS))
    cn = sc.get('compositor_nodes')
    if not isinstance(cn, dict) or sorted(cn.get('types') or []) != sorted(COMP_TYPES):
        fails.append('clear-copy exclusion: compositor node types %r != %r'
                     % ((cn or {}).get('types') if isinstance(cn, dict) else cn, COMP_TYPES))
    if fac_intervals(iv) is None:
        fails.append('clear-copy exclusion: Mix Fac F-curve %r with change intervals missing' % FAC_PATH)
    fails += fac_source_fails(cn)
    fails += scene_source_fails(sc, iv)
    return fails


def _real(v):
    """Finite real number, fail-closed: bool, None, NaN and inf are not (NaN slips through every < / > test)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def scene_source_fails(sc, iv):
    """S1, S5-S8 of the source enumeration: nothing outside the compositor tree may change Fac, layer use or
    compositor state on any frame. [] = covered. (REV-U2-DUMP-ACCEPT-3)"""
    fails = []
    an = sc.get('anim', 'MISSING')
    if an == 'MISSING':
        fails.append('clear-copy exclusion: scene.anim not recorded (cannot prove no scene animation)')
    elif an:
        what = []
        if isinstance(an, dict):
            what += ['fcurve ' + str(f.get('path') if isinstance(f, dict) else f) for f in an.get('fcurves') or []]
            what += ['driver ' + str(d.get('path') if isinstance(d, dict) else d) for d in an.get('drivers') or []]
            what += ['nla ' + str(t[0] if isinstance(t, (list, tuple)) and t else t) for t in an.get('nla') or []]
            if an.get('action') and not an.get('fcurves'):
                what.append('action ' + str(an.get('action')))
        fails.append('clear-copy exclusion: scene has animation data %r (the scene can key view_layers[*].use, '
                     'use_nodes, render.* or drive node_tree.nodes[...]; must be empty)' % (what or an,))
    if sc.get('compositor') is not True:
        fails.append('clear-copy exclusion: compositor (use_nodes) %r, must be True' % (sc.get('compositor'),))
    cn = sc.get('compositor_nodes')
    if isinstance(cn, dict) and cn.get('groups'):
        fails.append('clear-copy exclusion: compositor has node groups %r' % (cn.get('groups'),))
    h = sc.get('handlers')
    for k in ('frame_change_pre', 'frame_change_post', 'render_pre', 'render_post'):
        v = h.get(k) if isinstance(h, dict) else None
        if not isinstance(v, list) or v:
            fails.append('clear-copy exclusion: handler list %s = %r, must be recorded and empty (per-frame Python '
                         'can set Fac, layer use or use_nodes)' % (k, v))
    seq = iv.get('sequencer', 'MISSING') if isinstance(iv, dict) else 'MISSING'
    if not isinstance(seq, list):
        fails.append('clear-copy exclusion: sequencer %r not recorded as a list' % (seq,))
    else:
        bad = [s.get('name') if isinstance(s, dict) else s for s in seq
               if not (isinstance(s, dict) and s.get('type') == 'SOUND')]
        if bad:
            fails.append('clear-copy exclusion: sequencer has non-sound strips %r (they replace the compositor '
                         'picture)' % bad)
    return fails


def fac_source_fails(cn):
    """Every animation source the dump records on the compositor tree must leave Fac == the measured F-curve, and
    that curve must be 0 at both dumped ends and never negative. [] = covered. (REV-U2-DUMP-ACCEPT-2)"""
    if not isinstance(cn, dict):
        return []                       # already failed in layer_shape_fails
    an = cn.get('anim')
    if not isinstance(an, dict):
        return []                       # no Fac curve -> already failed via fac_intervals
    fails = []
    if an.get('drivers'):
        fails.append('clear-copy exclusion: compositor tree has drivers %r (a driver overrides the keyed Fac)'
                     % [d.get('path') if isinstance(d, dict) else d for d in an['drivers']])
    if an.get('nla'):
        fails.append('clear-copy exclusion: compositor tree has NLA tracks %r (NLA evaluates above the action)'
                     % [t[0] if isinstance(t, (list, tuple)) and t else t for t in an['nla']])
    fcs = an.get('fcurves') if isinstance(an.get('fcurves'), list) else []
    other = [fc.get('path') if isinstance(fc, dict) else fc for fc in fcs
             if not (isinstance(fc, dict) and fc.get('path') == FAC_PATH)]
    if other:
        fails.append('clear-copy exclusion: compositor action animates more than the Mix Fac: %r' % other)
    facs = [fc for fc in fcs if isinstance(fc, dict) and fc.get('path') == FAC_PATH]
    if len(facs) > 1:
        fails.append('clear-copy exclusion: %d Mix Fac F-curves' % len(facs))
    for fc in facs[:1]:
        if fc.get('mods'):
            fails.append('clear-copy exclusion: Mix Fac F-curve has modifiers %r' % (fc.get('mods'),))
        for key in ('v_first', 'v_last'):
            v = fc.get(key)
            if not _real(v) or abs(v) > 1e-6:
                fails.append('clear-copy exclusion: Mix Fac %s = %r, must be 0 (Fac held non-zero outside the '
                             'intervals puts Under the prints in the picture)' % (key, v))
        v = fc.get('vmin')
        if not _real(v) or not (v >= -1e-6):
            fails.append('clear-copy exclusion: Mix Fac vmin = %r, must be a finite number >= 0' % (v,))
        v = fc.get('vmax')
        if not _real(v) or not (v > 0):
            fails.append('clear-copy exclusion: Mix Fac vmax = %r, must be a finite number > 0' % (v,))
    return fails


def fac_intervals(iv):
    """Change intervals of the compositor Mix Fac F-curve from the inventory dump, or None when absent/malformed."""
    try:
        fcs = iv['scene']['compositor_nodes']['anim']['fcurves']
    except (KeyError, TypeError):
        return None
    for fc in fcs if isinstance(fcs, list) else []:
        if isinstance(fc, dict) and fc.get('path') == FAC_PATH:
            ivs = fc.get('intervals')
            if (isinstance(ivs, list) and ivs and (fc.get('vmax') or 0) > 0 and
                    all(isinstance(x, list) and len(x) == 2 and all(isinstance(v, int) for v in x) and x[0] < x[1]
                        for x in ivs)):
                return [list(x) for x in ivs]
            return None
    return None


def write_acceptance(d, label, iv, fails):
    """Record the dump's boundary: Fac change intervals are OUT-OF-DUMP frames, never a pass for those frames."""
    ivs = fac_intervals(iv) if iv is not None else None
    rec = dict(label=label, verdict='PASS' if not fails else 'FAIL', fails=fails,
               covered_layer='ViewLayer',
               uncovered_layer='Under the prints',
               out_of_dump_fac_change_intervals=ivs,
               out_of_dump_frames=sum(b - a + 1 for a, b in ivs) if ivs else None,
               unproven=UNPROVEN, verify_job=VERIFY_JOB,
               boundary=('evaluated dump covers the ViewLayer depsgraph only; on these Fac change intervals the '
                         'composited picture also includes Under the prints (297 Clear copies); compared against '
                         'the measured fade curve in U2-COMPARE, not by this dump'))
    p = os.path.join(d, label + '-acceptance.json')
    json.dump(rec, open(p + '.tmp', 'w'), indent=1)
    os.replace(p + '.tmp', p)
    return rec


def check(d, label, frames, sha, inv=None, exclude_clear=None):
    fails = []
    try:
        h = json.load(open(os.path.join(d, label + '.json')))
    except Exception as e:
        return ['header unreadable: %s' % e]
    if h.get('eval_mode') != 'depsgraph':
        fails.append('eval_mode %r != depsgraph' % h.get('eval_mode'))
    iv = None
    if inv:
        try:
            iv = json.load(open(inv))
        except Exception as e:
            fails.append('inventory dump unreadable: %s' % e)
    if exclude_clear is None:
        if h.get('not_evaluated') is None or h.get('not_evaluated'):
            fails.append('not_evaluated missing or non-empty: %r' % (h.get('not_evaluated'),))
    else:
        fails += clear_copy_fails(h.get('not_evaluated'), exclude_clear, iv)
    if not (h.get('sha256_before') == h.get('sha256_after') == sha):
        fails.append('reference hash: before %s after %s expected %s' % (h.get('sha256_before'), h.get('sha256_after'), sha))
    if h.get('n_frames') != frames:
        fails.append('n_frames %r != %d' % (h.get('n_frames'), frames))
    if h.get('late_keys'):
        fails.append('late keys (objects appearing after frame 1, unmapped): %d e.g. %s' % (len(h['late_keys']), list(h['late_keys'])[:5]))
    # dumps written after U1-COMPARE-FAILS (incl. every Unit 2 dump, look_mode set) record the exact render-camera
    # key; Unit 1's 01:30 reference dump predates it and records camera_key only
    if 'look_mode' in h and not h.get('camera_key_exact'):
        fails.append('camera_key_exact missing')
    if not (h.get('camera_key_exact') or h.get('camera_key')):
        fails.append('no render camera recorded')
    for x, sz in DT.items():
        p = os.path.join(d, '%s.%s' % (label, x))
        shp = h.get('shapes', {}).get(x)
        if shp is None or not os.path.exists(p):
            fails.append('%s missing' % x); continue
        n = sz
        for v in shp:
            n *= v
        if os.path.getsize(p) != n:
            fails.append('%s size %d != shape %s (%d)' % (x, os.path.getsize(p), shp, n))
        if shp[0] != frames:
            fails.append('%s frames %d != %d' % (x, shp[0], frames))
    if iv is not None:
        if not iv.get('objects'):
            fails.append('inventory dump has no objects')
        fr = iv.get('frames')
        if fr and fr[1] - fr[0] + 1 != frames:
            fails.append('inventory frames %s != %d' % (fr, frames))
    return fails


def selftest():
    """Reference: Unit 1 FIX1 evaldump (proof/evaldump/fix1) + INV-U1 dump-FIX1.json must PASS; 6 known-bads must FAIL."""
    P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep  # from this file (SYS-CI-SNAPSHOT-2)
    D = P + 'unit1-build/proof/evaldump'
    INV = P + 'unit1-inventory/inv_method/dump-FIX1.json'
    SHA = 'e05a19d5a8e38df839c4c9251bd9b22fd865178642b93e2d11fdf72c44125a39'
    res = []
    ref = check(D, 'fix1', 1356, SHA, INV)
    res.append(('reference passes', not ref, ref))
    tmp = tempfile.mkdtemp(dir=P + 'unit2-build/scratch')
    try:
        h0 = json.load(open(os.path.join(D, 'fix1.json')))
        for x in DT:   # symlinks: no copy of 100+ MB binaries
            os.symlink(os.path.join(D, 'fix1.' + x), os.path.join(tmp, 'bad.' + x))
        bads = [('not evaluated', dict(not_evaluated=['X'])), ('eval mode', dict(eval_mode='stored')),
                ('hash changed', dict(sha256_after='0' * 64)), ('late key', dict(late_keys={'Y': 5})),
                ('frame count', dict(n_frames=1355)), ('no provenance', dict(not_evaluated=None)),
                ('new dump without exact camera', dict(look_mode='auto'))]
        for name, patch in bads:
            h = dict(h0); h.update(patch)
            json.dump(h, open(os.path.join(tmp, 'bad.json'), 'w'))
            f = check(tmp, 'bad', 1356, SHA)
            res.append(('known-bad fails: ' + name, bool(f), f[:1]))
        os.unlink(os.path.join(tmp, 'bad.ch.f32'))
        open(os.path.join(tmp, 'bad.ch.f32'), 'wb').write(b'\0' * 16)   # truncated binary
        json.dump(h0, open(os.path.join(tmp, 'bad.json'), 'w'))
        f = check(tmp, 'bad', 1356, SHA)
        res.append(('known-bad fails: truncated binary', bool(f), f[:1]))
        os.unlink(os.path.join(tmp, 'bad.ch.f32'))
        os.symlink(os.path.join(D, 'fix1.ch.f32'), os.path.join(tmp, 'bad.ch.f32'))
        # Clear-copy exclusion class: one proven copy passes; every unproven variant fails
        def clear_inv(extra=(), **over):
            extra = list(extra)
            copy = {'name': 'Clear plate | Widget', 'collections': [[CLEAR_COLLECTION, 'local']],
                    'visible': False, 'data': {'name': 'Widget', 'users': 2},
                    'custom_props': {'dissolves': 'x', 'background': 'True'}}
            scene = {'view_layers': [list(x) for x in LAYERS],
                     'compositor_nodes': {'types': list(COMP_TYPES), 'anim': {'fcurves': [
                         {'path': FAC_PATH, 'intervals': [[50, 59], [84, 93]], 'vmax': 0.99, 'vmin': 0.0,
                          'v_first': 0.0, 'v_last': 0.0, 'mods': []}]}}}
            scene.update({'anim': None, 'compositor': True,
                          'handlers': {'frame_change_pre': [], 'frame_change_post': [], 'render_pre': [],
                                       'render_post': [], 'load_post': ['_on_blendfile_load_post']}})
            scene.update(over.pop('_scene', {}))
            seq = over.pop('_seq', [])
            copy.update(over)
            r = {'frames': [1, 1356], 'objects': [{'name': 'Widget'}, copy] + extra, 'scene': scene, 'sequencer': seq}
            if seq == 'DROP':
                del r['sequencer']
            return r
        def fac_mut(fn):
            ivobj = clear_inv()
            an = ivobj['scene']['compositor_nodes']['anim']
            fn(an, an['fcurves'][0])
            return ivobj
        invp = os.path.join(tmp, 'inv.json')
        def clear_check(ne, n, ivobj):
            h = dict(h0); h['not_evaluated'] = ne
            json.dump(h, open(os.path.join(tmp, 'bad.json'), 'w'))
            if ivobj is None:
                return check(tmp, 'bad', 1356, SHA, None, exclude_clear=n)
            json.dump(ivobj, open(invp, 'w'))
            return check(tmp, 'bad', 1356, SHA, invp, exclude_clear=n)
        C1 = ['Clear plate | Widget']
        f = clear_check(C1, 1, clear_inv())
        res.append(('proven Clear copy excluded passes', not f, f))
        f = clear_check(C1, 1, clear_inv(_seq=[{'name': 'VO', 'type': 'SOUND'}], _scene={'anim': {}}))
        res.append(('sound-only sequencer + empty scene anim passes', not f, f))
        clear_bads = [
            ('clear exclusion without inventory', (['Clear plate | Widget'], 1, None)),
            ('clear exclusion count mismatch', (['Clear plate | Widget'], 297, clear_inv())),
            ('non-Clear object excluded', (['Widget'], 1, clear_inv())),
            ('Clear copy visible', (['Clear plate | Widget'], 1, clear_inv(visible=True))),
            ('Clear copy wrong collection',
             (['Clear plate | Widget'], 1, clear_inv(collections=[['Elsewhere', 'local']]))),
            ('Clear copy unshared data',
             (['Clear plate | Widget'], 1, clear_inv(data={'name': 'Widget', 'users': 1}))),
            ('Clear copy no dissolves prop',
             (['Clear plate | Widget'], 1, clear_inv(custom_props={'background': 'True'}))),
            ('Clear copy duplicate names',
             (['Clear plate | Widget'] * 2, 2, clear_inv())),
            ('Clear copy missing from exclusion (inventory has extra)',
             ([], 0, clear_inv())),
            ('third enabled view layer',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'view_layers': [list(x) for x in LAYERS] + [['Extra', True]]}))),
            ('Under the prints layer missing',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'view_layers': [['ViewLayer', True]]}))),
            ('second layer disabled',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'view_layers': [['ViewLayer', True], ['Under the prints', False]]}))),
            ('no Fac curve while copies excluded',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'compositor_nodes': {'types': list(COMP_TYPES), 'anim': None}}))),
            ('Fac curve with no intervals',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'compositor_nodes': {'types': list(COMP_TYPES), 'anim': {'fcurves': [
                 {'path': FAC_PATH, 'intervals': [], 'vmax': 0.0}]}}}))),
            ('compositor topology changed',
             (['Clear plate | Widget'], 1, clear_inv(_scene={'compositor_nodes': {'types': COMP_TYPES + ['CompositorNodeAlphaOver'], 'anim': {'fcurves': [
                 {'path': FAC_PATH, 'intervals': [[50, 59]], 'vmax': 0.9}]}}}))),
            ('no scene section in inventory',
             (['Clear plate | Widget'], 1, dict(clear_inv(), scene=None))),
            ('driver on Mix Fac (overrides the keyed curve)',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: an.__setitem__('drivers', [
                 {'path': FAC_PATH, 'idx': 0, 'type': 'SCRIPTED', 'expr': '0.5', 'vars': []}])))),
            ('NLA strip on compositor tree',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: an.__setitem__('nla', [['t', [['s', 'Other', 1, 1356]]]])))),
            ('Fac held 0.5 at first frame (v_first)',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: fc.update(v_first=0.5)))),
            ('Fac held 0.5 at last frame (v_last)',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: fc.update(v_last=0.5)))),
            ('Fac v_first missing',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: fc.pop('v_first')))),
            ('Fac vmin negative (overshoot)',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: fc.update(vmin=-0.2)))),
            ('Fac F-curve with modifier',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: fc.update(mods=['NOISE'])))),
            ('compositor action animates another channel',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: an['fcurves'].append(
                 {'path': 'nodes["Mix"].mute', 'intervals': [], 'vmax': 1.0})))),
            ('two Mix Fac F-curves',
             (['Clear plate | Widget'], 1, fac_mut(lambda an, fc: an['fcurves'].append(dict(fc))))),
            # U2-DUMP-ACCEPT-4: every miss of REV-U2-DUMP-ACCEPT-3 probe3 + the rest of the source enumeration
            ('S1 scene anim keys ViewLayer.use',
             (C1, 1, clear_inv(_scene={'anim': {'action': 'A', 'fcurves': [
                 {'path': 'view_layers["ViewLayer"].use', 'intervals': [[600, 601]], 'vmax': 1.0}]}}))),
            ('S1 scene anim keys Under the prints.use',
             (C1, 1, clear_inv(_scene={'anim': {'action': 'A', 'fcurves': [
                 {'path': 'view_layers["Under the prints"].use', 'intervals': [[600, 601]], 'vmax': 1.0}]}}))),
            ('S1 scene anim keys use_nodes',
             (C1, 1, clear_inv(_scene={'anim': {'action': 'A', 'fcurves': [
                 {'path': 'use_nodes', 'intervals': [[600, 601]], 'vmax': 1.0}]}}))),
            ('S1 scene driver on node_tree Mix Fac',
             (C1, 1, clear_inv(_scene={'anim': {'drivers': [
                 {'path': 'node_tree.nodes["Mix"].inputs[0].default_value', 'idx': 0, 'type': 'SCRIPTED',
                  'expr': '0.5', 'vars': []}]}}))),
            ('S1 scene NLA', (C1, 1, clear_inv(_scene={'anim': {'nla': [['t', [['s', 'X', 1, 1356]]]]}}))),
            ('S1 scene action with no fcurves', (C1, 1, clear_inv(_scene={'anim': {'action': 'A'}}))),
            ('S1 scene.anim not recorded', (C1, 1, clear_inv(_scene={'anim': 'MISSING'}))),
            ('S3 Fac vmin NaN', (C1, 1, fac_mut(lambda an, fc: fc.update(vmin=float('nan'))))),
            ('S3 Fac v_last NaN', (C1, 1, fac_mut(lambda an, fc: fc.update(v_last=float('nan'))))),
            ('S3 Fac v_first inf', (C1, 1, fac_mut(lambda an, fc: fc.update(v_first=float('inf'))))),
            ('S3 Fac v_first bool False', (C1, 1, fac_mut(lambda an, fc: fc.update(v_first=False)))),
            ('S3 Fac vmax NaN', (C1, 1, fac_mut(lambda an, fc: fc.update(vmax=float('nan'))))),
            ('S5 compositor off', (C1, 1, clear_inv(_scene={'compositor': False}))),
            ('S6 compositor node group', (C1, 1, clear_inv(_scene={'compositor_nodes': dict(
                clear_inv()['scene']['compositor_nodes'], groups=[['G', 'local']])}))),
            ('S7 frame_change_pre handler', (C1, 1, clear_inv(_scene={'handlers': dict(
                clear_inv()['scene']['handlers'], frame_change_pre=['set_fac'])}))),
            ('S7 render_pre handler', (C1, 1, clear_inv(_scene={'handlers': dict(
                clear_inv()['scene']['handlers'], render_pre=['x'])}))),
            ('S7 handlers not recorded', (C1, 1, clear_inv(_scene={'handlers': None}))),
            ('S8 sequencer image strip', (C1, 1, clear_inv(_seq=[{'name': 'Img', 'type': 'IMAGE'}]))),
            ('S8 sequencer not recorded', (C1, 1, clear_inv(_seq='DROP'))),
            ('extra copy class excluded beside Clear copies',
             (['Clear plate | Widget', 'Shadow plate | Widget'], 2, clear_inv(extra=[
                 {'name': 'Shadow plate | Widget', 'collections': [[CLEAR_COLLECTION, 'local']], 'visible': False,
                  'data': {'name': 'Widget', 'users': 3}, 'custom_props': {'dissolves': 'x', 'background': 'True'}}]))),
        ]
        for name, args in clear_bads:
            f = clear_check(*args)
            res.append(('known-bad fails: ' + name, bool(f), f[:1]))
        rec = write_acceptance(tmp, 'bad', clear_inv(), [])
        okrec = (rec['out_of_dump_fac_change_intervals'] == [[50, 59], [84, 93]] and rec['out_of_dump_frames'] == 20
                 and json.load(open(os.path.join(tmp, 'bad-acceptance.json')))['uncovered_layer'] == 'Under the prints'
                 and rec['verify_job'] == VERIFY_JOB)
        res.append(('acceptance JSON names Fac intervals as out-of-dump boundary', okrec, rec.get('out_of_dump_frames')))
        # U2-DUMP-ACCEPT-5: the written JSON must list all 10 unproven items, each by its own key, once
        un = json.load(open(os.path.join(tmp, 'bad-acceptance.json')))['unproven']
        ok10 = (len(un) == len(UNPROVEN) == len(UNPROVEN_KEYS) == 10
                and all(sum(k in u for u in un) == 1 for k in UNPROVEN_KEYS))
        res.append(('acceptance JSON lists all 10 unproven items', ok10, len(un)))
        # known-bad: a JSON missing item 7 (Fac socket link) must fail the same test
        un9 = [u for u in un if 'Mix Fac socket' not in u]
        bad10 = (len(un9) == 10 and all(sum(k in u for u in un9) == 1 for k in UNPROVEN_KEYS))
        res.append(('known-bad fails: acceptance JSON missing the Fac-link item', not bad10, len(un9)))
    finally:
        shutil.rmtree(tmp)
    ok = all(r[1] for r in res)
    for r in res:
        print('PASS' if r[1] else 'FAIL', r[0], r[2] if not r[1] or r[0].startswith('known') else '')
    print('CHECK_DUMP SELFTEST', 'PASS' if ok else 'FAIL', '%d/%d' % (sum(r[1] for r in res), len(res)))
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--selftest':
        sys.exit(0 if selftest() else 1)
    d, label = a[0], a[1]
    frames = int(a[a.index('--frames') + 1]); sha = a[a.index('--sha') + 1]
    inv = a[a.index('--inv') + 1] if '--inv' in a else None
    excl = int(a[a.index('--exclude-clear-copies') + 1]) if '--exclude-clear-copies' in a else None
    f = check(d, label, frames, sha, inv, exclude_clear=excl)
    for x in f:
        print('FAIL', x)
    if excl is not None:
        ivj = None
        try:
            ivj = json.load(open(inv)) if inv else None
        except Exception:
            pass
        rec = write_acceptance(d, label, ivj, f)
        print('BOUNDARY not in dump: layer %r on Fac change intervals %s (%s frames) -> %s-acceptance.json'
              % (rec['uncovered_layer'], rec['out_of_dump_fac_change_intervals'], rec['out_of_dump_frames'], label))
    print('CHECK_DUMP', label, 'PASS' if not f else 'FAIL (%d)' % len(f))
    sys.exit(0 if not f else 1)
