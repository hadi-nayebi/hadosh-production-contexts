"""U2-SPEC: extract the layered Unit 2 spec (unit2-build/spec/*.json) from data already dumped.
Pure Python, no Blender. Read-only on every input. Same layer shape as unit1-build/spec
(kit/build_unit.py consumes it; Unit-2 builder differences are listed in intended-differences.json).

Inputs
  unit2-build/dump/dump-FIX1.json   INV-U2-DUMP inventory dump (objects, collections, materials, scene)
  unit2-build/dump/fix1.json + fix1.{mw,col,pres}.f32/u8  evaluated state, every frame 1-2748
  unit2-build/dump/keys-FIX1.json   every F-curve key unrounded (unit1-fix2/read_keys.py on the .blend)
  Picture-02-FIX1.blend             SDNA parse here for exact loc/rot/scale/delta/parentinv (no Blender)
  unit2-build/spec/sets.json        RD-SET-U2 decision (left untouched: check_set_link.py contract)
  unit2-build/spec/compare-intended-fac.json  18 compositor Mix Fac intervals (U2-DUMP-ACCEPT-2)
  unit2-build/proof/u2-audio-kit.json         U2-AUDIO kit mix proof
  unit2-inventory/INVENTORY-DRAFT.md + pacing/PACING.md  spec direction (deletions, P1 retime, label sizes)

Applied here (intended differences, as data in spec/intended-differences.json):
  Clear plate copies + 'Under the prints' layer + compositor deleted; flat (dead) colour alpha
  channels -> static; per-frame baked transform runs -> sparse Bezier keys (kit/sparse_keys
  decimate_baked, proof tol 1e-5); P1 number-row retime -24 f; presence = FIX1 hide_render chain
  AND evaluated world scale > 1e-3 (shrink+hide exits, grow entrances; u2-hide-render.json).
Fades (U2-DISSOLVE, from spec/fades18.json, reviewed right way): exactly ONE real fade --
  walnut cover roll, 29 parts, enter f1453-1468, one kit/fades.py event (sz_fade on the
  'B016 | Walnut cover' control, handle fitted to the measured original colour[3] alpha ramp,
  not the compositor smoothstep); the other 17 Fac intervals get no GEN fade (16 stale
  dissolve leftovers v1 replaced with grow/shrink, 1 no visible change).
Camera (U2-CAM-RIG, unit2-build/fit_cam_rig.py): Bezier dolly-track rails + aim remap driver
  + Damped Track replacing the decimated keyed camera (proof check_cam_rig.py vs dump).
Flights (U2-FLIGHT-APEX + -2 + -3, unit2-build/flight_apex.py): the 7
  flights that missed the 80 px apex re-authored per asset (origin lowered to
  the low page-block height and out of the front page edge so the whole
  element stays in frame, same landing/bounces, smallest gravity rising
  >=80 px, grow 0.03->1.0 at the apex; U2-12 companion plaque rigid:
  owner arc + rest_offset x grow).
Not guessed here: label-size geometry.
Writes spec/{render,assets,layout,anim,look,camera,sound,u2-hide-render,fades,
  intended-differences,INDEX}.json and proof/stale-key-audit.json.
"""
import json, os, sys, hashlib, math, struct, subprocess, re, collections
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402
import spec_eval as E  # noqa: E402
import fades as FD  # noqa: E402  (kit/fades.py: one-view-layer fade events, schema sz-fades/1)
import blend_census  # noqa: E402  (workshop-set census: static_set means IN that library)
import check_expect as X  # noqa: E402  (COMP_TOL + label-rescale bounds: one tolerance, gate and extract)
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import flight_apex as FA  # noqa: E402  (U2-FLIGHT-APEX re-authored arcs)
import fit_cam_rig as CR  # noqa: E402  (U2-CAM-RIG curved dolly rails + Damped Track)

P = lambda *a: os.path.join(ROOT, *a)
OUT = P('unit2-build', 'spec')
F0, F1 = 1, 2748
REF = 'unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend'
SET_COLLS = {'00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
             '03  •  Brush jar', '05  •  Terminal & keyboard', '10  •  B008   /   Ceramic tray'}
SIGN = 'B007 | LANGUAGE MODELS'
P1_UNSHIFTED_OBJECTS = ['B009 | Traced baseline']   # EMPTY root, present f1-1511 both dumps, never shifts
P1_SHIFTED_OBJECTS = ['Line | Datum', 'Line | Datum.001',
                      'Registration | 2', 'Registration | 4', 'Registration | 8']
P1_OBJECTS = P1_UNSHIFTED_OBJECTS + P1_SHIFTED_OBJECTS
P1_SHIFT = -24
P1_BUILD = (39, 67)   # pacing P1 build window in FIX1 frames; retimed to f15-43, exits stay f1511/1512


def load(rel):
    return json.load(open(P(rel)))


def sha(rel):
    return hashlib.sha256(open(P(rel), 'rb').read()).hexdigest()[:16]


