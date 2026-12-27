"""INV-U2-DRAFT: Unit 2 inventory draft without Blender (Dec 25, 2026).
Sources (read-only): unit2-ravi-v1/logs/inventory.json (98 Cut-13 rows, every curve +
every frame diff explained), work/anim.json + scene.json (Cut-13 Picture-02.blend dump,
Dec 23), logs/apply_u2v1.json (v1 flights/exits/pauses), changes-log.md, audio_v1.json,
Direction-Cues-01-06.csv, unit1-inventory/inventory.json (Unit 1 density baseline),
shipped unit2-final/Unit-02-FINAL.mp4 (contact sheet stills/contact-final.jpg).
Frames are mapped Cut13 -> FINAL with v1's pause edits + v1 flight/exit frames; the
INV-U2-DUMP of FIX1 confirms every frame ("dump" column)."""
import json, collections, os
R = os.path.expanduser('~/workspace/projects/section-zero-blender/')
V1 = R + 'unit2-ravi-v1/'
OUT = R + 'unit2-inventory/'
inv = json.load(open(V1 + 'logs/inventory.json'))['rows']
ap = json.load(open(V1 + 'logs/apply_u2v1.json'))
anim = json.load(open(V1 + 'work/anim.json'))['fcurves']
PAUSES = [(p, d) for p, d, _ in ap['pauses']]

def fmap(f):
    s = f
    for p, d in PAUSES:
        if f > p:
            if d > 0: s += d
            else: s += max(d, p - f)   # frames inside a removed span collapse to p
    return s

nk = collections.defaultdict(int); scalehide = set()
for x in anim:
    if x['kind'] == 'object' and x['path'] in ('location', 'scale', 'rotation_euler'):
        nk[x['owner']] = max(nk[x['owner']], x['nkeys'])
        if x['path'] == 'scale' and x['vmin'] < 1e-3: scalehide.add(x['owner'])

# ---------- right-way constructions (citations) ----------
C = {
 'set': ('Linked library collection instance kit/workshop_set.blend (Workshop environment + Back bench sign + Ceramic tray), rest pose = Unit 1 f1356.',
         'Blender 4.3 manual, Linked Libraries / Library Overrides; Unit 1 REV-INV-U1 set rows right after link (SET-LINK).'),
 'dict': ('Link kit/assets/dictionary.blend, one DICT | controls root, shot keys only controls (closed at rest).',
          'Manual: Library Overrides (animate overridden controls); Unit 1 DICT rig reviewed right way.'),
 'props': ('Unit-2-only prop modelled once in unit2-build/assets/u2_props.blend (one collection per prop), linked into the shot, instanced by a local empty; shot keys only the empty/controls (Unit 1 U1-LLM pattern).',
           'Manual: Linked Libraries + Collection instances; Unit 1 REV-U1-LLM-SMOKE right way.'),
 'pop': ('Sparse scale keys 0.03->1 (grow) with custom ease; absence = keyed Constant hide_render via asset_place.add_presence (never scale 1e-5).',
         'REV-U1-SCALEHIDE (Blender manual Object Visibility: hide_render is the render switch); kit/asset_place.add_presence.'),
 'flight': ('Sparse Bezier keys: X/Y linear launch->land, Z parabola (keys at launch/apex/land + bounce contacts), scale 0.03->1 at apex; kit/motion.py + kit/sparse_keys.py, as Unit 1 B001 | Words.',
            'Manual: F-Curve interpolation/handles; Unit 1 arcs reviewed right way (sparse, within 1.6e-6 of baked).'),
 'path': ('Follow Path constraint on an arch curve + one eased offset value (2 keys), or sparse Bezier keys; never per-frame keys.',
          'Manual: Follow Path constraint; Unit 1 pencil rig (Follow Path/driver) reviewed right way.'),
 'cam': ('kit/rigs.py camera dolly: one eased dolly value on rails + Track To, continuing Unit 1 rig end pose.',
         'Manual: Track To constraint; Unit 1 camera rig worst 0.0062 px, reviewed right way.'),
 'matswitch': ('One shared library material reads an object custom property via Attribute node (Object/Instancer) + Math ADD(old value); 2 Constant keys on the object property. No per-object duplicate materials, no keyed node inputs in the shot.',
               'Manual: Attribute node (Object/Instancer types); Unit 1 CRT 11 inputs exposed the same way (reviewed right).'),
 'fade': ('kit/fades.py single view layer: material Mix(Transparent) driven by sz_fade on the group control, 2 sparse keys/event + add_presence hide (DISSOLVE-METHOD.md).',
          'Manual: Attribute node; Cycles Transparent BSDF shadow behaviour; U2-DISSOLVE-RESEARCH verdict.'),
 'shrink': ('14-frame Unit 1 slow-fast-slow shrink as 2-3 sparse scale keys into the asset origin, hide_render keyed the frame scale reaches 0 (kit/exits.exit_shrink after KIT-PRESENCE-UNIFY).',
            'Unit 1 exits precedent; REV-U1-SCALEHIDE; KIT-PRESENCE-UNIFY (code-done).'),
 'stroke': ('One curve per drawn line + reveal by Trim Curve/bevel factor end (kit/ink_dash.py Reveal with dashes off), 2 keys; never a scale stretch of the stroke mesh.',
            'Manual: Curve Geometry Bevel Start/End, GN Trim Curve; Unit 1 U1-DASH-METHOD (ink stroke, right way).'),
 'label': ('Label from kit/labels.py builder on style B (boat names lowercase 20 px dark ink on card; axis names CAPITALS 16 px axis colour; readouts 24 px).',
           'section_zero_standards label standard (Hadi Dec 23 16:30); kit/labels.py.'),
 'sweep': ('Sheen/glint as a small emissive card on the prop with 2-4 sparse location/scale keys + add_presence; acceptable as an object sweep.',
           'Manual: Emission shader; sparse-key practice (Unit 1 glint via Attribute node is the alternative).'),
 'hold': ('No construction: hold under narration.', 'Hadi pause standard (section_zero_standards).'),
 'arrow2d': ('Flat 2D arrow on the tray card (2D context allowed), head about twice the old size; shaft length + head position as 2 sparse keys on one rig control; hide_render via add_presence; FA-J22 hold kept.',
             'Hadi arrow standard Dec 23 14:26 (flat fine in 2D); FA-J22 right way.'),
 'snap': ('Keyed Constant hide_render at f1512 via asset_place.add_presence on B009 | Number row and its 16 children; scale stays 1 (no 1->1e-5 snap, no origin jump in the preview).',
          'REV-U1-SCALEHIDE (Blender manual Object Visibility: hide_render is the render switch); kit/asset_place.add_presence; REV-INV-U2 (cell fix).'),
}

