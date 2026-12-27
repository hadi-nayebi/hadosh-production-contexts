"""INV-U2-DUMP plain-Python acceptance of an evaluated render-state dump (gen_proof_dump.py output) and an
inventory dump (unit1-inventory/inv_method/dump_build.py output). No Blender.

  python3 unit2-build/check_dump.py DUMPDIR LABEL --frames N --sha SHA256 [--inv INV.json]
      [--exclude-clear-copies N] [--allow-unreadable N]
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
# Constant-Fac shape (U4-DUMP-ACCEPT, Dec 26 2026): Unit 4 v3 carries 45 Clear copies with
# 'background'+'lesson' props and a Mix Fac that is constant 0.0: unlinked, no F-curve, no drivers,
# no NLA. Fac 0 outputs Image 1 only, so if Image 1 is the ViewLayer Render Layers node and
# ViewLayer excludes the Dissolve collection, the copies never reach the picture on any frame and
# the dump covers the whole picture (no out-of-dump interval). That is proven ONLY from the bound
# inventory record (dump_build.py detail: node counts/names/mute, Mix blend/use_alpha/use_clamp,
# Fac default+link state, RLayers scene/layer, links by socket index, render_post switches,
# per-layer collection excludes) plus the same S1/S5-S8 source enumeration as the keyed shape.
# Shapes are exact and never mixed: keyed Fac requires 'dissolves'+'background' props and change
# intervals; constant Fac requires 'background'+'lesson', Fac default exactly 0, and no tree
# animation at all. Fac > 0, Fac keyed, Fac linked, muted node, swapped Image 1/2 wiring, extra
# node, use_compositing off, use_single_layer on, or ViewLayer not excluding Dissolve all refuse
# by name. Remaining unproven for the constant shape: Python side effects outside handlers only.
UNPROVEN_CONSTANT = [
    'Python side effects outside frame/render handlers: text blocks registered as modules (dump records text names '
    'and lengths only, not use_module), add-ons, driver-namespace functions',
]
# Unreadable channels (U4-DUMP-ACCEPT): header 'unreadable' maps channel -> "KeyError@f<N>: '<key>'".
# Judged, never ignored: the channel must be in header channels, the key must be the channel's own
# object, values finite before frame N and NaN from N to the last frame, and no NaN/inf anywhere
# else in ch.f32. A non-empty unreadable set passes only under --allow-unreadable N with N exact
# (named waiver, listed in the acceptance JSON as a boundary: spec fill must not read those
# channels from frame N on).
CLEAR_PREFIX = 'Clear plate | '
CLEAR_COLLECTION = 'Dissolve | linked surfaces'
LAYERS = [['ViewLayer', True], ['Under the prints', True]]
COMP_TYPES = ['CompositorNodeComposite', 'CompositorNodeMixRGB', 'CompositorNodeRLayers']
FAC_PATH = 'nodes["Mix"].inputs[0].default_value'
import array, json, math, os, re, sys, shutil, tempfile

DT = {'mw.f32': 4, 'col.f32': 4, 'pres.u8': 1, 'ch.f32': 4}


def clear_copy_fails(ne, n_expected, iv):
    """Prove not_evaluated is exactly the named Clear-copy class, from inventory evidence. [] = proven."""
    if not isinstance(ne, list):
        return ['not_evaluated missing or not a list: %r' % (ne,)]
    fails = []
    if len(ne) != n_expected:
        fails.append('clear-copy exclusion count %d != expected %d' % (len(ne), n_expected))
    if not all(isinstance(x, str) for x in ne):
        fails.append('clear-copy exclusion names not all strings: %r' % (ne,))
        ne = [x for x in ne if isinstance(x, str)]
    if len(set(ne)) != len(ne):
        fails.append('clear-copy exclusion has duplicate names: %r'
                     % sorted(x for x in set(ne) if ne.count(x) > 1))
    if iv is None:
        return fails + ['clear-copy exclusion needs the inventory dump (--inv) as evidence']
    objs = {}
    for o in iv.get('objects') or []:
        if not isinstance(o, dict) or not isinstance(o.get('name'), str):
            fails.append('inventory object record malformed (name not a string): %r' % (o,)); continue
        if o['name'] in objs:
            fails.append('inventory has duplicate object name %r' % o['name'])
        objs[o['name']] = o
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
        if o.get('visible') is not False:
            fails.append('Clear copy %r visible %r in inventory, must be recorded False' % (name, o.get('visible')))
        data = o.get('data') or {}
        users = data.get('users')
        if data.get('name') != base or not isinstance(users, int) or isinstance(users, bool) or users < 2:
            fails.append('Clear copy %r does not share counterpart data (data %r users %r)'
                         % (name, data.get('name'), users))
        props = o.get('custom_props') or {}
        need = ('dissolves', 'background') if clear_shape(iv) == 'keyed' else ('background', 'lesson')
        if any(not isinstance(props.get(k), str) or not props.get(k) for k in need):
            fails.append('Clear copy %r lacks %s custom props (%s Fac shape)'
                         % (name, '/'.join(need), clear_shape(iv)))
    fails += layer_shape_fails(iv)
    return fails


def clear_shape(iv):
    """'keyed' when the inventory records a Mix Fac F-curve, else 'constant' (proven in layer_shape_fails)."""
    try:
        fcs = iv['scene']['compositor_nodes']['anim']['fcurves']
    except (KeyError, TypeError):
        return 'constant'
    if isinstance(fcs, list) and any(isinstance(fc, dict) and fc.get('path') == FAC_PATH for fc in fcs):
        return 'keyed'
    return 'constant'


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
    types = cn.get('types') if isinstance(cn, dict) else None
    if not isinstance(types, list) or not all(isinstance(t, str) for t in types) \
            or sorted(types) != sorted(COMP_TYPES):
        fails.append('clear-copy exclusion: compositor node types %r != %r' % (types, COMP_TYPES))
    if clear_shape(iv) == 'keyed':
        if fac_intervals(iv) is None:
            fails.append('clear-copy exclusion: Mix Fac F-curve %r with change intervals missing' % FAC_PATH)
    else:
        fails += constant_fac_fails(iv)
    fails += fac_source_fails(cn)
    fails += scene_source_fails(sc, iv)
    return fails


def constant_fac_fails(iv):
    """Constant Fac 0 shape, proven from the bound inventory detail record. [] = copies never picture."""
    sc = iv.get('scene') if isinstance(iv, dict) else None
    cn = sc.get('compositor_nodes') if isinstance(sc, dict) else None
    if not isinstance(cn, dict):
        return []                       # already failed in layer_shape_fails
    fails = []
    if 'anim' not in cn:
        fails.append('clear-copy exclusion: compositor anim not recorded (cannot prove Fac unkeyed)')
    elif cn['anim'] is not None and not (isinstance(cn['anim'], dict) and cn['anim'].get('fcurves') == []
                                         and not cn['anim'].get('drivers') and not cn['anim'].get('nla')):
        fails.append('clear-copy exclusion: compositor anim %r, constant shape needs no F-curves/drivers/NLA'
                     % (cn['anim'],))
    det = cn.get('detail')
    if not isinstance(det, dict) or not isinstance(det.get('nodes'), list) or not isinstance(det.get('links'), list):
        return fails + ['clear-copy exclusion: inventory has no compositor detail record '
                        '(dump_build.py detail: nodes/links); constant Fac shape unproven']
    nodes = det['nodes']
    ntypes = [n.get('type') if isinstance(n, dict) else None for n in nodes]
    if len(nodes) != 4 or not all(isinstance(t, str) for t in ntypes) or sorted(ntypes) != \
            sorted(['CompositorNodeRLayers', 'CompositorNodeRLayers', 'CompositorNodeMixRGB',
                    'CompositorNodeComposite']):
        fails.append('clear-copy exclusion: compositor nodes %r != exactly 2 Render Layers + Mix + Composite'
                     % (ntypes,))
    names = [n.get('name') if isinstance(n, dict) else None for n in nodes]
    if not all(isinstance(x, str) and x for x in names) or len(set(names)) != len(names):
        fails.append('clear-copy exclusion: compositor node names %r not unique non-empty' % (names,))
    for n in nodes:
        if not isinstance(n, dict):
            fails.append('clear-copy exclusion: compositor node record %r malformed' % (n,)); continue
        if n.get('mute') is not False:
            fails.append('clear-copy exclusion: compositor node %r mute %r, must be False'
                         % (n.get('name'), n.get('mute')))
    mix = [n for n in nodes if isinstance(n, dict) and n.get('type') == 'CompositorNodeMixRGB']
    rls = [n for n in nodes if isinstance(n, dict) and n.get('type') == 'CompositorNodeRLayers']
    comp = [n for n in nodes if isinstance(n, dict) and n.get('type') == 'CompositorNodeComposite']
    if len(mix) == 1:
        m = mix[0]
        if m.get('blend_type') != 'MIX' or m.get('use_alpha') is not False or m.get('use_clamp') is not False:
            fails.append('clear-copy exclusion: Mix blend_type/use_alpha/use_clamp %r/%r/%r, must be MIX/False/False'
                         % (m.get('blend_type'), m.get('use_alpha'), m.get('use_clamp')))
        inp = m.get('inputs')
        if not (isinstance(inp, list) and len(inp) == 3):
            fails.append('clear-copy exclusion: Mix inputs %r != Fac + Image + Image' % (inp,))
        else:
            fac = inp[0]
            if not (isinstance(fac, list) and len(fac) == 4 and fac[0] == 'Fac' and fac[1] == 'VALUE'):
                fails.append('clear-copy exclusion: Mix input 0 %r is not the Fac VALUE socket' % (fac,))
            else:
                if fac[2] is not False:
                    fails.append('clear-copy exclusion: Mix Fac socket is linked (a link ignores the default value)')
                if not _real(fac[3]) or fac[3] != 0:
                    fails.append('clear-copy exclusion: Mix Fac default %r, must be exactly 0 '
                                 '(constant Fac > 0 puts Under the prints in the picture)' % (fac[3],))
            for i in (1, 2):
                s = inp[i]
                if not (isinstance(s, list) and len(s) == 4 and s[0] == 'Image' and s[1] == 'RGBA' and s[2] is True):
                    fails.append('clear-copy exclusion: Mix input %d %r is not a linked Image socket' % (i, s))
    by_layer = {}
    for n in rls:
        if n.get('scene') != sc.get('name'):
            fails.append('clear-copy exclusion: Render Layers node %r reads scene %r, not %r'
                         % (n.get('name'), n.get('scene'), sc.get('name')))
        if n.get('inputs') != []:
            fails.append('clear-copy exclusion: Render Layers node %r inputs %r, must be none'
                         % (n.get('name'), n.get('inputs')))
        outs = n.get('outputs')
        if not (isinstance(outs, list) and outs and outs[0] == ['Image', 'RGBA']):
            fails.append('clear-copy exclusion: Render Layers node %r output 0 is not Image RGBA: %r'
                         % (n.get('name'), outs[:1] if isinstance(outs, list) else outs))
        if n.get('layer') in ('ViewLayer', 'Under the prints') and isinstance(n.get('name'), str):
            by_layer[n['layer']] = n['name']
    if set(by_layer) != {'Under the prints', 'ViewLayer'}:
        fails.append('clear-copy exclusion: Render Layers layers %r != ViewLayer + Under the prints'
                     % ([n.get('layer') for n in rls],))
    if len(mix) == 1 and mix[0].get('outputs') != [['Image', 'RGBA']]:
        fails.append('clear-copy exclusion: Mix outputs %r != one Image RGBA' % (mix[0].get('outputs'),))
    if len(comp) == 1:
        cin = comp[0].get('inputs')
        if not (isinstance(cin, list) and len(cin) == 2
                and cin[0] == ['Image', 'RGBA', True, None]
                and isinstance(cin[1], list) and len(cin[1]) == 4 and cin[1][:3] == ['Alpha', 'VALUE', False]
                and _real(cin[1][3])):
            fails.append('clear-copy exclusion: Composite inputs %r != linked Image + unlinked Alpha' % (cin,))
    if len(mix) == 1 and len(comp) == 1 and len(by_layer) == 2 \
            and isinstance(mix[0].get('name'), str) and isinstance(comp[0].get('name'), str):
        want = {(by_layer['ViewLayer'], 0, mix[0]['name'], 1),
                (by_layer['Under the prints'], 0, mix[0]['name'], 2),
                (mix[0]['name'], 0, comp[0]['name'], 0)}
        got = set()
        for l in det['links']:
            if isinstance(l, list) and len(l) == 4 and isinstance(l[0], str) and isinstance(l[2], str) \
                    and isinstance(l[1], int) and isinstance(l[3], int) \
                    and not isinstance(l[1], bool) and not isinstance(l[3], bool):
                got.add(tuple(l))
            else:
                fails.append('clear-copy exclusion: compositor link record %r malformed' % (l,))
        if got != want:
            fails.append('clear-copy exclusion: compositor links %r != ViewLayer->Mix Image 1, '
                         'Under the prints->Mix Image 2, Mix->Composite' % (sorted(got, key=repr),))
    rp = sc.get('render_post')
    if rp != {'use_compositing': True, 'use_sequencer': False, 'use_single_layer': False}:
        fails.append('clear-copy exclusion: render_post %r, must be use_compositing True, '
                     'use_sequencer False, use_single_layer False' % (rp,))
    vlc = sc.get('view_layer_collections')
    if not isinstance(vlc, dict):
        fails.append('clear-copy exclusion: view_layer_collections not recorded (cannot prove ViewLayer '
                     'excludes %r)' % CLEAR_COLLECTION)
    else:
        for layer, want_excl in (('ViewLayer', {'Scene Collection/' + CLEAR_COLLECTION}),
                                 ('Under the prints', {'Scene Collection/Printed surfaces'})):
            rows = vlc.get(layer)
            if not isinstance(rows, list) or not all(
                    isinstance(r, list) and len(r) == 3 and isinstance(r[0], str)
                    and isinstance(r[1], bool) and isinstance(r[2], bool) for r in rows):
                fails.append('clear-copy exclusion: view_layer_collections[%r] malformed %r' % (layer, rows))
                continue
            excl = {r[0] for r in rows if r[1]}
            hidden = {r[0] for r in rows if r[2]}
            if excl != want_excl or hidden:
                fails.append('clear-copy exclusion: layer %r excludes %r hides %r, must exclude exactly %r, hide none'
                             % (layer, sorted(excl), sorted(hidden), sorted(want_excl)))
    return fails


def _real(v):
    """Finite real number, fail-closed: bool, None, NaN and inf are not (NaN slips through every < / > test)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def scene_source_fails(sc, iv):
    """S1, S5-S8 of the source enumeration: nothing outside the compositor tree may change Fac, layer use or
    compositor state on any frame. [] = covered. (REV-U2-DUMP-ACCEPT-3)"""
    fails = []
    an = sc.get('anim', 'MISSING')
    if an == 'MISSING' or not (an is None or isinstance(an, dict)):
        fails.append('clear-copy exclusion: scene.anim %r not recorded as null/dict (cannot prove no scene animation)'
                     % (an,))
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
    if isinstance(cn, dict) and cn.get('groups') != []:
        fails.append('clear-copy exclusion: compositor node groups %r, must be recorded empty'
                     % (cn.get('groups'),))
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