def sdna_objects():
    """Exact stored object transforms from the .blend SDNA (read_keys.py pattern, no Blender)."""
    p = subprocess.Popen(['zstd', '-dc', P(REF)], stdout=subprocess.PIPE, bufsize=1 << 20)
    f = p.stdout

    def rd(n):
        b = f.read(n)
        while len(b) < n:
            c = f.read(n - len(b))
            if not c:
                break
            b += c
        return b
    assert rd(12)[7:9] == b'-v'
    blocks = []
    while True:
        bh = rd(24)
        if len(bh) < 24:
            break
        code = bh[:4].decode('latin1').rstrip('\0')
        size = struct.unpack('<I', bh[4:8])[0]
        addr = int.from_bytes(bh[8:16], 'little')
        blocks.append((code, addr, rd(size)))
        if code == 'ENDB':
            break
    p.wait()
    dna = next(b for c, a, b in blocks if c == 'DNA1')
    o = [4]

    def u32():
        v = struct.unpack('<I', dna[o[0]:o[0] + 4])[0]
        o[0] += 4
        return v

    def strs(n):
        out = []
        for _ in range(n):
            e = dna.index(b'\0', o[0])
            out.append(dna[o[0]:e].decode())
            o[0] = e + 1
        o[0] = (o[0] + 3) & ~3
        return out
    o[0] += 4
    names = strs(u32())
    o[0] += 4
    types = strs(u32())
    o[0] += 4
    tlens = [struct.unpack('<H', dna[o[0] + 2 * i:o[0] + 2 * i + 2])[0] for i in range(len(types))]
    o[0] += 2 * len(types)
    o[0] = (o[0] + 3) & ~3
    o[0] += 4
    structs = []
    for _ in range(u32()):
        ti, fc = struct.unpack('<HH', dna[o[0]:o[0] + 4])
        o[0] += 4
        fl = []
        for _ in range(fc):
            ft, fn = struct.unpack('<HH', dna[o[0]:o[0] + 4])
            o[0] += 4
            fl.append((types[ft], names[fn]))
        structs.append((types[ti], fl))
    sidx = {s[0]: i for i, s in enumerate(structs)}

    def fsize(t, nm):
        cnt = 1
        for x in re.findall(r'\[(\d+)\]', nm):
            cnt *= int(x)
        return (8 if nm.startswith('*') or nm.startswith('(*') else tlens[types.index(t)]) * cnt

    def off(sn):
        d, a = {}, 0
        for t, nm in structs[sidx[sn]][1]:
            d[re.sub(r'\[.*', '', nm).lstrip('*').replace('(', '').replace(')', '')] = a
            a += fsize(t, nm)
        return d
    OB, ID = off('Object'), off('ID')
    bymem = {a: b for c, a, b in blocks}

    def idname(b):
        return b[ID['name'] + 2:ID['name'] + 66].split(b'\0')[0].decode('utf8', 'replace')

    def ptr(b, k):
        return int.from_bytes(b[OB[k]:OB[k] + 8], 'little')

    def fl(b, k, n):
        return list(struct.unpack('<%df' % n, b[OB[k]:OB[k] + 4 * n]))
    out = {}
    for c, a, b in blocks:
        if c != 'OB':
            continue
        par, dup = ptr(b, 'parent'), ptr(b, 'dup_group')
        out[idname(b)] = dict(
            loc=fl(b, 'loc', 3), dloc=fl(b, 'dloc', 3), rot=fl(b, 'rot', 3), drot=fl(b, 'drot', 3),
            scale=fl(b, 'size', 3), dscale=fl(b, 'dscale', 3), color=fl(b, 'col', 4),
            mpi=[fl(b, 'parentinv', 16)[i * 4:(i + 1) * 4] for i in range(4)],
            parent=idname(bymem[par]) if par and par in bymem else None,
            instance_collection=idname(bymem[dup]) if dup and dup in bymem else None)
    return out


def declare_label_rescale(layout, assets, anim, census_rows):
    """Declare layout label_rescale exactly where the placement gate
    accepts it (U2-BUILDER-LABEL-PLACE-2, REV-U2-BUILDER-LABEL-PLACE).

    census_rows is the ASSETS library census (u2_props.blend
    object_parents), so only an assets-group FONT can derive its
    factor from it: a static_set/dictionary/desk-words/builder FONT
    is sourced from another library (or built), and a factor taken
    from this census would be refused or checked against the wrong
    library. Scale must be unkeyed in anim channels+static (the
    builder writes keyed scale absolute; library rest scale never
    reaches the shot) -- so this runs once anim is known, never at
    layout time. Any stale declaration outside that scope is pruned,
    so a spec rerun never re-adds a declaration
    check_expect.placement_problems refuses. Declared only when the
    census size differs from layout scale by more than COMP_TOL
    (the gate's scale tolerance): at or under it no declaration is
    needed and none is written. A non-uniform ratio, a non-positive
    scale, or a factor outside FONT_LABEL_RESCALE_BOUNDS fails here
    by name instead of declaring what the gate refuses.
    census_rows None (library absent, spec extracted before
    U2-ASSETS): prune all, declare none; the placement gate then
    fails by name once the rescaled library exists until this
    extraction is rerun -- never a pass. Returns {name: factor}."""
    keyed = {c.get('owner') for c in (anim or {}).get('channels') or []
             if isinstance(c, dict) and c.get('owner_kind') == 'OBJECT'
             and c.get('path') == 'scale'}
    keyed |= {c.get('owner') for c in (anim or {}).get('static') or []
              if isinstance(c, dict) and c.get('owner_kind') == 'OBJECT'
              and c.get('path') == 'scale'}
    cen = {r['name']: r for r in census_rows or []
           if isinstance(r, dict) and isinstance(r.get('name'), str)}
    groups = (assets or {}).get('groups') or {}
    declared = {}
    for n, o in (layout or {}).get('objects', {}).items():
        o.pop('label_rescale', None)
        if o.get('type') != 'FONT' or o.get('group') not in groups \
                or n in keyed or n not in cen:
            continue
        size, scale = cen[n].get('size'), o.get('scale')
        assert isinstance(size, list) and len(size) == 3 \
            and isinstance(scale, list) and len(scale) == 3 \
            and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in size + scale), \
            ('label rescale census/layout scale malformed', n, size, scale)
        if max(abs(a - b) for a, b in zip(size, scale)) <= X.COMP_TOL:
            continue
        assert all(v > 0 for v in size + scale), \
            ('label rescale non-positive census/layout scale', n, size, scale)
        ratios = [a / b for a, b in zip(size, scale)]
        assert max(ratios) - min(ratios) < 1e-9, (n, ratios)
        factor = sum(ratios) / 3
        lo, hi = X.FONT_LABEL_RESCALE_BOUNDS
        assert lo <= factor <= hi, \
            ('label rescale factor outside declared bounds', n, factor,
             X.FONT_LABEL_RESCALE_BOUNDS)
        o['label_rescale'] = declared[n] = factor
    return declared