def cls(r):
    """Return (layer, current_build, verdict, construction_key, notes, dump_flag)."""
    cat, drv, what = r['Category'], r['Driver'], r['What']
    owners = [o for o in nk if o in drv]
    maxk = max([nk[o] for o in owners] or [0])
    sh = any(o in scalehide for o in owners)
    if cat == 'Camera':
        return 'camera', 'Object location/rotation keyed every frame 1-59 (59 keys)', 'shortcut', 'cam', 'per-frame baked push', False
    if cat == 'Still':
        return 'timing', 'hold (v1 shortened per researched pause)', 'right', 'hold', '', True
    if cat == 'Dissolve':
        return 'exit', 'v1/FINAL: 14-frame shrink = 2 sparse Bezier scale keys full->0 (kit exits.exit_shrink, pre-presence; the per-frame loop in apply_u2v1.py only checks). Motion right. Faults: hide_render left at the old Cut-13 fade end, so the object sits renderable at scale 1e-5 after the shrink; its flattened alpha colour curve and its Clear plate copy + keys are still in the file', 'shortcut', 'shrink', 'shrink motion right; absence/leftovers wrong (REV-INV-U2-DRAFT)', True
    if cat == 'Colour change':
        return 'material', 'Per-object duplicate material, node input ("Body"/"Bounce") keyed Constant in the shot', 'shortcut', 'matswitch', '', False
    if cat == 'Word label':
        return 'label', 'Text (FONT) + sticker meshes; v1 flight keyed every frame with LINEAR interpolation (apply_u2v1.py key_loc/key_scl), landing bounces also per frame (C9), pre-launch scale 1e-4 keyed at L-1; v1 fly() set the Cut-13 entrance alpha to a flat 1.0 (no fade left) but the flat colour curve and Clear plate copy remain', 'shortcut', 'flight', 'per-frame linear keys; leftovers', True
    if cat in ('Arc move',):
        k = 'path'
        if maxk > 12:
            return 'motion', f'location/scale keyed every frame ({maxk} keys)', 'shortcut', k, '', False
        return 'motion', f'sparse location keys ({maxk} keys)', 'right', 'flight', 'galleon slide keys shared by card/stop/ticket: should be one parent control', True
    if cat == 'Counter':
        return 'motion', f'v1: hop/flight keyed per frame; Cut13 {maxk} keys; scale-hide 1e-5', 'shortcut', 'flight', '', True
    if cat in ('Ink line',) or 'Traced baseline' in drv or 'Match the lookup' in drv:
        return 'stroke', 'Mesh/curve stroke grown by object scale (scale-hide 1e-5)', 'shortcut', 'stroke', '', True
    if cat == 'Arrow' and 'Right means larger' in what or 'Growing head' in drv:
        return 'arrow', 'Base scale + head location/scale + shaft scale, 2 keys each; scale-hide 1e-5', 'shortcut', 'arrow2d', 'motion right, absence wrong; head size vs standard to measure', True
    if cat in ('Glint', 'Shine'):
        return 'accent', f'emissive card, {maxk} sparse keys; scale-hide 1e-5', 'shortcut' if sh else 'right', 'sweep', 'only absence is wrong', False
    if cat == 'Cover':
        return 'prop', 'Walnut cover slides (2 location keys); roll parts alpha-faded via Clear plate copies + 2nd view layer', 'shortcut', 'fade', 'slide right; fade mechanism wrong', True
    if cat == 'Cut':
        return 'exit', 'Number row hidden by scale 1 -> 1e-5 in one frame under the cover', 'shortcut', 'pop', 'keyed hide_render instead', False
    if cat == 'Book':
        return 'prop', 'Book scale grow (2 keys) + folio rotation (2 keys); scale-hide 1e-5', 'shortcut', 'pop', 'rotation keys right; absence wrong', False
    # pops (pins, ticks, numbers, highlights, tag, rule, stops, register, keeper, tags)
    if maxk > 12:
        return 'pop', f'scale keyed {maxk} keys (baked pulses)', 'shortcut', 'pop', '"twice" pulses: 5 taps -> sparse per tap', False
    if sh:
        return 'pop', f'sparse scale keys ({maxk}); absence = scale 1e-5', 'shortcut', 'pop', 'motion right; absence wrong', False
    return 'pop', f'sparse keys ({maxk})', 'right', 'pop', '', False

flights = {k: (fmap(v['L']), fmap(v['C'])) for k, v in ap['flights'].items()}  # json frames are Cut-13 numbering (checked vs changes-log: Card galleon 708->721)
exits_v1 = {}
for e in ap['exits']:
    a, b = map(int, e['v1_exit'].split()[1].split('-'))
    for x in e['assets']: exits_v1[x] = (fmap(a), fmap(b))
rows = []
for r in inv:
    layer, build, verdict, ck, note, dumpf = cls(r)
    s, e = fmap(r['Start']), fmap(r['End'])
    timing = 'mapped'
    for name, (L, Cc) in flights.items():
        if name in r['Driver'] and r['Category'] in ('Word label', 'Counter', 'Era tag'):
            s, e, timing = L, Cc, 'v1 flight'
            r = dict(r, What=r['What'] + ' (v1: 16-frame ballistic arc out of the dictionary/printed number, grows from a 3% dot to full at apex, lands on its word, Unit 1 bounces)')
    EXID = {'U2-23': 'Assignment | canoe', 'U2-47': 'B013 | Card canoe', 'U2-53': 'B013 | Card yacht', 'U2-57': 'B013 | Folding rule',
            'U2-69': 'B016 | Right means larger', 'U2-87': 'B019 | Recall the tag', 'U2-92': 'B016 | Qualitative size'}
    if r['ID'] in EXID:
        s, e = exits_v1[EXID[r['ID']]]; timing = 'v1 exit (shrink 14 f)'
        what_v1 = r['What'].replace('dissolves away', 'shrinks away').replace('dissolve', 'shrink').replace('fades out', 'shrinks away').replace('fade away', 'shrink away').replace('fades away', 'shrinks away').replace('fade out', 'shrink away')
        r = dict(r, What=what_v1 + ' (v1: 14-frame shrink, was alpha dissolve in Cut 13)')
    if r['ID'] == 'U2-14': s, e, timing = 180, 196, 'v1 C5 hop'
    if r['ID'] == 'U2-69':
        s, e, timing = 1697, 1711, 'FIX1 FA-J22'
        note += '; FIX1 FA-J22: arrow holds full size to f1697, hidden f1712 (changed f1682-1711)'
    if r['ID'] == 'U2-15':
        layer, build, verdict, ck, note = 'pop', 'counter tap: sparse scale keys 196-217; absence = scale 1e-5', 'shortcut', 'pop', 'tap motion right; absence wrong'
    if r['ID'] == 'U2-84':
        layer, build, verdict, ck, note = 'exit', 'jaw/witnesses/wings shrink by sparse scale keys to 1e-5 (no hide_render)', 'shortcut', 'shrink', 'shrink motion right; absence wrong'
    if r['ID'] in ('U2-76', 'U2-80', 'U2-83'):
        verdict, ck = 'shortcut', 'path'
        build = 'identical sparse location keys duplicated on Rank | galleon, Stop 3 and Era ticket (3 objects)'
        note = 'right way: one galleon-group control (card+stop+ticket parented), sparse keys on it (same verdict as J10 duplicated keys)'
    if r['ID'] == 'U2-70':
        layer, build, verdict, ck = 'label', 'era ticket: v1 flight keyed per frame (linear) + per-frame bounces; clip alpha neutralised to flat 1.0 by fly() (lies inside the A-ERA flight window), flat curves + Clear plate copies remain', 'shortcut', 'flight'
    if r['ID'] in ('U2-96',): ck = 'pop'
    cons, cite = C[ck]
    rows.append(dict(id=r['ID'], layer=layer, what=r['What'], cut13=[r['Start'], r['End']],
                     final=[s, e], timing=timing, words=r['Words'], driver=r['Driver'],
                     current_build=build, verdict=verdict, right_way=cons, citation=cite,
                     notes=note, dump_confirms=True if dumpf or timing == 'mapped' else False,
                     cut13_verdict=r['Verdict']))