def unreadable_fails(h, d, label, frames, allow_unreadable):
    """Judge header 'unreadable' against ch.f32 itself; non-empty needs the exact named waiver count."""
    u = h.get('unreadable', 'MISSING')
    if not isinstance(u, dict):
        return ['unreadable missing or not a dict: %r (cannot judge channel NaNs)' % (u,)]
    fails = []
    if u and allow_unreadable is None:
        fails.append('unreadable channels %r need a named waiver (--allow-unreadable %d)' % (sorted(u), len(u)))
    if allow_unreadable is not None and len(u) != allow_unreadable:
        fails.append('unreadable count %d != allowed %d' % (len(u), allow_unreadable))
    chans = h.get('channels')
    if not isinstance(chans, list) or not all(isinstance(c, str) for c in chans) or len(set(chans)) != len(chans):
        return fails + ['header channels missing, non-string or duplicated; cannot judge unreadable']
    shp = (h.get('shapes') or {}).get('ch.f32')
    if shp != [frames, len(chans)]:
        return fails + ['ch.f32 shape %r != [%d, %d channels]; cannot judge unreadable' % (shp, frames, len(chans))]
    p = os.path.join(d, label + '.ch.f32')
    try:
        a = array.array('f')
        with open(p, 'rb') as fh:
            a.frombytes(fh.read())
    except Exception as e:
        return fails + ['ch.f32 unreadable for unreadable judging: %s' % e]
    if len(a) != frames * len(chans):
        return fails + ['ch.f32 holds %d values, shape says %d' % (len(a), frames * len(chans))]
    declared = {}                       # channel index -> first NaN frame
    for name, err in sorted(u.items()):
        if name not in chans:
            fails.append('unreadable channel %r not in header channels' % name); continue
        m = re.fullmatch(r"KeyError@f(\d+): '(.+)'", err) if isinstance(err, str) else None
        if not m or m.group(2) != name.rsplit('|', 1)[0]:
            fails.append('unreadable %r error %r is not KeyError@f<N> for its own object' % (name, err)); continue
        f0 = int(m.group(1))
        if not (1 < f0 <= frames):
            fails.append('unreadable %r first bad frame %d outside 2..%d' % (name, f0, frames)); continue
        declared[chans.index(name)] = f0
    bad = []
    nk = len(chans)
    for idx, v in enumerate(a):
        if v == v and abs(v) != math.inf:
            continue
        f, c = idx // nk + 1, idx % nk
        if v == v or c not in declared or f < declared[c]:
            bad.append((chans[c], f, 'inf' if v == v else 'NaN'))
    if bad:
        fails.append('ch.f32 has %d undeclared non-finite values, first %r' % (len(bad), bad[:5]))
    for c, f0 in declared.items():
        finite_after = [f for f in range(f0, frames + 1) if a[(f - 1) * nk + c] == a[(f - 1) * nk + c]]
        if finite_after:
            fails.append('unreadable channel %r is finite again at frames %r (declared unreadable from f%d)'
                         % (chans[c], finite_after[:5], f0))
    return fails