def main():
    inv = load('unit2-build/dump/dump-FIX1.json')
    keys = load('unit2-build/dump/keys-FIX1.json')
    fac = load('unit2-build/spec/compare-intended-fac.json')
    exact = sdna_objects()
    objs = {o['name']: o for o in inv['objects']}
    assert set(exact) == set(objs), (len(exact), len(objs))
    for n, o in objs.items():  # SDNA parse proven against the Blender dump
        e = exact[n]
        assert all(abs(a - b) < 1e-6 for a, b in zip(e['loc'], o['loc'])), n
        assert all(abs(a - b) < 1e-6 for a, b in zip(e['scale'], o['scale'])), n
        assert e['parent'] == o['parent'], (n, e['parent'], o['parent'])
    delta = [n for n, e in exact.items()
             if any(abs(x) > 0 for x in e['dloc'] + e['drot']) or any(abs(x - 1) > 0 for x in e['dscale'])]

    # ---------------- owners + groups
    owner = {}
    for o in inv['objects']:
        if o['anim']:
            owner[o['anim']['action']] = ('OBJECT', o['name'], None)
        dd = o['data'] or {}
        if dd.get('anim'):
            owner[dd['anim']['action']] = ('DATA', o['name'], dd.get('name'))
        sk = dd.get('shape_keys')
        if sk and sk.get('anim'):
            owner[sk['anim']['action']] = ('SHAPE_KEY', o['name'], dd.get('name'))
    for n, m in inv['materials'].items():
        if m['nodes']['anim']:
            owner[m['nodes']['anim']['action']] = ('MATERIAL', n, None)
    owner[inv['scene']['compositor_nodes']['anim']['action']] = ('COMPOSITOR', 'scene', None)
    assert set(owner) == set(keys['actions']), 'action owners incomplete'


    # ---------------- presence first (grouping deletes Unit 1 leftovers by it)
    ev = load('unit2-build/dump/fix1.json')
    kidx = {n: i for i, n in enumerate(ev['keys'])}
    pres = np.memmap(P('unit2-build/dump/fix1.pres.u8'), dtype=np.uint8, mode='r').reshape(F1, -1)
    mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 12)
    VIS, PRES = {}, {}
    for n in objs:
        if n.startswith('Clear plate | '):
            continue
        i = kidx[n]
        p = np.asarray(pres[:, i]) == 1
        m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
        wscale = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        PRES[n] = p
        VIS[n] = p & (wscale > 1e-3)
    # static_set means the object is IN kit/workshop_set.blend, the library
    # GEN links whole -- collection name alone is not proof: FIX1's
    # '05 Terminal' collection also holds Unit 1 props the set library
    # never carried ('B006 | next step' + Echo forks, always hidden;
    # 'B001 | LLM' / 'B007 | Google' CRT text, always visible). GEN died
    # in L4b_hide on the B006 hide carrier x0 (U2-BUILDER-HIDE-CARRIER,
    # Dec 25 2026 08:48); the visible pair would have failed composition
    # verify. Never-visible set-collection objects absent from the census
    # are Unit 1 leftovers (deleted, like 06/07/08); visible ones are
    # carried as a u2_props group (Unit 1 precedent: unit_local:B001_llm
    # static group in u1_props, GEN locked).
    SET_CENSUS = set(blend_census.census(P('kit/workshop_set.blend'))['objects'])
    LEFTOVER = {n for n, v in VIS.items() if not v.any()
                and (objs[n]['collections'][0][0][:2] in ('06', '07', '08')
                     or (objs[n]['collections'][0][0] in SET_COLLS
                         and n not in SET_CENSUS))}

    def group(n):
        o = objs[n]
        coll = o['collections'][0][0]
        if n.startswith('Clear plate | '):
            return 'deleted:clear-plate'
        if n in LEFTOVER:
            return 'deleted:unit1-leftover'
        if o['type'] == 'CAMERA':
            return 'unit_camera'
        if coll in SET_COLLS and n in SET_CENSUS:
            return 'static_set'
        if coll == '04  •  B001–02   /   English dictionary':
            return 'rigged_assets:dictionary'
        return 'u2_props:' + coll
    groups = collections.defaultdict(list)
    for n in objs:
        groups[group(n)].append(n)
    kept = [n for n in objs if not group(n).startswith('deleted')]
    assert not [n for n in kept if objs[n]['parent'] and group(objs[n]['parent']).startswith('deleted')]

    # ---------------- layer 0: render (one view layer; compositor deleted)
    sc = inv['scene']
    # scene_props: kit/build_unit.py L0_render dereferences r['scene_props'] and sets
    # each on the GEN scene (Unit 1 precedent: lead_frames + fixes_dec24). Values come
    # from the dump's scene custom_props (stored as strings; digit strings are the
    # int props Blender held). Declared names only: 'cycles' in the dump is a bpy
    # id-prop pointer string, 'Edit status' is stale v1 metadata -- neither is a
    # scene prop GEN carries. Missing declared prop fails here, never in Blender.
    scene_props = {}
    for k in ('lead_frames', 'unit', 'preceding frames', 'fixes_dec24'):
        v = sc['custom_props'][k]
        scene_props[k] = int(v) if isinstance(v, str) and v.lstrip('-').isdigit() else v
    render = dict(layer=0, preset='kit/render_preset.PRESET (Cycles, 3 samples, filter 1.5 Blackman-Harris)',
                  name=sc['name'], frame_start=F0, frame_end=F1, fps=sc['fps'],
                  resolution=sc['res'][:2], percent=sc['res'][2], view_transform=sc['view_transform'],
                  look=sc['look'], exposure=sc['exposure'], gamma=sc['gamma'],
                  film_transparent=sc['film_transparent'], motion_blur=sc['motion_blur'],
                  compositor=False, view_layers=['ViewLayer'],
                  fix1_view_layers=sc['view_layers'], fix1_compositor=sc['compositor'],
                  camera=sc['camera'],
                  world=dict(name=inv['world']['name'], color=inv['world']['color'],
                             use_nodes=inv['world']['use_nodes']),
                  markers=[[m[0], m[1]] for m in sc['markers']], fix1_cycles=sc['cycles'],
                  scene_props=scene_props,
                  intended='U2-DELETE-CLEAR: second view layer + compositor Mix deleted; '
                           'its 18 Fac intervals are classified in spec/fades18.json; '
                           'the one real fade is spec/fades.json (U2-DISSOLVE)')

    # ---------------- layer 2: assets (groups; extraction itself is U2-ASSETS)
    assets = dict(layer=2, library='unit2-build/assets/u2_props.blend',
                  how='extracted once from FIX1 in the U2-ASSETS session (geometry, modifiers, materials, '
                      'rest transforms; no actions, no Clear plates); linked, never appended',
                  groups={}, procedural=[],
                  desk_words=dict(job='U2-ASSETS', decision='omit', library='kit/assets/desk_words.blend',
                                  how='not linked in Unit 2: FIX1/shipped never show desk words '
                                      '(evaluated visible 0 frames, world scale ~1e-4 leftover; '
                                      'proof/desk-words-projection.json); linking at rest would add '
                                      'picture FIX1 does not have', words={}),
                  dictionary=dict(job='U2-ASSETS', library='kit/assets/dictionary.blend',
                                  how='rigged asset, closed at rest in Unit 2; shot keys controls only '
                                      '(SET-LINK.md); members below are the FIX1 copies it replaces',
                                  members=sorted(groups['rigged_assets:dictionary'])))
    animated_owners = {v[1] for v in owner.values() if v[0] == 'OBJECT'}
    for g, names in sorted(groups.items()):
        if g.startswith('u2_props:'):
            assets['groups'][g] = dict(
                collection='U2 | ' + g.split(':', 1)[1].strip(), members=sorted(names),
                animated=sorted(n for n in names if n in animated_owners),
                how='override hierarchy at the group root (local actions on overrides)')
    # U2-BUILDER-DUP-OWNER: the animated collections are parented into each
    # other (Printed surfaces -> 02.xx ancestors), so the builder overrides
    # ONE hierarchy at the asset root collection the extraction creates;
    # per-group overrides duplicate shared ancestors (GEN 08:02 Dec 25 2026).
    assets['animated_root'] = dict(
        collection='U2 | props',
        groups=sorted(g for g, v in assets['groups'].items() if v['animated']),
        how='one override hierarchy at the asset root collection (child collections are the '
            'animated groups); per-group overrides duplicate shared ancestors as second '
            'editable objects (U2-BUILDER-DUP-OWNER, GEN 08:02 Dec 25 2026)')
    assets = {k: assets[k] for k in
              ('layer', 'library', 'how', 'groups', 'animated_root', 'procedural',
               'desk_words', 'dictionary')}

    # ---------------- layer 3: layout (exact stored values; Clear plates omitted)
    layout = dict(layer=3, precision='exact float32 stored values parsed from the .blend SDNA '
                  '(loc/rot/size/delta/parentinv), proven against dump-FIX1 loc/scale/parent for every object',
                  delta_objects=sorted(delta), objects={})
    for n in kept:
        o, e = objs[n], exact[n]
        layout['objects'][n] = dict(
            type=o['type'], group=group(n), collection=o['collections'][0][0],
            parent=o['parent'], parent_type=o['parent_type'], mpi=e['mpi'],
            loc=e['loc'], rot_euler=e['rot'], rot_mode=o['rot_mode'], scale=e['scale'],
            delta=dict(loc=e['dloc'], rot=e['drot'], scale=e['dscale']) if n in delta else None,
            hide_render=o['hide_render'], hide_viewport=o['hide_viewport'], visible=o['visible'],
            color=e['color'], cycles_vis=o['cycles_vis'], holdout=o['holdout'],
            shadow_catcher=o['shadow_catcher'], materials=o['materials'], mat_link=o['mat_link'],
            data=o['data'], modifiers=o['modifiers'], constraints=o['constraints'],
            custom_props=o['custom_props'], instance_collection=e['instance_collection'])
    # U2-LABEL-SIZES label_rescale is declared after anim below
    # (declare_label_rescale): the gate accepts it only on an
    # assets-group FONT with unkeyed scale, and scale keying is not
    # known until the anim layer exists (U2-BUILDER-LABEL-PLACE-2).

    # ---------------- layers 4/5: anim + look; stale-key audit; P1; decimate; dead colour
    anim = dict(layer=4, channels=[], static=[], rigs=[], pending=[])
    look = dict(layer=5, attr_contract='Attribute node type VIEW_LAYER reads the property named "prop"; '
                'material input = library rest value + prop (offset); prop keys = value - rest, rest read '
                'from the linked library material at build time (Unit 1 contract)',
                params=[])
    audit = dict(out_of_range=[], duplicate_frames=[], blink_after_shrink=[], dead_flat=[],
                 hide_channels=0, clear_channels_deleted=0, leftover_channels_deleted=0, compositor_channels=0)
    decimated = []
    for act, fcs in keys['actions'].items():
        kind, oname, dname = owner[act]
        for fc in fcs:
            kk = [dict(co=[S.f32(k['co'][0]), S.f32(k['co'][1])], hl=[S.f32(x) for x in k['hl']],
                       hr=[S.f32(x) for x in k['hr']], ipo=k['ipo'], h1=k['h1'], h2=k['h2'])
                  for k in fc['keys']]
            frames = [k['co'][0] for k in kk]
            if any(f < F0 or f > F1 for f in frames):
                audit['out_of_range'].append([oname, fc['path'], fc['index'], frames])
            if len(set(frames)) != len(frames):
                audit['duplicate_frames'].append([oname, fc['path'], fc['index'], frames])
            if kind == 'COMPOSITOR':
                audit['compositor_channels'] += 1
                continue  # compositor Fac curve deleted; fades18.json classifies its intervals
            if oname.startswith('Clear plate | '):
                audit['clear_channels_deleted'] += 1
                continue
            if oname in LEFTOVER:
                audit['leftover_channels_deleted'] += 1
                continue
            ch = dict(action=act, owner_kind=kind, owner=oname, data=dname, path=fc['path'],
                      index=fc['index'], extend='CONSTANT', source='FIX1', fix=None, keys=kk)
            if fc['path'] == 'hide_render':
                audit['hide_channels'] += 1
                continue  # presence recomputed in u2-hide-render.json
            if oname in P1_OBJECTS:  # pacing P1: number-row BUILD -24 f only (f39-67 -> f15-43);
                # an exit key here would be shifted too, so refuse: exits stay at FIX1 frames
                assert all(P1_BUILD[0] <= k['co'][0] <= P1_BUILD[1] for k in kk), \
                    ('P1 channel has keys outside the build window; shift starts only', oname, fc['path'], frames)
                for k in kk:
                    k['co'][0] = S.f32(k['co'][0] + P1_SHIFT)
                    k['hl'][0] = S.f32(k['hl'][0] + P1_SHIFT)
                    k['hr'][0] = S.f32(k['hr'][0] + P1_SHIFT)
                ch.update(source='PACING-P1', fix='PACING-P1')
            vals = [k['co'][1] for k in kk]
            if fc['path'] == 'color':  # object colour alpha
                if max(vals) - min(vals) < 1e-6:
                    audit['dead_flat'].append([oname, fc['path'], fc['index'], vals[0]])
                    anim['static'].append(dict(ch, keys=None, value=vals[0], fix='U2-DEAD-COLOUR'))
                else:  # walnut roll: the one real fade, rebuilt by kit/fades.py (spec/fades.json)
                    ch.update(replaced_by='U2-DISSOLVE', fix='U2-DISSOLVE')
                    anim['channels'].append(ch)
                continue
            if kind == 'MATERIAL':
                node = fc['path'].split('"')[1]
                inp = int(fc['path'].split('inputs[')[1].split(']')[0])
                if fc['index'] == 3:
                    # Alpha component: Blender 4.3 Combine Color has no Alpha input
                    # (U2-BUILDER-L5-ALPHA), so a look alpha can never be keyed. It is
                    # dropped ONLY as declared dead: every key and handle flat 1.0
                    # (16 params measured Dec 25 2026), accounted as a static channel
                    # so curve accounting stays exact. A non-flat alpha fails here by
                    # name, at extraction, never silently in the build session.
                    assert all(k['co'][1] == 1.0 and k['hl'][1] == 1.0 and k['hr'][1] == 1.0
                               for k in kk), \
                        ('look alpha is not dead flat 1.0; Combine Color cannot carry '
                         'alpha, decide its construction', oname, node, inp, vals)
                    audit['dead_flat'].append([oname, fc['path'], fc['index'], 1.0])
                    anim['static'].append(dict(ch, keys=None, value=1.0, fix='U2-DEAD-ALPHA'))
                    continue
                ch['prop'] = 'look|%s|%s|%d|%d' % (oname, node, inp, fc['index'])
                look['params'].append(ch)
                continue
            if max(vals) - min(vals) < 1e-9 and len(kk) > 1:
                audit['dead_flat'].append([oname, fc['path'], fc['index'], vals[0]])
                anim['static'].append(dict(ch, keys=None, value=vals[0], fix='U2-DEAD-CHANNEL'))
                continue
            if S.baked_runs(kk):
                lo = max(F0, int(min(frames)) - 2)
                hi = min(F1, int(max(frames)) + 2)
                new, rep = S.decimate_baked(kk, range(lo, hi + 1))
                decimated.append(dict(owner=oname, path=fc['path'], index=fc['index'], **rep))
                ch.update(keys=new, source='U2-SPARSE-BAKED', fix='U2-SPARSE-BAKED')
            anim['channels'].append(ch)
    FA.apply_anim(anim)  # U2-FLIGHT-APEX: re-author the 7 apex-missing flights
    # blink audit: isolated scale key >0.03 between ~0 neighbours (stale-key lesson, Unit 2 v1
    # canoe card scale 1@1108/0@1109); longer returns after an exit are re-entrances, listed apart
    audit['reentrance_after_exit'] = []
    for c in anim['channels']:
        if c['path'] != 'scale':
            continue
        kk = c['keys']
        for j, k in enumerate(kk):
            if k['co'][1] > 0.03 and 0 < j < len(kk) - 1 \
                    and abs(kk[j - 1]['co'][1]) <= 1e-3 and abs(kk[j + 1]['co'][1]) <= 1e-3 \
                    and k['co'][0] - kk[j - 1]['co'][0] <= 2 and kk[j + 1]['co'][0] - k['co'][0] <= 2:
                audit['blink_after_shrink'].append([c['owner'], c['index'], k['co']])
        seen_full, seen_zero = False, None
        for k in kk:
            if k['co'][1] > 0.5:
                if seen_zero is not None:
                    audit['reentrance_after_exit'].append([c['owner'], c['index'], seen_zero, k['co']])
                    seen_zero = None
                seen_full = True
            elif seen_full and abs(k['co'][1]) <= 1e-3:
                seen_zero = k['co'][0]

    # U2-LABEL-SIZES / U2-BUILDER-LABEL-PLACE(-2): extraction rescales
    # 12 FONT labels in u2_props.blend (style B); layout scale stays
    # the FIX1 value, so declare the exact factor (census size /
    # layout scale) per label -- only where the placement gate
    # accepts it (assets group, scale unkeyed in the anim layer
    # above; later steps add no channels, fit_cam_rig only marks
    # camera channels replaced_by). spec_eval.object_basis applies
    # it and check_expect.placement_problems gates it against the
    # census within COMP_TOL -- without the declaration composition
    # expected the pre-rescale scale (GEN 10:12 Dec 25 2026, 6 Ink
    # labels err 0.045-0.082).
    label_rescale = declare_label_rescale(
        layout, assets, anim,
        blend_census.census(P(assets['library']))['object_parents']
        if os.path.exists(P(assets['library'])) else None)

    # ---------------- presence layer (u2-hide-render.json)
    hide = dict(job='U2-SPEC', method='Absent = keyed Constant hide_render (asset_place.add_presence), '
                'never scale ~0. Visible runs = FIX1 hide_render chain present AND evaluated world '
                'scale (max mw column norm) > 1e-3, so shrink exits hide the frame scale reaches 0 '
                'and grow entrances stay hidden until the grow. P1 objects: run STARTS shifted '
                '-24 f with the retimed build, run ends stay at FIX1 frames (visible to f1511, '
                'hidden from f1512; REV-U2-SPEC item 1).',
                builder_call='kit.asset_place.add_presence(obj, runs)  # CONSTANT hide_render keys',
                objects={}, always_visible=[], always_hidden=[], intended_diff_frames={})
    for n in kept:
        p, vis = PRES[n], VIS[n].copy()
        if n in P1_OBJECTS:  # build start moves -24 f, exit end does NOT (REV-U2-SPEC item 1):
            idx = np.flatnonzero(vis)   # shifting the whole run hid the exit 24 f early
            assert len(idx) and idx[-1] - idx[0] + 1 == len(idx), ('P1 presence not one run', n)
            assert idx[-1] + 1 == 1511, ('P1 exit end must stay f1511', n, int(idx[-1]) + 1)
            shifted = np.zeros(F1, bool)   # baseline already visible f1: start clamps at f1
            shifted[max(0, idx[0] + P1_SHIFT):idx[-1] + 1] = True
            vis = shifted
        diff = int(np.count_nonzero(vis != p)) if n not in P1_OBJECTS else None
        if diff:
            hide['intended_diff_frames'][n] = diff
        if vis.all():
            hide['always_visible'].append(n)
        elif not vis.any():
            hide['always_hidden'].append(n)
        else:
            runs, s0 = [], None
            for f in range(F1):
                if vis[f] and s0 is None:
                    s0 = f + 1
                if not vis[f] and s0 is not None:
                    runs.append([s0, f])
                    s0 = None
            if s0 is not None:
                runs.append([s0, F1])
            hide['objects'][n] = dict(runs=runs, group=group(n))

    # ---------------- fades (U2-DISSOLVE): exactly one real fade, from fades18.json
    # Classification is data, never re-guessed here: fades18.json (U2-INV-FADES-18, reviewed
    # right way) says 1 of FIX1's 18 compositor Mix-Fac intervals is a real fade, 16 are stale
    # dissolve leftovers v1 replaced with grow/shrink in the live layer, 1 changes nothing.
    # GEN is one view layer: the real fade is one kit/fades.py event; the other 17 intervals
    # get NO GEN fade. Target curve = measured original colour[3] alpha (what the shipped
    # fast render drew), handle fitted from it -- never the compositor smoothstep.
    f18 = load('unit2-build/spec/fades18.json')
    assert [(x['first'], x['last']) for x in fac['intervals']] == \
        [(x['first'], x['last']) for x in f18['intervals']], \
        'compare-intended-fac intervals must match the fades18 classification'
    real = [iv for iv in f18['intervals'] if iv['status'] == 'real_fade']
    assert len(real) == 1 and len(f18['intervals']) == 18, \
        ('fades18 must classify exactly one real fade of 18 intervals', len(real))
    iv = real[0]
    assert (iv['first'], iv['last'], iv['kind']) == (1453, 1468, 'enter'), iv
    walnut_ch = [c for c in anim['channels'] if c.get('replaced_by') == 'U2-DISSOLVE']
    walnut = sorted({c['owner'] for c in walnut_ch})
    assert len(walnut) == iv['originals_with_alpha_fade'] == 29, len(walnut)
    assert list(iv['member_parents']) == ['B016 | Walnut cover'], iv['member_parents']
    control = 'B016 | Walnut cover'
    assert sorted(n for n in kept if objs[n]['parent'] == control) == walnut, \
        'fade members must be exactly the control\'s children in the kept layout'
    # measured alpha ramp: every member's stored colour[3] keys, evaluated per span frame;
    # all 29 must carry the same ramp (one control curve can only reproduce one ramp)
    ramps = {c['owner']: [S.eval_fcurve(c['keys'], f, 'CONSTANT')
                          for f in range(iv['first'], iv['last'] + 1)] for c in walnut_ch}
    ramp = ramps[walnut[0]]
    spread = max(abs(a - b) for r in ramps.values() for a, b in zip(r, ramp))
    assert spread <= 1e-6, ('member alpha ramps differ; one control cannot reproduce them', spread)
    prog = FD.normalise_measured(ramp, iv['kind'])  # refuses partial amplitude
    handle, residual = FD.fit_handle(prog)
    fades = dict(
        schema=FD.SCHEMA, property=FD.PROP, layer='fades', status='authored (U2-DISSOLVE)',
        what='One view layer, no Clear plates, no compositor mix. Exactly one fade event: '
             'the walnut cover roll enters f1453-1468 (under "we could choose the..."), '
             'sz_fade keyed on its control by kit/fades.py key_fade (2 sparse keys, flat '
             'handles at the fitted ratio), members driven 1:1, presence via '
             'asset_place.add_presence (hidden until f1452, shown from f1453 at alpha 0; '
             'FIX1 presence starts f1454 -- that one frame is alpha 0 in both). '
             'The other 17 Fac intervals get no GEN fade: 16 stale dissolve leftovers '
             '(v1 replaced them with grow/shrink in the live layer; the shipped FINAL '
             'never showed a dissolve there) and f1679-1696 (no visible change). '
             'Classification: spec/fades18.json (U2-INV-FADES-18, reviewed right way).',
        kit='kit/fades.py apply_spec / key_fade; materials via ensure_fade_material '
            '(Attribute INSTANCER sz_fade -> ADD 0 -> Mix with white Transparent)',
        groups=[dict(
            id='F-1453-walnut_cover', control=control, members=walnut, kind='enter',
            first=iv['first'], last=iv['last'], curve='bezier_flat', handle=round(handle, 6),
            handle_source='fit to measured FIX1 colour[3] alpha of 29 members '
                          '(identical ramps, spread %.3g), max residual %.3g; stored keys '
                          'are 2 Bezier keys with flat handles at span/3' % (spread, residual),
            hide_after=True, path='driver', asset_type='walnut cover roll (29-part group)',
            reason='whole 29-part cover group enters at once under "we could choose the..."; '
                   'a group clearing/arriving together reads as a fade, and FIX1/shipped '
                   'FINAL faded it (the only interval whose originals still carry the '
                   'alpha ramp); neighbouring card/arrow exits shrink, this is a set piece')],
        measured_alpha=dict(frames=[iv['first'], iv['last']], alpha=[round(a, 6) for a in ramp],
                            source='stored colour[3] keys of the 29 members (anim.json, '
                                   'replaced_by=U2-DISSOLVE; builder must not key colour '
                                   'alpha, kit/fades.py owns it), evaluated per frame; '
                                   'roundtrip.py checks GEN opacity against the evaluated '
                                   'dump alpha on every frame 1-2748'),
        no_gen_fade=[dict(first=x['first'], last=x['last'], kind=x['kind'], status=x['status'])
                     for x in f18['intervals'] if x['status'] != 'real_fade'])
    assert not FD.check_spec(fades), FD.check_spec(fades)

    # ---------------- camera + sound
    camo = objs[sc['camera']]
    camera = dict(layer=6, job='U2-CAM-RIG', object=sc['camera'],
                  data=dict(name=camo['data']['name'], lens=camo['data']['lens'],
                            sensor=camo['data']['sensor'], type=camo['data']['type'],
                            clip=camo['data']['clip'], shift=camo['data']['shift'],
                            dof=camo['data']['dof']),
                  rig=None, method='')  # rig + proof + method filled by fit_cam_rig.apply_to_dicts below
    ak = load('unit2-build/proof/u2-audio-kit.json')
    sound = dict(layer=7, strips=[],
                 mix=dict(kit='kit/audio.build_unit_audio', score=ak['kit_log']['score'],
                          frames=ak['kit_log']['frames'],
                          takes=[[t['take'], t['old']] for t in ak['kit_log']['takes']],
                          score_offset=ak['kit_log']['offset'], gain=ak['kit_log']['gain'],
                          end_fade=ak['kit_log']['end_fade'],
                          proof='unit2-build/proof/u2-audio-kit.json (U2-AUDIO)'))

    intended = dict(what='Every intended difference between GEN spec and FIX1, as data. '
                    'Round-trip (unit2-build/roundtrip.py) allows a difference only where listed here.',
                    differences=[
        dict(id='U2-DELETE-CLEAR', status='applied', objects=len(groups['deleted:clear-plate']),
             channels_deleted=audit['clear_channels_deleted'],
             what='Clear plate copies, Dissolve collection, Under-the-prints view layer and '
                  'compositor deleted; one view layer (INVENTORY I26)'),
        dict(id='U2-DELETE-LEFTOVER', status='applied', objects=len(groups['deleted:unit1-leftover']),
             channels_deleted=audit['leftover_channels_deleted'],
             what='Unit 1 leftovers (always hidden in collections 06/07/08, or in a set '
                  'collection but absent from the kit/workshop_set.blend census -- '
                  'B006/Echo, GEN 08:48 hide carrier x0; INVENTORY I04) not carried into GEN'),
        dict(id='U2-CRT-TEXT', status='applied', jobs=['U2-BUILDER-HIDE-CARRIER'],
             objects=['B001 | LLM', 'B007 | Google'],
             what='always-visible CRT text in FIX1 set collection 05 but absent from '
                  'kit/workshop_set.blend: carried as static u2_props group '
                  '(Unit 1 unit_local:B001_llm precedent), never classified static_set'),
        dict(id='U2-DEAD-COLOUR', status='applied',
             channels=sum(1 for s in anim['static'] if s['fix'] == 'U2-DEAD-COLOUR'),
             what='flat object colour alpha channels become static values; no colour keys in GEN'),
        dict(id='U2-DEAD-CHANNEL', status='applied',
             channels=sum(1 for s in anim['static'] if s['fix'] == 'U2-DEAD-CHANNEL'),
             what='flat transform channels become static values'),
        dict(id='U2-SPARSE-BAKED', status='applied', channels=len(decimated),
             keys_before=sum(d['keys_before'] for d in decimated),
             keys_after=sum(d['keys_after'] for d in decimated),
             what='per-frame baked location/rotation/scale runs (flights, bounces, camera push) '
                  'decimated to sparse Bezier keys, max error <=1e-5 every frame in span'),
        dict(id='PACING-P1', status='applied', objects=P1_OBJECTS,
             shifted_objects=P1_SHIFTED_OBJECTS,
             unshifted_objects=P1_UNSHIFTED_OBJECTS, shift_frames=P1_SHIFT,
             what='number-row build retimed -24 f, same durations (pacing/PACING.md P1: '
                  'f39-67 -> f15-43); presence run starts of shifted_objects shift with '
                  'the build (Datum 41->17, Datum.001 62->38, Registration 2/4/8 '
                  '48/52/59->24/28/35), run ends stay at FIX1 frames (visible to f1511, '
                  'hidden from f1512); unshifted_objects (B009 | Traced baseline, the '
                  'EMPTY root) present f1-1511 in both dumps, never shifts'),
        dict(id='U2-HIDE-PRESENCE', status='applied',
             objects_with_diff=len(hide['intended_diff_frames']),
             frames=sum(hide['intended_diff_frames'].values()),
             what='hide_render keyed wherever evaluated world scale <=1e-3 (scale-hide gap closed); '
                  'FIX1 left those frames renderable at scale ~1e-5'),
        dict(id='U2-DISSOLVE', status='applied', jobs=['U2-INV-FADES-18', 'U2-DISSOLVE'],
             events=1, members=len(walnut), frames=[iv['first'], iv['last']],
             intervals_classified=18, no_gen_fade_intervals=17,
             what='exactly one real fade of FIX1\'s 18 compositor Mix Fac intervals: walnut '
                  'cover roll (29 parts) enters f1453-1468 as one kit/fades.py event, '
                  'opacity = measured original colour[3] alpha every frame (roundtrip F); '
                  'the other 17 intervals get no GEN fade (16 stale leftovers v1 replaced '
                  'with grow/shrink, 1 no visible change; spec/fades18.json). Presence: '
                  'shown from f1453 at alpha 0, FIX1 from f1454 -- alpha 0 in both'),
        FA.intended_entry(),
        dict(id='U2-LABEL-SIZES', status='applied' if label_rescale else 'pending',
             jobs=['U2-ASSETS'], objects=sorted(label_rescale),
             label_rescale={n: label_rescale[n] for n in sorted(label_rescale)},
             what='galleon boat name 20 px lowercase (was ~23-24), SIZE/smaller/larger axis words '
                  'CAPITALS 16 px axis colour (was lowercase oversized, SIZE 25 px caps); '
                  'smaller/larger keep their own materials (rest colour already axis colour; '
                  'glow U2-77/U2-81 keyed on them, never replaced with SIZE shared material); '
                  'geometry in u2_props extraction, style B (INVENTORY I07/I14/U2-104); '
                  'exact factor per label declared as layout label_rescale (census size / '
                  'layout scale), applied by spec_eval.object_basis and gated against the '
                  'library census in check_expect.placement_problems (GEN 10:12 composition '
                  'err 0.045-0.082 before the declaration)'),
        dict(id='U2-SET-LINK', status='applied-in-sets.json', jobs=['U2-ASSETS'],
             what='workshop set linked whole (Workshop set), dictionary linked asset; '
                  'no local set/dictionary copies in GEN (SET-LINK.md)'),
        dict(id='PACING-P8', status='checked-no-change',
             what='Focus ring parent is Era | compass, visible from f1751 (era ticket lands f1767, '
                  'galleon named f1713): ring belongs to the galleon/era group, so no added '
                  'focus pulse (pacing/PACING.md P8 condition satisfied from the dump)'),
        dict(id='U2-CAM-RIG', status='pending', jobs=['U2-CAM-RIG'],
             what='camera dolly rig replacing decimated keyed camera (filled by fit_cam_rig)'),
    ])
    CR.apply_to_dicts(camera, anim, intended)  # U2-CAM-RIG: rig, replaced_by, applied entry, proof vs dump

    # dictionary rig: same asset/control definition as Unit 1 (dictionary_rig.json),
    # closed at rest for the whole unit: every control prop held at 1 (leaf_1..3 and
    # close spans all ended in Unit 1; FIX1 dictionary layout = closed rest pose)
    dr = load('unit1-build/spec/dictionary_rig.json')
    dictionary_rig = dict(job='U2-ASSETS', asset=dr['asset'], control_object=dr['control_object'],
                          method='Unit 1 dictionary_rig definition reused; Unit 2 keys every '
                                 'control prop constant 1 (closed) f1-2748',
                          owners=dr['owners'],
                          rig={prop: dict(span=v['span'],
                                          control_keys=[[1.0, 1.0, 1, 1.0, 1.0, 1.0, 1.0],
                                                        [float(F1), 1.0, 1, float(F1), 1.0, float(F1), 1.0]],
                                          channels=v['channels'])
                               for prop, v in dr['rig'].items()})
    layers = dict(render=render, assets=assets, layout=layout, anim=anim, look=look,
                  dictionary_rig=dictionary_rig,
                  camera=camera, sound=sound, fades=fades, **{'u2-hide-render': hide,
                                                 'intended-differences': intended})
    os.makedirs(OUT, exist_ok=True)
    for n, d in layers.items():
        json.dump(d, open(os.path.join(OUT, n + '.json'), 'w'), indent=1)
    json.dump(audit, open(P('unit2-build/proof/stale-key-audit.json'), 'w'), indent=1)
    inputs = ['unit2-build/dump/dump-FIX1.json', 'unit2-build/dump/fix1.json',
              'unit2-build/dump/keys-FIX1.json', 'unit2-build/spec/sets.json',
              'unit2-build/spec/compare-intended-fac.json', 'unit2-build/spec/fades18.json',
              'unit2-build/proof/u2-audio-kit.json']
    idx = dict(order=['render', 'sets', 'assets', 'dictionary_rig', 'layout', 'anim', 'look', 'camera', 'sound',
                      'u2-hide-render', 'fades', 'intended-differences'],
               inputs={i: sha(i) for i in inputs},
               counts=dict(objects=len(objs), kept=len(kept),
                           groups={g: len(v) for g, v in sorted(groups.items())},
                           anim_channels=len(anim['channels']), static=len(anim['static']),
                           look=len(look['params']), decimated_channels=len(decimated),
                           hide_objects=len(hide['objects']),
                           always_visible=len(hide['always_visible']),
                           always_hidden=len(hide['always_hidden']),
                           delta_objects=len(delta),
                           fixes=sorted({c['fix'] for c in anim['channels'] + anim['static'] if c['fix']})))
    json.dump(idx, open(os.path.join(OUT, 'INDEX.json'), 'w'), indent=1)
    print(json.dumps(idx['counts'], indent=1))
    print('audit', {k: (len(v) if isinstance(v, list) else v) for k, v in audit.items()})


if __name__ == '__main__':
    main()