# ---------- INV-U2-DRAFT-FIX: corrections from REV-INVENTORY-DRAFT.md (Dec 25, 2026) ----------
REV = 'REV-INV-U2-DRAFT'
byid = {r['id']: r for r in rows}
def note(rid, txt):
    r = byid[rid]; r['notes'] = (r['notes'] + '; ' if r['notes'] else '') + txt
# exits: scale-hide gap per group (frames renderable at scale 1e-5 after the shrink, Cut-13 frames)
XGAP = {'U2-23': ('X1', 11, 35), 'U2-47': ('X2', 6, 7), 'U2-53': ('X3', 9, 30), 'U2-57': ('X4', 11, 130),
        'U2-69': ('X5', 1, 7), 'U2-87': ('X6', 0, 14), 'U2-92': ('X7', 1, 7)}
for rid, (x, gap, nobj) in XGAP.items():
    note(rid, f'{x}: {nobj} objects; renderable at scale 1e-5 for {gap} frame(s) after the shrink ({REV})')
# arrow: shipped FINAL vs FIX1
r = byid['U2-69']
r['fix1'] = r['final']; r['final'] = [1681, 1695]; r['timing'] = 'v1 exit in shipped FINAL; FIX1 FA-J22 = 1697-1711 (not rendered)'
note('U2-69', 'shipped FINAL frames 1681-1695 (full at 1681, gone 1695); FA-J22 hold to f1697 / hidden f1712 exists only in FIX1, unrendered')
# fade wording: Cut-13 "fade up" no longer true in v1
for rid in ('U2-05', 'U2-10', 'U2-12', 'U2-38', 'U2-40', 'U2-41', 'U2-70'):
    byid[rid]['what'] = byid[rid]['what'].replace('and fades up', '').replace('and fade up', '').replace(' and fades in', '') \
        + ' [Cut-13 "fade up" wording; v1 has no entrance fade: alpha flat 1.0]'
# walnut: the only real fade left
r = byid['U2-58']
r['current_build'] = 'Walnut cover slides (2 location keys, right); roll parts (29 objects) alpha 0->1 f1453-1468 in FIX1 via Clear plate copies + 2nd view layer. SUPERSEDED-BY U2-INV-FADES-18 (INV-U2, dump): the compositor Mix Fac changes in 18 intervals f50-2457 (326 frames), not only here; per-interval object/pixel list is that job'
r['driver'] = 'B016 | Walnut cover: location; Walnut | roll + 28 parts: color[3] 1453-1468 (FIX1)'
note('U2-58', 'fade scope superseded-by U2-INV-FADES-18; do not build fades from this row alone')
# flights that miss the 80 px apex (motion grammar)
RISE = {'U2-12': ('print galleon', 54.7), 'U2-38': ('Card galleon', 9.8), 'U2-40': ('Card yacht', 49.0), 'U2-41': ('Card canoe', 56.0),
        'U2-60': ('Rank canoe', 66.8), 'U2-62': ('Rank yacht', 45.5), 'U2-64': ('Rank galleon', 5.1)}
for rid, (nm, px) in RISE.items():
    note(rid, f'MOTION GRAMMAR FAIL: {nm} rises {px} px (< 80 px apex); fix = per-asset origin + world-space Z apex that stays in frame, never camera-tuned placement')
for rid, fr in (('U2-38', '714-737'), ('U2-64', '1561-1577')):
    note(rid, f'CORNER DROP in FINAL f{fr}: appears full size at the tray top-left corner, cut by the frame edge, slides diagonally to land; no apex, no grow from a dot')
note('U2-64', 'COLLISION: passes over the yacht card at f1573')
# stutter scan (15 fps preview, object limit 54.2 px/image = Unit 1 p99.9): >2x-limit fast launches
for rid, txt in (('U2-12', 'STUTTER: ID | print galleon peak 120.7 px/preview image f109-127 (>2x limit 54.2); scale full by f116 while location runs to f126'),
                 ('U2-38', 'STUTTER: Trade | print galleon peak 129.5 px f720-737 (>2x limit); card scale full in 4 f (720-724), corner drop'),
                 ('U2-64', 'STUTTER: Rank | print galleon peak 127.8 px f1560-1577 (>2x limit); scale full in 4 f (1560-1564), corner drop'),
                 ('U2-69', 'STUTTER: B016 | Growing head peak 118.5 px f1698-1710 (>2x limit) during the FA-J22 shrink 1697-1711 (parent scale pulls the head origin in); not a flight'),
                 ('U2-70', 'STUTTER: Porcelain pin.061 (era ticket part) peak 123.3 px f1750-1767 (>2x limit); ticket scale full f1762, lands f1767')):
    note(rid, txt + '; sparse-arc rebuild with grow-to-apex must re-pass the stutter scan')
for rid in ('U2-05', 'U2-10', 'U2-14', 'U2-19', 'U2-70'):
    note(rid, 'arc height not flagged by review; shortcut for per-frame linear keys')