def write_acceptance(d, label, iv, fails, unreadable=None):
    """Record the dump's boundary: Fac change intervals are OUT-OF-DUMP frames, never a pass for those frames."""
    shape = clear_shape(iv) if iv is not None else None
    ivs = fac_intervals(iv) if iv is not None else None
    if shape == 'constant':
        rec = dict(label=label, verdict='PASS' if not fails else 'FAIL', fails=fails, shape='constant-fac-0',
                   covered_layer='ViewLayer', uncovered_layer=None,
                   out_of_dump_fac_change_intervals=[], out_of_dump_frames=0,
                   unreadable=unreadable or {},
                   unproven=UNPROVEN_CONSTANT, verify_job=None,
                   boundary=('Mix Fac constant 0 (unlinked, unkeyed) with Image 1 = ViewLayer and ViewLayer '
                             'excluding the Dissolve collection: the Clear copies never reach the picture on any '
                             'frame; the evaluated dump covers the whole picture'))
    else:
        rec = dict(label=label, verdict='PASS' if not fails else 'FAIL', fails=fails, shape='keyed-fac',
                   covered_layer='ViewLayer',
                   uncovered_layer='Under the prints',
                   out_of_dump_fac_change_intervals=ivs,
                   out_of_dump_frames=sum(b - a + 1 for a, b in ivs) if ivs else None,
                   unreadable=unreadable or {},
                   unproven=UNPROVEN, verify_job=VERIFY_JOB,
                   boundary=('evaluated dump covers the ViewLayer depsgraph only; on these Fac change intervals the '
                             'composited picture also includes Under the prints (297 Clear copies); compared against '
                             'the measured fade curve in U2-COMPARE, not by this dump'))
    p = os.path.join(d, label + '-acceptance.json')
    json.dump(rec, open(p + '.tmp', 'w'), indent=1)
    os.replace(p + '.tmp', p)
    return rec