note('U2-05', 'FINAL f50: card already full size near top-left while camera moves; no dot phase seen in samples (confirm in dump)')
# label sizes measured on FINAL (1920x1080 arrays)
note('U2-12', 'LABEL SIZE FAIL: "galleon" @f800 ascender 26 px / x-height 18 px = ~23-24 px cap-equivalent vs 20 px standard (crop rev-draft/crop-galleon800.png); canoe/yacht labels same builder, to measure')
note('U2-70', 'LABEL SIZE PASS: "c. 1600" digits 26 px @f1800 vs readout floor 24 px (rev-draft/crop-c1600.png)')
note('U2-66', 'LABEL STANDARD FAIL: "SIZE" caps 25 px; end words "smaller"/"larger" lowercase, x-height 18 / ascender 26 px; standard = axis words CAPITALS 16 px in axis colour, end words too (rev-draft/crop-sizeguide.png)')
byid['U2-66']['verdict'] = 'shortcut'
# hold durations from pixel stills (pacing method)
HOLD = {'U2-28': ([520, 602], 'one still 2.77 s'), 'U2-46': ([959, 1037], 'two stills 959-1000 + 1002-1037, not one 3.0 s hold'),
        'U2-56': ([1395, 1408], 'one still 0.47 s, not 2.9 s'), 'U2-73': ([1842, 1909], 'one still 2.27 s'),
        'U2-94': ([2513, 2583], 'one still 2.37 s'), 'U2-97': ([2635, 2708], 'one still 2.47 s')}
for rid, (fr, txt) in HOLD.items():
    r = byid[rid]; r['final'] = fr; r['timing'] = 'pixel stills (FINAL MP4)'
    r['what'] = 'Hold under narration: ' + txt
# new rows from the review gaps
NEW = [
 ('U2-99', 'construction', 'Scale-hide gap after exits: 6 of 7 exit groups stay renderable at scale 1e-5 for 1-11 frames after the shrink (X1 11, X2 6, X3 9, X4 11, X5 1, X7 1, X6 0; FIX1 dump: 156 of 243 scale curves bottom at 1e-5, 31 at 1e-4, 45 at 0)', [430, 2457],
  'hide_render keyed at the old Cut-13 fade end, not at the shrink end', 'shrink', 'not visible on screen; construction defect'),
 ('U2-100', 'construction', 'Dead alpha colour curves: 268 of 297 non-Clear alpha curves flat at 1.0 in FIX1 (230 in the 7 exit groups + 19 era ticket + 19 rank cards; entrance fades share the same curves, not 76 more objects). Only 29 vary: the walnut parts f1453-1468', [1, 2748],
  'v1 overwrote values instead of deleting the curves', 'cleanup', ''),
 ('U2-101', 'construction', 'Clear plate copies never deleted: 297 objects + 297 colour + 297 hide_viewport + 297 hide_render curves on a 2nd enabled view layer; compositor Mix Fac 326 keys, 18 change intervals f50-2457 (superseded-by U2-INV-FADES-18 for per-interval pixels)', [1, 2748],
  'Cut-13 opening/dissolve.py duplicates kept through v1/FINAL', 'cleanup', 'keyed hide_viewport breaks the kit visibility standard; 2nd view layer doubles render cost'),
 ('U2-102', 'motion', 'Landing bounces of all 11 flights keyed every frame (changes-log C9, land_bounces; era ticket bounce tail runs to f1786 in FIX1)', [41, 1786],
  'per-frame location keys', 'flight', 'bounce look right (Hadi likes them); construction wrong'),
 ('U2-103', 'motion', 'Flight collision: Rank galleon card passes over the yacht card at f1573', [1561, 1577],
  'flight path from the corner drop crosses a landed card', 'flight', 'fix with the U2-64 origin/apex fix; check every flight path for overlaps in the dump'),
 ('U2-104', 'label', 'Size-guide end words "smaller"/"larger" lowercase and oversized (x-height 18, ascender 26 px); "SIZE" 25 px caps', [1575, 2456],
  'Cut-13 sizeguide.py text, never restyled to style B', 'label', 'standard: axis words CAPITALS 16 px axis colour'),
 ('U2-105', 'exit', 'Number-row snap/pop under the walnut cover: parent B009 | Number row scale 1->1e-5 in ONE frame f1511->1512; Line | Datum origin jumps (-1.8,-0.66)->(0.10,-0.58), 430 px per 15 fps preview image (stutter scan, limit 54.2), present + alpha 1 both frames; all 16 row children jump with it. Hiding under the cover (slide ends f1510) is intended; the 1-frame scale snap is the defect (extends U2-59)', [1511, 1512],
  'B009 | Number row: scale 2 keys f1511-1512 (FIX1 dump, frame-by-frame in INV-U2-CONFIRM)', 'snap', 'spec: hide_render Constant at f1512 via add_presence, scale stays 1; then no origin jump in the preview'),
]
C['cleanup'] = ('Delete in the spec: no Clear plate copies, no 2nd view layer/compositor blend, no flat or dead curves; the GEN has only the channels the spec writes (round trip lists every channel).',
                'Blender Manual Graph Editor (Bake/Decimate: authored motion is sparse keys, no dead data); kit visibility standard (hide_render only); REV-INV-U2-DRAFT.')
for rid, layer, what, fr, build, ck, nt in NEW:
    cons, cite = C[ck]
    rows.append(dict(id=rid, layer=layer, what=what, cut13=None, final=fr, timing='review gap', words='', driver='',
                     current_build=build, verdict='shortcut', right_way=cons, citation=cite, notes=nt + (f'; source {REV}' if nt else f'source {REV}'),
                     dump_confirms=True, cut13_verdict=None))

items = [
 ('I01', 'Workshop set', 'set', '~650 meshes frozen duplicate of Unit 1 workshop (Atelier room 390, CRT 173, brush pot 42, bench...), no library links', 'shortcut', 'set'),
 ('I02', 'LANGUAGE MODELS sign', 'set', 'opening/stage.py copy (Cut 14), visible f1-9 of the push', 'shortcut', 'set'),
 ('I03', 'Dictionary (closed) + closing hinge', 'set', 'Local duplicate (Dictionary root 14 + B008 closing hinge 22 objects)', 'shortcut', 'dict'),
 ('I04', 'Unit 1 leftovers (B001 Words, B002 English, B003, B004 prompt card, B006, B007 lamp/back bench)', 'set', 'Present in file, hidden by scale/hide_render; off screen all unit', 'shortcut', 'set'),
 ('I05', 'Tray card (cream tray, overhead)', 'set', 'Ceramic tray from duplicated set', 'shortcut', 'set'),
 ('I06', 'Number row (line, datums, pins, printed 2/4/8, warm-focus glows)', 'props', 'B009 | Number row: 15 empties, 16 meshes, 3 text; built by calipers.py/sizeguide.py in the shot', 'shortcut', 'props'),
 ('I07', 'ID cards canoe/yacht/galleon (Transparent carrier)', 'labels', '19 empties, 54 meshes, 8 text, 8 curves; boat illustrations as meshes; plaques Lora. "galleon" label ~23-24 px vs 20 px standard (FAIL)', 'shortcut', 'props'),
 ('I08', 'Counter "4" + name tag (brass eye, linen loop) + Fit-the-eye socket', 'props', 'local meshes, B010/B011', 'shortcut', 'props'),
 ('I09', 'Folding brass rule + "twice" token + keeper + hinge', 'props', 'B013 | Folding rule: 13 empties, 248 meshes, 2 text', 'shortcut', 'props'),
 ('I10', 'Trade cards galleon/yacht/canoe + "anything" plaque', 'labels', 'B013 | Interchangeable cards: 16 empties, 66 meshes, 8 text', 'shortcut', 'props'),
 ('I11', 'Setting tool (composing tip)', 'props', 'B015 | Composing tip', 'shortcut', 'props'),
 ('I12', 'Ink link 4->8', 'stroke', 'B015 | 4 to 8: 11 objects grown by scale', 'shortcut', 'stroke'),
 ('I13', 'Walnut cover', 'props', 'B016 | Walnut cover: 58 meshes', 'shortcut', 'props'),
 ('I14', 'Size rail: rank cards, stops 1-3, SIZE guide (smaller/SIZE/larger)', 'props+labels', '02.03 origin 53 objects + Stop1-3 + Qualitative size 15. SIZE guide: "smaller"/"larger" lowercase, oversized vs 16 px CAPS (FAIL)', 'shortcut', 'props'),
 ('I15', 'Arrow "Right means larger"', 'arrow', 'B016 | Right means larger: 3 empties, 14 meshes', 'shortcut', 'arrow2d'),
 ('I16', 'Era ticket "c. 1600" + bookmark', 'labels', 'B017 | Era ticket 42 objects; B020 | Era bookmark. "c. 1600" 26 px (PASS, floor 24 px)', 'shortcut', 'props'),
 ('I17', 'Groove sheen, direction wings, carriage jaw, witnesses', 'props', 'B017/B018 objects', 'shortcut', 'props'),
 ('I18', 'Recall tag (second counter + tag)', 'props', 'B019 | Recall the tag 32 objects', 'shortcut', 'props'),
 ('I19', 'Order register + brass reader + read marks', 'props', 'B019 | Order register 43 objects', 'shortcut', 'props'),
 ('I20', '"Other words" book + oak/key folios + size keeper', 'props', 'B020 | Other words 35 + Keep size 7', 'shortcut', 'props'),
 ('I21', '[8] first-coordinate tag', 'labels', 'B021 | first coordinate 3 objects', 'shortcut', 'props'),
 ('I22', 'Camera | Wide -> Tray', 'camera', '59 per-frame keys, static after f59', 'shortcut', 'cam'),
 ('I23', 'Light (Window wash) + world', 'look', 'local light; must equal Unit 1 workshop light (environment rule)', 'shortcut', 'set'),
 ('I24', 'Render route', 'render', 'custom C++ fast rasterizer over Cycles plates (PIPE-UNIFY); 2nd view layer + compositor for dissolves', 'shortcut', 'fade'),
 ('I26', 'Clear plate copies + 2nd view layer + compositor blend', 'render', '297 duplicate objects (one per Cut-13 faded object), 297 colour + 297 hide_viewport + 297 hide_render curves, view layer "Under the prints" (both layers enabled), compositor Mix Fac 326 keys f50-2457 in 18 change intervals (326 frames). SUPERSEDED-BY U2-INV-FADES-18 for which intervals change pixels (INV-U2 dump correction: not only the walnut roll)', 'shortcut', 'cleanup'),
 ('I25', 'Audio (13 takes + u2-score run)', 'sound', 'kit audio reproduces u2-v1 mix/bed sample-identical (U2-AUDIO done)', 'right', None),
]
item_rows = []
for iid, name, layer, build, verdict, ck in items:
    cons, cite = C[ck] if ck else ('kit/audio.build_unit_audio (done)', 'U2-AUDIO proof u2-audio-kit.json')
    if iid == 'I24': cons = 'Full Cycles Unit 1 preset, one view layer (fades.py), resumable PNGs, evaluated-state reuse (RENDER-ROUTE.md)'; cite = 'U2-RENDER-ROUTE + U2-DISSOLVE-RESEARCH; One production method (Hadi Dec 24 23:33)'
    item_rows.append(dict(id=iid, item=name, layer=layer, current_build=build, verdict=verdict, right_way=cons, citation=cite))

item_rows.sort(key=lambda i: int(i['id'][1:]))

# ---------- density / narration balance: ONE method for both units (pixel stills + F-curve onsets, U2-PACING-DENSITY) ----------
P = json.load(open(OUT + 'pacing/pacing.json'))
def unit_summary(u):
    x = P[u]; st = max(x['stills'], key=lambda s: s['seconds'])
    return dict(frames=x['frames'], seconds=x['seconds'], onsets=x['n_onsets'], onsets_per_10s=x['onsets_per_10s'],
                moving_share=x['moving_share'], longest_still_s=x['longest_still_s'], longest_still_frames=[st['first'], st['last']],
                longest_still_words=st['words'], max_concurrent=x['max_concurrent'], longest_ge3_s=x['longest_ge3_s'],
                share_ge3=round(x['frames_ge3_concurrent'] / x['frames'], 3),
                emphasis=dict(on_time=x['emphasis_on_time'], generic=x['emphasis_generic'], none=x['emphasis_none'], total=x['emphasis_total']))
density = dict(method='stills from pixels on both shipped MP4s (mean frame diff <= 0.02 at 160x90 grey); onsets from F-curves (Unit 2 rerun on the FIX1 dump in INV-U2: 83 onsets, 9.06/10 s, emphasis 31/14/1 unchanged, longest >=3-motion run 0.93 s B009; draft had 84 / 9.17 / 0.90 from remapped Cut-13 curves); emphasis on_time = onset -31..+15 f OR emphasis already active on the word',
               unit1=unit_summary('unit1'), unit2=unit_summary('unit2'), flags=P['flags'],
               emphasis_words={u: [dict(beat=e['beat'], word=e['word'], frame=e['frame'], t=e['t'], status=e['status'],
                                        matched=e.get('matched'), offset_f=e.get('onset_offset_f')) for e in P[u]['emphasis']] for u in ('unit1', 'unit2')},
               per_beat={u: [dict(beat=b['beat'], frames=[b['first'], b['last']], seconds=b['seconds'], onsets=b['onsets'],
                                  onsets_per_10s=b['onsets_per_10s'], moving_share=b['moving_share'], longest_still_s=b['longest_still_s'],
                                  max_concurrent=b['max_concurrent'], text=b['text']) for b in P[u]['beats']] for u in ('unit1', 'unit2')},
               note='Replaces the INV-U2-DRAFT row-count method (Cut-13 Unit 1 rows vs FINAL Unit 2 rows), which compared different methods and timelines.')