def check(d, label, frames, sha, inv=None, exclude_clear=None, allow_unreadable=None):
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
    fails += unreadable_fails(h, d, label, frames, allow_unreadable)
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
                     'compositor_nodes': {'types': list(COMP_TYPES), 'groups': [], 'anim': {'fcurves': [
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
        # Constant-Fac shape (U4-DUMP-ACCEPT): proven from the inventory detail record, exact shape only
        def const_inv(mut=None):
            ivobj = clear_inv(custom_props={'background': 'True', 'lesson': '4'})
            sc = ivobj['scene']; sc['name'] = 'Scene'
            cn = sc['compositor_nodes']
            cn['anim'] = {'action': 'Compositing NodetreeAction', 'fcurves': []}
            def node(name, typ, **kw):
                r = {'name': name, 'type': typ, 'mute': False, 'blend_type': None, 'use_alpha': None,
                     'use_clamp': None, 'layer': None, 'scene': None, 'inputs': [], 'outputs': [['Image', 'RGBA']]}
                r.update(kw); return r
            cn['detail'] = {'nodes': [
                node('Render Layers', 'CompositorNodeRLayers', layer='ViewLayer', scene='Scene'),
                node('Render Layers.001', 'CompositorNodeRLayers', layer='Under the prints', scene='Scene'),
                node('Mix', 'CompositorNodeMixRGB', blend_type='MIX', use_alpha=False, use_clamp=False,
                     inputs=[['Fac', 'VALUE', False, 0.0], ['Image', 'RGBA', True, None],
                             ['Image', 'RGBA', True, None]]),
                node('Composite', 'CompositorNodeComposite', use_alpha=True,
                     inputs=[['Image', 'RGBA', True, None], ['Alpha', 'VALUE', False, 1.0]], outputs=[])],
                'links': [['Render Layers', 0, 'Mix', 1], ['Render Layers.001', 0, 'Mix', 2],
                          ['Mix', 0, 'Composite', 0]]}
            sc['render_post'] = {'use_compositing': True, 'use_sequencer': False, 'use_single_layer': False}
            sc['view_layer_collections'] = {
                'ViewLayer': [['Scene Collection', False, False],
                              ['Scene Collection/' + CLEAR_COLLECTION, True, False]],
                'Under the prints': [['Scene Collection', False, False],
                                     ['Scene Collection/Printed surfaces', True, False]]}
            if mut:
                mut(ivobj, sc, cn)
            return ivobj
        f = clear_check(C1, 1, const_inv())
        res.append(('constant Fac 0 Clear copy excluded passes', not f, f))
        def cmut(fn):
            return const_inv(fn)
        const_bads = [
            ('constant Fac default 0.5', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2]['inputs'][0].__setitem__(3, 0.5))),
            ('constant Fac default NaN', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2]['inputs'][0].__setitem__(3, float('nan')))),
            ('constant Fac default bool False', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2]['inputs'][0].__setitem__(3, False))),
            ('constant Fac socket linked', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2]['inputs'][0].__setitem__(2, True))),
            ('constant Fac keyed (curve beside constant props)',
             cmut(lambda iv, sc, cn: cn['anim'].__setitem__('fcurves', [
                 {'path': FAC_PATH, 'intervals': [[50, 59]], 'vmax': 0.9, 'vmin': 0.0, 'v_first': 0.0,
                  'v_last': 0.0, 'mods': []}]))),
            ('constant shape with dissolves props (shape mismatch)',
             cmut(lambda iv, sc, cn: iv['objects'][1].__setitem__('custom_props',
                                                                 {'dissolves': 'x', 'background': 'True'}))),
            ('keyed shape with lesson props (shape mismatch)',
             clear_inv(custom_props={'background': 'True', 'lesson': '4'})),
            ('constant Mix muted', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2].__setitem__('mute', True))),
            ('constant Image 1/2 wiring swapped',
             cmut(lambda iv, sc, cn: cn['detail'].__setitem__('links', [
                 ['Render Layers', 0, 'Mix', 2], ['Render Layers.001', 0, 'Mix', 1],
                 ['Mix', 0, 'Composite', 0]]))),
            ('constant extra compositor node',
             cmut(lambda iv, sc, cn: cn['detail']['nodes'].append(dict(cn['detail']['nodes'][0], name='RL2')))),
            ('constant detail record missing', cmut(lambda iv, sc, cn: cn.pop('detail'))),
            ('constant use_compositing off',
             cmut(lambda iv, sc, cn: sc['render_post'].__setitem__('use_compositing', False))),
            ('constant use_single_layer on',
             cmut(lambda iv, sc, cn: sc['render_post'].__setitem__('use_single_layer', True))),
            ('constant ViewLayer does not exclude Dissolve',
             cmut(lambda iv, sc, cn: sc['view_layer_collections'].__setitem__(
                 'ViewLayer', [['Scene Collection', False, False]]))),
            ('constant RLayers reads another scene',
             cmut(lambda iv, sc, cn: cn['detail']['nodes'][0].__setitem__('scene', 'Other'))),
            ('constant tree driver', cmut(lambda iv, sc, cn: cn['anim'].__setitem__(
                'drivers', [{'path': FAC_PATH, 'idx': 0, 'type': 'SCRIPTED', 'expr': '0.5', 'vars': []}]))),
            ('constant scene anim keys Fac', cmut(lambda iv, sc, cn: sc.__setitem__(
                'anim', {'drivers': [{'path': 'node_tree.nodes["Mix"].inputs[0].default_value', 'idx': 0,
                                      'type': 'SCRIPTED', 'expr': '0.5', 'vars': []}]}))),
            ('constant node name unhashable', cmut(lambda iv, sc, cn: cn['detail']['nodes'][2].__setitem__('name', []))),
            ('constant node type missing', cmut(lambda iv, sc, cn: cn['detail']['nodes'][0].pop('type'))),
            ('constant RLayers layer wrong', cmut(lambda iv, sc, cn: cn['detail']['nodes'][0].__setitem__('layer', 'FOO'))),
            ('constant groups not recorded', cmut(lambda iv, sc, cn: cn.pop('groups'))),
            ('constant copy visible not recorded',
             cmut(lambda iv, sc, cn: iv['objects'][1].pop('visible'))),
            ('constant duplicate inventory object',
             cmut(lambda iv, sc, cn: iv['objects'].append(dict(iv['objects'][1])))),
        ]
        for name, ivobj in const_bads:
            f = clear_check(C1, 1, ivobj)
            res.append(('known-bad fails: ' + name, bool(f), f[:1]))
        rec_c = write_acceptance(tmp, 'bad', const_inv(), [], unreadable={'X|y': "KeyError@f9: 'X'"})
        res.append(('constant acceptance JSON: no out-of-dump frames, unreadable named',
                    rec_c['shape'] == 'constant-fac-0' and rec_c['out_of_dump_frames'] == 0
                    and rec_c['uncovered_layer'] is None and len(rec_c['unreadable']) == 1, rec_c['shape']))
        # Unreadable channels: judged against ch.f32, exact named waiver count only
        chname = h0['channels'][0]; chkey = chname.rsplit('|', 1)[0]
        def unread_check(unread, allow, patch_ch=None):
            h = dict(h0); h['unreadable'] = unread
            json.dump(h, open(os.path.join(tmp, 'bad.json'), 'w'))
            os.unlink(os.path.join(tmp, 'bad.ch.f32'))
            if patch_ch is None:
                os.symlink(os.path.join(D, 'fix1.ch.f32'), os.path.join(tmp, 'bad.ch.f32'))
            else:
                a = array.array('f')
                with open(os.path.join(D, 'fix1.ch.f32'), 'rb') as fh:
                    a.frombytes(fh.read())
                patch_ch(a)
                with open(os.path.join(tmp, 'bad.ch.f32'), 'wb') as fh:
                    fh.write(a.tobytes())
            return check(tmp, 'bad', 1356, SHA, None, allow_unreadable=allow)
        nk0 = len(h0['channels'])
        def nan_tail(a, f0=1000, c=0):
            for f in range(f0, 1357):
                a[(f - 1) * nk0 + c] = float('nan')
        good_u = {chname: "KeyError@f1000: '%s'" % chkey}
        f = unread_check(good_u, 1, nan_tail)
        res.append(('unreadable channel with exact waiver passes', not f, f))
        unread_bads = [
            ('unreadable without waiver', (good_u, None, nan_tail)),
            ('unreadable waiver count mismatch', (good_u, 2, nan_tail)),
            ('unreadable but values finite after frame', (good_u, 1, None)),
            ('unreadable NaN before declared frame',
             (good_u, 1, lambda a: (nan_tail(a), a.__setitem__((500 - 1) * nk0, float('nan'))))),
            ('undeclared NaN channel', ({}, None, nan_tail)),
            ('undeclared inf channel', ({}, None, lambda a: a.__setitem__(0, float('inf')))),
            ('unreadable error for wrong object', ({chname: "KeyError@f1000: 'Other'"}, 1, nan_tail)),
            ('unreadable channel not in header', ({'Nope|x': "KeyError@f1000: 'Nope'"}, 1, nan_tail)),
            ('unreadable missing from header', (None, None, None)),
        ]
        for name, args in unread_bads:
            if name == 'unreadable missing from header':
                h = dict(h0); h.pop('unreadable', None)
                json.dump(h, open(os.path.join(tmp, 'bad.json'), 'w'))
                os.unlink(os.path.join(tmp, 'bad.ch.f32'))
                os.symlink(os.path.join(D, 'fix1.ch.f32'), os.path.join(tmp, 'bad.ch.f32'))
                f = check(tmp, 'bad', 1356, SHA)
            else:
                f = unread_check(*args)
            res.append(('known-bad fails: ' + name, bool(f), f[:1]))
        os.unlink(os.path.join(tmp, 'bad.ch.f32'))
        os.symlink(os.path.join(D, 'fix1.ch.f32'), os.path.join(tmp, 'bad.ch.f32'))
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
    allow_u = int(a[a.index('--allow-unreadable') + 1]) if '--allow-unreadable' in a else None
    f = check(d, label, frames, sha, inv, exclude_clear=excl, allow_unreadable=allow_u)
    for x in f:
        print('FAIL', x)
    if excl is not None:
        ivj = None
        try:
            ivj = json.load(open(inv)) if inv else None
        except Exception:
            pass
        try:
            unread = json.load(open(os.path.join(d, label + '.json'))).get('unreadable')
        except Exception:
            unread = None
        rec = write_acceptance(d, label, ivj, f, unreadable=unread)
        print('BOUNDARY %s: uncovered layer %r on Fac change intervals %s (%s frames), unreadable %d -> %s-acceptance.json'
              % (rec['shape'], rec['uncovered_layer'], rec['out_of_dump_fac_change_intervals'],
                 rec['out_of_dump_frames'], len(rec['unreadable']), label))
    print('CHECK_DUMP', label, 'PASS' if not f else 'FAIL (%d)' % len(f))
    sys.exit(0 if not f else 1)