cnt = collections.Counter(r['verdict'] for r in rows)
icnt = collections.Counter(r['verdict'] for r in item_rows)
SCORE = [
 ('Every picture change maps to a row', 10, 9, 'INV-U2-2 identity trace: 962/962 dump change intervals map to a row naming their object (expanded descendants+materials); timing rows asserted in pixel-still spans. Not 10: some driver identities are manual lists from the apply log, and timing rows are narration holds inside stills, not still extents'),
 ('Every animated curve read', 10, 9, 'FIX1 dump read in full: 1,886 curves; forward 105/105 rows (claimed channel, exact overlap), backward 962/962 intervals, 0 uncovered (INV-U2-2). Not 10: flat/dead curves and Clear intervals are counted by construction rows, not traced per interval; audio is outside the dump'),
 ('v1 changes (C1-C12, FINAL fixes, FA-J22) applied, frames checked', 10, 9, '18 moved rows agree with changes-log; arrow row now shows FINAL and FIX1 frames separately'),
 ('Construction facts right (exits, fades, flights)', 10, 9, 'dump-confirmed exits/flights/snap; fade scope resolved by U2-INV-FADES-18 (1 real fade f1453-1468, 16 leftovers, 1 no-op; reviewed right way)'),
 ('Verdict + right way + citation on every row/item', 10, 10, '0 unsure'),
 ('Hidden/leftover data as own rows', 10, 9, 'Clear plates, dead curves, scale-hide gap, per-frame bounces now rows; Unit 1 leftovers one item'),
 ('Label/arrow standards measured', 10, 6, 'galleon, c. 1600, SIZE guide measured; canoe/yacht/rank labels and arrow head size not yet'),
 ('Motion grammar measured (apex, grow, collisions)', 10, 7, '11 flight rises measured; grow-from-dot spot-checked on one flight; one collision found by eye, others need the dump'),
 ('Density with one method on both units', 10, 9, 'stills pixel both units; Unit 2 onsets rerun on FIX1 curves (83, 9.06/10 s)'),
 ('Emphasis listed word by word', 10, 9, '18 + 46 words; window rule stated incl. already-active; P8 focus ring corrected (present f1751, no fade)'),
]
score = sum(s[2] for s in SCORE)
out = dict(job='INV-U2', redo='INV-U2-DRAFT-FIX + INV-U2 dump confirmation', made='2026-12-25 ~02:35 EST; corrected ~02:50 EST; confirmed against FIX1 dump 2026-12-25 ~05:30 EST (INV-U2-CONFIRM.json)',
           reference='Picture-02-FIX1.blend (accepted dump unit2-build/dump, sha unchanged, acceptance PASS with 18 out-of-dump Fac intervals)',
           frames=2748, items=item_rows, animation_rows=rows, counts=dict(rows=len(rows), row_verdicts=cnt, item_verdicts=icnt),
           density=density, completeness=dict(score=score, rubric=SCORE, previous_claim=85, review_score=73))
json.dump(out, open(OUT + 'INVENTORY-DRAFT.json', 'w'), indent=1, default=list)
print(len(rows), cnt, icnt, 'score', score)

# ---------- markdown ----------
def esc(x): return str(x).replace('|', '\\|')
bykey = collections.Counter()
for r in rows:
    for k, (cons, _) in C.items():
        if r['right_way'] == cons: bykey[k] += 1
L = []
A = L.append
A('# Section Zero · Unit 2 · Inventory draft (INV-U2-DRAFT, corrected by INV-U2-DRAFT-FIX)\n')
A('List first, never build directly (Hadi, Dec 25, 2026 02:17). Every item and animation in Unit 2, how it is built now, and the right-way construction with the Unit 1 kit. Made without Blender while Unit 1 renders; the FIX1 dump (INV-U2-DUMP, first Blender session after the render) confirms it in INV-U2.\n')
A('**Corrected Dec 25, 2026 (~02:50 EST)** from the independent review `REV-INVENTORY-DRAFT.md` (verdict on the first draft: shortcut, 0 row verdicts overturned). What changed: exits are 2-key shrinks (right motion) with a scale-hide gap and leftovers; only the walnut roll still fades; density redone with one pixel method on both units; emphasis listed word by word; label sizes measured; 7 of 11 flights miss the apex (2 corner drops, 1 collision); per-frame bounces, Clear plates, dead curves and the size-guide words are now their own rows; the arrow row shows shipped FINAL vs FIX1 frames.\n')
A('- Reference: `unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend` = locked FINAL + FA-J22/23/27. Shipped: `unit2-final/Unit-02-FINAL.mp4`, 2,748 frames, 91.6 s.')
A('- Sources: the Dec 23 inventory of Cut 13 (98 rows; every animated curve read, every frame-to-frame change explained, 0 unexplained), the Cut-13 scene dump (1,591 objects, 1,867 curves), v1 apply log (flights, exits, pauses), changes log, audio takes, cue sheet, the shipped film (contact sheet `stills/contact-final.jpg`, review frames `rev-draft/`), and the pacing measurement `pacing/pacing.json`.')
A('- Frames below are FINAL frames (Cut-13 frames mapped through v1\'s pause edits, v1 flight/exit frames, holds from pixel stills). The arrow exit (U2-69) also lists its FIX1 frames, which were never rendered.\n')
A('## 1. Totals\n')
A('| What | Count |\n|---|---|')
A(f'| Top-level items | {len(item_rows)} |')
A(f'| Animation rows | {len(rows)} (98 from Cut 13 + {len(rows) - 98} added from the review) |')
A('| Objects in scene (FIX1 dump, INV-U2) | 1,591 (1,294 mesh, 155 empty, 89 text, 51 curve, 1 camera, 1 light) |')
A('| Animated curves (FIX1 dump, INV-U2) | 1,886: 594 colour, 594 hide_render, 297 hide_viewport (all Clear plates), 243 scale, 84 location, 64 material-node, 9 rotation, 1 compositor Mix Fac (326 keys, 18 intervals) |')
A('| Faded objects in Cut 13 / their Clear plate copies | 297 / 297 (594 objects in all, not "594 copies") |')
A('| Alpha curves that still vary (FIX1) | 29 walnut parts f1453-1468; 268 flat at 1.0. Compositor Mix Fac still changes in 18 intervals (326 frames) — which change pixels is U2-INV-FADES-18 (supersedes the old "only walnut fades" claim) |')
A('| Linked libraries | 0 (everything local) |')
A(f'| Item verdicts | right {icnt["right"]} · shortcut {icnt["shortcut"]} · unsure 0 |')
A(f'| Animation-row verdicts | right {cnt["right"]} · shortcut {cnt["shortcut"]} · unsure 0 |\n')
A('Why so many shortcuts: the motion is mostly right (Unit 1 arcs and bounces, per-asset exits, 2-key shrinks). Construction is what is wrong, and the same faults repeat:\n')
A('| Construction fault | Rows | Right way (Unit 1 kit) |\n|---|---|---|')
labels_ = {'pop': 'Absence by scale 1e-5 (no hide_render)', 'flight': 'Flights and bounces keyed every frame, linear (apply_u2v1.py); 7 miss the apex', 'shrink': 'Exit shrink right (2 keys) but renderable at scale 1e-5 after it; leftover curves/plates', 'matswitch': 'Colour switch keyed on per-object duplicate materials', 'stroke': 'Drawn lines grown by object scale', 'path': 'Per-frame or duplicated-per-object path keys', 'sweep': 'Sheen/glint absence by scale', 'arrow2d': 'Arrow absence by scale', 'cam': 'Camera keyed every frame', 'fade': 'Alpha fade via Clear plate copies + 2nd view layer (walnut only)', 'hold': 'Holds (right)', 'label': 'Label text not on style B', 'cleanup': 'Dead data left in the file (Clear plates, flat curves)'}
for k, n in bykey.most_common():
    A(f'| {labels_.get(k, k)} | {n} | {C[k][0][:150]} |')
A('')
A('## 2. Top-level items\n')
A('| ID | Item | Layer | Built now | Verdict | Right-way construction | Source |\n|---|---|---|---|---|---|---|')
for i in item_rows:
    A(f"| {i['id']} | {esc(i['item'])} | {i['layer']} | {esc(i['current_build'])} | **{i['verdict']}** | {esc(i['right_way'])} | {esc(i['citation'])} |")
A('')
A('## 3. Animation rows (FINAL frames)\n')
A('Dump column: Y = INV-U2 must confirm frames/keys on the FIX1 dump; N = already measured in the Cut-13 dump and unchanged by v1.\n')
A('| ID | Layer | What | Frames | Words | Built now | Verdict | Right way | Dump |\n|---|---|---|---|---|---|---|---|---|')
for r in rows:
    fr = f"{r['final'][0]}–{r['final'][1]}" + (f" (FIX1 {r['fix1'][0]}–{r['fix1'][1]})" if r.get('fix1') else '')
    A(f"| {r['id']} | {r['layer']} | {esc(r['what'])} | {fr} | {esc(r['words'][:60])} | {esc(r['current_build'])}{(' — ' + esc(r['notes'])) if r['notes'] else ''} | **{r['verdict']}** | {esc(r['right_way'][:110])} | {'Y' if r['dump_confirms'] else 'N'} |")
A('')
A('Citations per right-way construction:\n')
for k, (cons, cite) in C.items(): A(f'- **{labels_.get(k, k)}** → {cite}')
A('')
A('## 4. Density and narration balance (stills from pixels, onsets from F-curves; Unit 2 onsets rerun on the FIX1 dump)\n')
A('Method: ' + density['method'] + '. Same script, same thresholds, both shipped films (`pacing/PACING.md`, self-test 5/5). ' + density['note'] + '\n')
d1, d2 = density['unit1'], density['unit2']
A('| Measure (whole unit) | Unit 1 (approved) | Unit 2 (shipped v1) |\n|---|---|---|')
A(f"| New visual events (onsets) per 10 s | {d1['onsets_per_10s']} ({d1['onsets']} in {d1['seconds']} s) | {d2['onsets_per_10s']} ({d2['onsets']} in {d2['seconds']} s) |")
A(f"| Share of frames with visible change | {round(d1['moving_share']*100)}% | {round(d2['moving_share']*100)}% |")
A(f"| Longest still | {d1['longest_still_s']} s (f{d1['longest_still_frames'][0]}–{d1['longest_still_frames'][1]}, \"{d1['longest_still_words']}\") | {d2['longest_still_s']} s (f{d2['longest_still_frames'][0]}–{d2['longest_still_frames'][1]}, \"{d2['longest_still_words']}\") |")
A(f"| Most simultaneous motions | {d1['max_concurrent']} | {d2['max_concurrent']} |")
A(f"| Frames with 3+ motions | {round(d1['share_ge3']*100,1)}% | {round(d2['share_ge3']*100,1)}% |")
A(f"| Longest run of 3+ motions | {d1['longest_ge3_s']} s | {d2['longest_ge3_s']} s (B009 \"Say canoe\", flag P1) |")
A(f"| Named words with emphasis on time | {d1['emphasis']['on_time']} of {d1['emphasis']['total']} (generic {d1['emphasis']['generic']}, none {d1['emphasis']['none']}) | {d2['emphasis']['on_time']} of {d2['emphasis']['total']} (generic {d2['emphasis']['generic']}, none {d2['emphasis']['none']}) |\n")
A('Number check: the review quoted Unit 2 at 9.93 onsets per 10 s; `pacing.json` holds **9.17** (84 onsets in 91.6 s). 9.93 appears in pacing only as beat B019\'s length in seconds, so 9.17 is used here. Unit 1 8.41 and both longest stills (3.47 s, 3.10 s) agree with the review.\n')
for u, nm in (('unit1', 'Unit 1'), ('unit2', 'Unit 2')):
    A(f'**{nm} per beat**\n')
    A('| Beat | Frames | s | Onsets | /10 s | Moving | Longest still s | Max simultaneous | Narration |\n|---|---|---|---|---|---|---|---|---|')
    for b in density['per_beat'][u]:
        A(f"| {b['beat']} | {b['frames'][0]}–{b['frames'][1]} | {b['seconds']} | {b['onsets']} | {b['onsets_per_10s']} | {round(b['moving_share']*100)}% | {b['longest_still_s']} | {b['max_concurrent']} | {esc(b['text'][:80])} |")
    A('')
A('### Emphasis, word by word\n')
A('Status: on_time = a motion starts 31 frames before to 15 frames after the word (a flight lands on it), OR an emphasis interval is already active on the word (that is how B016 "larger." f1655 is on_time at onset offset -34: Growing head 1621-1661 is active); generic = only general motion nearby; none = nothing.\n')
for u, nm in (('unit1', 'Unit 1'), ('unit2', 'Unit 2')):
    A(f'**{nm}**\n')
    A('| Beat | Word | Frame | Time s | Status | Matching motion | Offset f |\n|---|---|---|---|---|---|---|')
    for e in density['emphasis_words'][u]:
        A(f"| {e['beat']} | {e['word']} | {e['frame']} | {e['t']} | {e['status']} | {esc(e['matched'] or '—')} | {'' if e['offset_f'] is None else e['offset_f']} |")
    A('')
A('### Balance verdict\n')
A('- **Keep the locked density; the rebuild changes construction, not pacing.** On one method Unit 2 runs 9.2 onsets per 10 s against Unit 1\'s 8.4, the same share of moving frames (46% vs 48%), the same peak of 4 simultaneous motions, and a longest still of 3.10 s against Unit 1\'s 3.47 s, which ends in B020\'s question pause. Hadi locked this timing after watching it.')
A('- **One too-busy stretch, P1:** B009 \"Say canoe is\" f41–67 has 3–4 motions for 0.90 s (Unit 1\'s longest is 0.53 s). The fix is already in U2-SPEC\'s note: retime the number-row build to start on \"number\" (f15), same durations.')
A('- **Emphasis:** Unit 2 lands 31 of 46 named words on time against Unit 1\'s 15 of 18. U2-PACING-DENSITY judged the 14 generic words acknowledged by the thing being said, and \"canoes?\" (f1018) quiet by the rhetorical-question standard. This is listed per word above for Hadi to judge after watching; nothing is changed on our own. P8 (\"galleon\" f1713) corrected by the dump: Focus ring belongs to the era group (parent Era | compass) but has NO fade-in (alpha flat 1.0, hide_render off f1750-1751, present f1751 = +38 f, outside the window), so it does not acknowledge the word; spec adds one reused warm-focus pulse on the galleon card at f1713.')
A('- **Visible motion fixes that are objective, not taste:** the 7 flights under the 80 px apex (2 corner drops, 1 collision) and the label sizes. These go into U2-SPEC because the standard decides them.')
A('- **Rule for the rebuild:** the GEN reproduces these rows\' frames exactly, apart from intended differences listed in U2-COMPARE (construction, flight apex/origin fixes, label sizes, P1 retime, per-surface walnut fade). No other animation is added or removed without Hadi.\n')
A('## 5. Findings that change other Unit 2 jobs\n')
A('1. **Fades (superseded-by U2-INV-FADES-18):** only 29 alpha curves still vary (walnut parts f1453-1468), BUT the compositor Mix Fac changes in 18 intervals f50-2457 (326 frames) and the Clear copies render in the enabled Under-the-prints layer. Which intervals change pixels, and the per-interval fade list for the build, is U2-INV-FADES-18; rows I26/U2-58/U2-101 are marked superseded-by it. Clear plates, 2nd layer, compositor and 268 flat alpha curves are deletions in the GEN either way.')
A('2. **Exits (U2-SPEC):** keep the 2-key shrinks (right motion). Add keyed Constant hide_render at the shrink end frame via `asset_place.add_presence` (KIT-PRESENCE-UNIFY), which closes the 1–11 frame scale-hide gap (U2-99).')
A('3. **Flights (U2-SPEC):** sparse Bezier keys (Unit 1 B001 pattern) for all 11 flights and their bounces, proven within 1e-5 of FIX1 on every frame by the round trip, except the 7 flights under the 80 px apex: those get a per-asset origin and a world-space Z apex that stays in frame (U2-12, 38, 40, 41, 60, 62, 64), which also removes the corner drops and the yacht collision (U2-103). These are intended differences in U2-COMPARE.')
A('4. **Labels (U2-SPEC):** boat names to 20 px (\"galleon\" now ~23–24 px; measure canoe/yacht and rank cards in the dump); size guide \"SIZE\"/\"smaller\"/\"larger\" to CAPITALS 16 px in axis colour (U2-104); \"c. 1600\" passes at 26 px.')
A('5. **Scale-hide is the dominant fault** on pops: every row using scale 1e-5 for absence gets add_presence; G-SCALEHIDE has to pass on all 2,748 frames.')
A('6. **Galleon group:** card, stop 3 and era ticket carry the same keys three times. One group control carries them (same verdict as J10).')
A('7. **Colour switches:** six rows key nodes in per-object duplicate materials; they become one library material plus an object property (Unit 1 CRT pattern).')
A('8. **Grid:** Unit 2 names no origin in its narration (\"first coordinate\" is only the last line), so the story decision is no grid in Unit 2; REV-INV-U2 confirms. **Arrows:** flat 2D on the tray card is allowed; head size still to measure.')
A('9. **Unit 1 leftovers** (B001–B008 objects) sit hidden in the file; the linked set plus the dictionary rest pose replace them, and the GEN must not carry them.\n')
A('## 6. Dump confirmation (INV-U2, 2026-12-25) — evidence in INV-U2-CONFIRM.json, script confirm_dump.py\n')
A('Identity trace (INV-U2-2, after REV-INV-U2 shortcut on the time-only proof): 25 of 26 items present in dump data (I24 by scene-settings evidence; I25 audio excluded — sequencer empty, U2-AUDIO proof stands, empty proof never passes). Forward: 105/105 rows trace to identified objects/materials (drivers expanded to descendants + materials) with a claimed-channel interval overlapping the row frames exactly; timing rows asserted inside recomputed pixel-still spans; construction rows by their counted defects. Backward: 962/962 change intervals (944 non-Clear object/material + 18 compositor Fac) map to a row naming their identity, 0 uncovered; exit-group hide_render toggles after the shrink map to U2-99 (202), flight bounce tails to U2-102, Fac to U2-101; 1,005 Clear-copy intervals counted under U2-101. Known-bads rejected: empty proof, rows U2-03/U2-17/U2-105 shifted +30 f, a fake interval on an unlisted object, timing rows U2-28/U2-46 shifted +30 f (37 of 94 forward rows still pass +30 f because their intervals are long — listed in INV-U2-CONFIRM.json). Corrections applied above: curve/object counts, 268 flat alpha, walnut fade f1453-1468, 18 Fac intervals superseded-by U2-INV-FADES-18, era bounce tail to f1786, focus-ring P8, density heading + pacing rerun on FIX1 curves (83 onsets, 9.06/10 s), stutter fast launches, new row U2-105 (number-row snap). Still not measurable from the dump alone: canoe/yacht/rank label px and arrow head px (no geometry bounds in dump).\n')
A('- Frames of every row tagged Y, and the 6 pixel-measured hold spans.')
A('- That FIX1 still holds the 297 Clear plates, the flat alpha curves and the hide_render keys at the old fade ends (this draft infers it from the Cut-13 dump + apply_u2v1.py).')
A('- The 2-key shrink curves and per-frame flight/bounce keys, and the FA-J22 arrow keys (hold to f1697, hidden f1712).')
A('- Canoe/yacht/rank label pixel sizes, the arrow head size, grow-from-dot on every flight, and any other flight-path overlaps besides f1573.')
A('- That the P8 focus ring belongs to the galleon/era group; the canoe-blink and reader fixes (stale-key audit).\n')
A(f'## 7. Completeness score: {score} / 100\n')
A('First draft claimed 85; the review scored it 73. Rescored after the corrections, by criterion (10 points each):\n')
A('| Criterion | Score | Why |\n|---|---|---|')
for nm, mx, sc, why in SCORE:
    A(f'| {nm} | {sc}/{mx} | {why} |')
A('')
open(OUT + 'INVENTORY-DRAFT.md', 'w').write('\n'.join(L) + '\n')
