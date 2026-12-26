"""U3-SPEC-FILL-PREP: generate SPEC-FILL-MAP.md + spec-fill-map.json from spec/TODO-FILL.tsv.

Every one of the 128 fill markers gets exactly one row: exact source (file/channel/path as the
dump scripts actually write them), transform, and the check that proves the filled value.
Asserts: TSV rows == marker values in spec JSON (minus 16 _status prose mentions) == map rows.
Read-only on spec/; writes only the two map files. No Blender.
"""
import json, glob, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, 'spec')

# Source shorthands (exact files the dump session writes; see run_u3_dump.sh)
DUMP = 'dump/dump-v6.json'          # dump_build.py build-method dump
KEYS = 'dump/keys-v6.json'          # NOT written by run_u3_dump.sh: unit1-fix2/read_keys.py (pure Python)
EVAL = 'dump/v6.json+v6.{mw,col,pres,ch}'  # gen_proof_dump.py evaluated, every frame
EXTRAS = 'dump/extras-v6.json'      # dump_u3_extras.py
SDNA = 'SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent)'
CHK = 'check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned'
DRY = 'kit/dryrun_build.py on filled spec'
RT = 'roundtrip compare vs v6 eval dump (judged, never exempted)'

# path -> (source, transform, proof)
M = {}
def r(path, source, transform, proof=CHK):
    assert path not in M, path
    M[path] = dict(source=source, transform=transform, proof=proof)

# INDEX (fill LAST: hashes/counts of the filled spec)
r('INDEX.json.reference.sha256', 'v6 .blend file', 'sha256 full hex; must equal run_u3_dump.sh REF_SHA a61a5be8… and v6-acceptance.json sha', 'check_dump acceptance PASS with same sha')
r('INDEX.json.inputs.unit3-build/dump/dump-v6.json', DUMP, 'hash16 = sha256(file bytes)[:16] (extract_spec.sha)')
r('INDEX.json.inputs.unit3-build/dump/keys-v6.json', KEYS, 'hash16 after read_keys run')
r('INDEX.json.inputs.unit3-build/spec/sets.json', 'spec/sets.json after fill', 'hash16, computed after sets fill, before INDEX')
r('INDEX.json.inputs.unit1-final/work/snd/03/strips.json', 'unit1-final/work/snd/03/strips.json', 'hash16 at fill time (provenance only; takes come from v6 sequencer, row sound.mix.takes)')
r('INDEX.json.counts.objects', DUMP + ' counts.objects / len(objects)', 'copy int; cross-check counts dict')
r('INDEX.json.counts.kept', 'DERIVED: counts.objects - deleted groups (assets/layout classification)', 'arithmetic after classification; kept+deleted=objects', CHK + '; ' + DRY)
r('INDEX.json.counts.groups', 'DERIVED: assets.json.groups classification', 'per-group member counts; sum = kept')
r('INDEX.json.counts.anim_channels', 'DERIVED: len(anim.json.channels) after fill', 'count')
r('INDEX.json.counts.static', 'DERIVED: len(anim.json.static) after fill', 'count')
r('INDEX.json.counts.look', 'DERIVED: len(look.json.params) after fill', 'count')
r('INDEX.json.counts.decimated_channels', 'DERIVED: sparse_keys decimation pass over anim channels', 'count channels decimated (kit/sparse_keys, tol 1e-5, U2 precedent)')
r('INDEX.json.counts.hide_objects', 'DERIVED: u3-hide-render.json.objects', 'count keys')
r('INDEX.json.counts.always_visible', 'DERIVED: u3-hide-render.json.always_visible', 'len')
r('INDEX.json.counts.always_hidden', 'DERIVED: u3-hide-render.json.always_hidden', 'len')
r('INDEX.json.counts.delta_objects', DUMP + ' objects + ' + SDNA, 'objects with nonzero delta loc/rot or delta scale != 1 (extract_spec delta list)')

# anim
r('anim.json.channels', KEYS + ' actions{} + ' + DUMP + ' owner map (object/data/shape-key/material/compositor anim.action)', 'every animated channel in Unit 2 channel schema; per-frame baked runs -> sparse Bezier (kit/sparse_keys decimate_baked tol 1e-5); flat colour-alpha -> static', CHK + '; ' + RT)
r('anim.json.static', KEYS + ' flat channels', 'channels constant over 1..4084 -> static values dict', CHK + '; ' + RT)
r('anim.json.delta_objects', SDNA, 'delta loc/rot/scale per object where nonzero', CHK) if False else None

# arrows
for i in (0, 1):
    r(f'arrows.json.history_axis[{i}].shaft_d', 'GEOMETRY GAP: no mesh dimensions in any dump output; ' + SDNA + ' mesh bbox of rod object (named in history_axis_placement) x world scale from ' + EVAL + ' mw', 'rod diameter = bbox cross-section x evaluated scale at a settled frame; audit expects ~0.014', 'arrow_pair.check_unit_arrows (head_dims tie); ' + CHK)
    r(f'arrows.json.history_axis[{i}].length', 'DERIVED: history_axis_placement start/end (below) + head extent', '|end-start| of rod+head in world units', 'arrow_pair.check_unit_arrows; ' + CHK)
    r(f'arrows.json.history_axis[{i}].surface_z', 'DERIVED: sets.json.tray.top_z (same fill)', 'copy tray top z under history axis', 'arrow_seat seat check (lowest cone point >= surface_z); ' + CHK)
for nm in ('B023 EARLIER', 'B023 RECENT'):
    for end in ('start', 'end'):
        r(f'arrows.json.history_axis_placement.{nm}.{end}', EVAL + f' mw translation of rod/head objects for {nm} at settled frame; names from ' + DUMP + ' objects[]', 'world XYZ of rod tail (start) / head tip (end); axis direction = end-start', CHK + '; ' + RT)
r('arrows.json.map_arrows.items', DUMP + ' objects[] Arrowhead*/rod census + ' + EXTRAS + ' arrows{} (scale_keys, world_scale_runs, parent, presence) + ' + EVAL + ' mw', 'EXPAND one TODO string -> list of records, each exactly arrow_seat.SPEC_KEYS {id, shaft_d, length, surface_z, clearance, head, sizing, overlap}: shaft_d/length as history_axis rows (geometry gap applies), surface_z = tray.top_z under boats, overlap null or {factor, mode, source, timing} per overlap_episodes; every tray arrow once (boats, canoe/kayak, houseboat/speedboat, three centre)', 'arrow_pair.check_unit_arrows single entry point; consumers staged keyset set-equal; ' + CHK)
r('arrows.json.overlap_episodes', 'DECISION + measurement: ' + EVAL + ' mw head world positions/sizes (world-space overlap test) + ' + EXTRAS + ' arrows scale_keys (v6 shrink factors canoe/kayak x0.904, houseboat/speedboat x0.612)', 'keep a shrink only where heads overlap in WORLD space; factor/mode/timing declared per episode; thinner-only heads is Hadi taste Q4 (~1:48) — do not decide silently', 'world_sizing overlap tie in check_unit_arrows; Hadi verdict on Q4 recorded')

# assets
r('assets.json.groups', DUMP + ' collections[] + objects[].collections/lib + presence (' + EVAL + ' pres/mw)', 'classify collections -> u3_props:<collection> {collection, members}; set-library members excluded via kit/blend_census census of workshop_set.blend (U2 precedent); never-visible leftovers deleted by name', CHK + '; ' + DRY + '; U3-ASSETS extraction census')
r('assets.json.animated_root', DUMP + ' objects[] anim/parent census', 'name the animated root object(s) per group schema (Unit 2 shape)')
r('assets.json.label_rescale', 'DERIVED: label census size / layout scale per Ink label', 'declare exactly per label (U2-LABEL-SIZES lesson); census from kit/blend_census on u3_props after U3-ASSETS', 'check_expect label-rescale bounds; ' + CHK)
r('assets.json.desk_words', EVAL + ' pres for desk-word objects, any frame 1..4084', 'none visible -> Unit 2 omit block {job, decision:omit, library:kit/assets/desk_words.blend, how, words:{}}; else Unit 1 declaration', 'check_expect.desk_words_plan refuses missing block; ' + CHK)
r('assets.json.unit2_props_carryover', EVAL + ' pres/mw f1 + shrink-away span (pre-retime f72-96 -> fresh frames) + ' + DUMP + ' objects[]', 'list Unit 2 props/plaques present at f1; link from unit2-build/assets/u2_props.blend, never re-extract', CHK + '; ' + DRY)

# boats_map
r('boats_map.json.boats', 'DECISION/story: c1 true-map XY from ' + EVAL + ' mw boat positions at settled map frame, re-derived from story angle/length (equal where story says equal); NO camera input', 'list {boat, angle_deg, length} per boat; XY = tray origin + angle x length on tray plane; radial() camera compensation deleted (P5a)', 'boats_map AST/import no-camera check; camera reframe row; ' + RT)

# camera
r('camera.json.object', DUMP + ' scene.camera', 'copy name')
r('camera.json.data', DUMP + ' objects[scene.camera].data {name,lens,sensor,type,clip,shift,dof}', 'copy dict (data_info CAMERA branch)')
r('camera.json.rig.moves[0].frames', KEYS + ' camera object action location/rotation channels', 'move span where camera channels change (pre-retime 84-169 is NOT the answer; fresh v6 frames)')
r('camera.json.rig.moves[1].frames', KEYS + ' camera channels', 'second move span (pre-retime 1314-1385 likewise stale)')
r('camera.json.rig.keys', KEYS + ' camera channels', 'key frames/values feeding the rig fit')
for k in ('controller','prop','start','end','look','target','track','constraint','rail_resolution','camera_rail','aim_rail','dolly_keys','aim_remap_keys'):
    r(f'camera.json.rig.{k}', 'LATER JOB U3-CAM-RIG: fit from ' + KEYS + ' camera channels (fit_cam_rig.py precedent, Unit 2 rig key)', f'copy fitted {k} from U3-CAM-RIG output; not a dump read', 'check_cam_rig-style proof vs eval dump mw camera; ' + CHK)
r('camera.json.rig.reframe_for_map_true_xy', 'DERIVED after boats_map fill: project every boat XY through rig camera at map frames', 'boolean/adjustment: every boat in frame (P5a); if reframe needed it is an intended difference, declared', RT + '; contact sheet viewed')
r('camera.json.proof.worst_px', 'LATER: roundtrip compare GEN vs v6 eval dump', 'worst camera reprojection error px, measured not estimated', RT)

# dictionary
r('dictionary_rig.json.present', EVAL + ' pres for dictionary objects, any frame', 'boolean; agrees with sets rigged_assets.dictionary row')
r('dictionary_rig.json.owners', KEYS + ' actions owner map via ' + DUMP, 'dictionary control owners (DICT | controls root)')
r('dictionary_rig.json.rig', KEYS + ' dictionary control channels', 'rig keys in Unit 2 dictionary_rig schema; shot keys only the controls')

# fades
r('fades.json.groups', DUMP + ' scene.compositor_nodes anim (Mix Fac channels) + ' + KEYS + ' compositor action', 'classify each Mix/dissolve interval like unit2 fades18: real fade / leftover / no visible change; real fades -> kit/fades groups; leaders enter mode=fade (P3)', 'fades classification proof (check_fades precedent); ' + CHK)
r('fades.json.no_gen_fade', 'DERIVED: fades classification above', 'list intervals deliberately given no GEN fade, each with reason')

# intended differences: spans from presence, objects from dump census
diff_src = [
    ('history axis life', 'EARLIER/RECENT rod+head objects'),
    ('each map arrow life', 'map arrow rod/head objects'),
    ('B035 life incl. word slide (pre-retime f3748-3893 stale)', 'B035 tether/word objects'),
    ('whole unit [1,4084]', 'leader/thread objects (shadow off)'),
    ('whole map, boats placed onward', 'boat objects'),
    ('print life from B033 photo', 'photo print object'),
    ('every arrow life', 'all arrow rod/head objects'),
]
for i, (span, objs) in enumerate(diff_src):
    r(f'intended-differences.json.differences[{i}].span', EVAL + ' pres runs (presence = pres==1 and world scale > 1e-3 from mw)', f'frame span(s): {span}; fresh v6 frames only')
    r(f'intended-differences.json.differences[{i}].objects', DUMP + ' objects[] census', f'object name list: {objs}; every name exists in dump')

# layout
r('layout.json.delta_objects', SDNA, 'objects with nonzero delta transforms (same list as INDEX counts.delta_objects source)')
r('layout.json.objects', DUMP + ' objects[] {loc, scale, parent, collections, lib} + ' + SDNA + ' exact rot/delta/parentinv (DUMP has rot_mode only, no rotation values)', 'per kept object {loc, rot, scale, parent, ...} Unit 2 schema; SDNA loc/scale/parent asserted vs dump <1e-6 (extract_spec precedent)', CHK + '; ' + DRY + '; ' + RT)

# leaders
leader_rows = [
    (0, 'speedboat pin/boat', None),
    (1, 'houseboat', 'houseboat word'),
    (2, 'carrack', 'carrack word'),
]
for i, frm, to in leader_rows:
    r(f'leaders.json.items[{i}].from.obj', DUMP + ' objects[] + ' + EXTRAS + ' tethers{} parent', f'name of {frm} object the line anchors to')
    r(f'leaders.json.items[{i}].from.local', EXTRAS + ' tethers runs start (world) + ' + EVAL + ' mw of from.obj at hold frame', 'world attach point -> from.obj local space (inverse mw); constant over life or flag')
    if to:
        r(f'leaders.json.items[{i}].to.obj', DUMP + ' objects[]', f'name of {to} object')
    r(f'leaders.json.items[{i}].to.local', EXTRAS + ' tethers runs end (world) + ' + EVAL + ' mw of to.obj at hold frame', 'world attach point -> word local space (inverse mw)')
    r(f'leaders.json.items[{i}].colour', DUMP + ' materials[line material].diffuse/nodes + objects[].color; cross-check ' + EVAL + ' col', 'line colour RGB(A); state which source won if diffuse != object colour')
    r(f'leaders.json.items[{i}].enter.frame', KEYS + ' line object action (scale/alpha/hide channels) + ' + EVAL + ' pres first-present frame', 'enter start frame, fresh v6')
    r(f'leaders.json.items[{i}].enter.frames', KEYS + ' same channels', 'enter duration frames (fade length)')
r('leaders.json.more_items', DUMP + ' objects[] Leader*|Tether*|*line census + ' + EXTRAS + ' tethers{} (every annotation object, missing Tether.A/B named)', 'EXPAND: append each remaining annotation as a full leader record to items (same fields as items[0..2]); inventory canoe/kayak tethers pre-retime f1700-1989 -> fresh frames; census set-equal, none dropped', 'leader_rig validate_leader_spec per record; census count reconciles; ' + CHK)
r('leaders.json.print.world_size', 'DERIVED: 256x144 px at hold frame -> world W x H from depth/focal (camera.json.data lens/sensor + print depth from ' + EVAL + ' mw)', 'W = 256/1280 * frame width at print depth; H likewise; print is world object, never lens-pinned (P5c/print-world)', RT + '; contact sheet')
r('leaders.json.print.hold_frame', KEYS + ' print object channels + ' + EVAL + ' pres/mw settled span', 'frame where print is at hold size/pose')

# look
r('look.json.params', KEYS + ' material node-tree actions (owner map via ' + DUMP + ' materials[].nodes.anim) + ' + EVAL + ' ch look channels (--look auto discovery)', 'highlight/dim/tint/pulse channels (EARLIER/RECENT tint, SIZE pulses, pulse on both) in Unit 2 look schema', CHK + '; ' + RT)

# render
r('render.json.name', DUMP + ' scene.name', 'copy (strips.json calls it 03 • Plane and direction; dump wins)')
r('render.json.frame_end', DUMP + ' frames[1] / scene frame_end', 'must be 4084; if not, STOP: clean bed + chunk map + acceptance all keyed to 4084')
r('render.json.v6_view_layers', DUMP + ' scene.view_layers', 'copy [[name,use],...] (record of divergent v6 setup)')
r('render.json.v6_compositor', DUMP + ' scene.compositor (use_nodes)', 'copy boolean (divergent fast compositor, replaced by kit)')
r('render.json.camera', DUMP + ' scene.camera', 'copy name; equals camera.json.object')
r('render.json.world', DUMP + ' world {name,color,use_nodes}', 'copy dict')
r('render.json.markers', DUMP + ' scene.markers', 'copy [[name,frame,camera],...]')
r('render.json.v6_cycles', DUMP + ' scene.cycles', 'copy dict, record only (GEN uses kit preset)')
r('render.json.scene_props.lead_frames', DUMP + ' scene.custom_props', 'copy lead_frames value if present; absent -> declared absent, not invented')
r('render.json.scene_props.preceding frames', 'DERIVED arithmetic: Unit 1 1356 + Unit 2 2748 = 4104', 'confirm against joined Units 1-2 deliverable frame count')

# sets
r('sets.json.groups.rigged_assets.dictionary', EVAL + ' pres dictionary any frame (same evidence as dictionary_rig.present)', 'visible -> copy unit2 sets.json dictionary block; else omit key entirely')
r('sets.json.groups.rigid_movers', EVAL + ' mw sign/tray translation over 1..4084', 'do sign/tray move? rest pose = Unit 2 last frame; movers listed with spans or empty')
r('sets.json.tray.top_z', 'GEOMETRY GAP: evaluated tray top needs mesh bbox; ' + SDNA + '/kit blend_census tray mesh max z x ' + EVAL + ' mw tray matrix, sampled under history axis AND under boats', 'top z at both footprints; if planes differ, declare both (audit 0.086 no-dip is pre-retime, re-measure)', 'arrow_seat seat check both footprints; ' + CHK)
r('sets.json.grid.instance.origin', DUMP + ' grid object world_loc + ' + EVAL + ' mw', 'world origin XYZ (audit hub 0.000, verify)')
r('sets.json.grid.instance.size', DUMP + ' grid object scale + ' + EVAL + ' mw column lengths', 'world size of master grid instance')
r('sets.json.grid.instance.appear', KEYS + ' grid object alpha/scale/hide channels + ' + EVAL + ' pres', 'appear frame(s), fresh v6')
r('sets.json.grid.instance.leave', KEYS + ' grid channels + ' + EVAL + ' pres', 'leave frame(s)')
r('sets.json.grid.instance.pulses', KEYS + ' grid pulse channels + locked transcript words at those frames', 'pulse spans + spoken word per pulse (per-grid timing, Hadi grid concept)')

# sound
r('sound.json.mix.frames', DUMP + ' frames[1]', 'frame_end; MUST equal clean bed 4084 (6,534,400 samples); mismatch -> rebuild bed via clean-music/build_units.py 3, never trim/pad', 'audio disposition + bed length equality in check_skeleton')
r('sound.json.mix.takes', DUMP + ' sequencer[] SOUND strips (name,start,end,src) — v6 strips post-retime; strips.json is pre-retime, provenance only', 'takes B021..B036 + B035.1 start frames from sequencer; src files in unit1-final/work/snd/03/', 'kit/audio build proof; word-sync vs transcript')
r('sound.json.mix.gain', DUMP + ' sequencer[] music strip volume', 'copy; expect 1.0 (bed built at final level); !=1.0 is a finding, not a silent fill')
r('sound.json.mix.end_fade', 'SOURCE GAP: dump sequencer has no fade fields (name/type/channel/start/end/src/packed/volume only); ' + SDNA + ' sequencer strip fade_in/fade_out, or add fields to dump_build.py before dump session', 'end fade frames + inclusive/exclusive shape (SPEC-SKELETON-4 flag)', 'audio disposition; joined-audio click/loudness check')
r('sound.json.mix.shutter[0][1]', EVAL + ' pres/mw B033 flash/print first frame + ' + KEYS + ' flash channels', 'sample offset = (flash start frame - 1) x 1600 + 4843 (clean-music/PLAN.md relation); own effect strip, never in bed', 'audio proof; shutter audible at flash frame in draft')

# hide-render
r('u3-hide-render.json.objects', EVAL + ' pres + mw world scale per object per frame', 'presence runs where pres==1 AND world scale > 1e-3 (U2 precedent); per-object run list', CHK + '; ' + RT)
r('u3-hide-render.json.always_visible', 'DERIVED from objects runs above', 'objects present all 4084 frames')
r('u3-hide-render.json.always_hidden', 'DERIVED from objects runs above', 'objects present 0 frames (deletion candidates, cross-check assets classification)')
r('u3-hide-render.json.intended_diff_frames', 'LATER: roundtrip compare', 'frames where GEN intentionally differs (from intended-differences spans, measured)', RT)

# ---- reconcile -------------------------------------------------------------
tsv = [l.rstrip('\n').split('\t') for l in open(os.path.join(SPEC, 'TODO-FILL.tsv'))]
assert all(len(x) == 2 for x in tsv)
tsv_paths = [x[0] for x in tsv]
markers = []
def walk(v, path, file):
    if isinstance(v, str) and 'TODO_DUMP' in v:
        markers.append((file, path, v))
    elif isinstance(v, dict):
        for k, x in v.items(): walk(x, path + '.' + k if path else k, file)
    elif isinstance(v, list):
        for i, x in enumerate(v): walk(x, f'{path}[{i}]', file)
for f in sorted(glob.glob(os.path.join(SPEC, '*.json'))):
    walk(json.load(open(f)), '', os.path.basename(f))
fill = [f'{f}.{p}' for f, p, v in markers if not p.endswith('_status')]
status = [f'{f}.{p}' for f, p, v in markers if p.endswith('_status')]
assert len(fill) == len(tsv_paths) == len(M) == 128, (len(fill), len(tsv_paths), len(M))
assert set(fill) == set(tsv_paths) == set(M), (set(fill) ^ set(M), set(tsv_paths) ^ set(M))
assert len(status) == 16, status
marker_text = {f'{f}.{p}': v for f, p, v in markers}

rows = []
for path, note in tsv:
    rows.append(dict(path=path, tsv_note=note, marker=marker_text[path], **M[path]))

src_class = collections.Counter()
for row in rows:
    s = row['source']
    for tag in ('GEOMETRY GAP', 'SOURCE GAP', 'DECISION', 'LATER', 'DERIVED', KEYS, DUMP, EVAL, EXTRAS, SDNA):
        if s.startswith(tag) or (tag in (KEYS,) and tag in s):
            src_class[tag] += 1
            break
    else:
        src_class['other/file'] += 1

out = dict(
    job='U3-SPEC-FILL-PREP', markers=128, status_prose_mentions=16,
    dump_session_outputs=['dump/dump-v6.json', 'dump/dump-v9.json', 'dump/extras-v6.json',
                          'dump/v6.json', 'dump/v6.mw.f32', 'dump/v6.col.f32',
                          'dump/v6.pres.u8', 'dump/v6.ch.f32', 'dump/v6-acceptance.json'],
    not_produced_by_dump_session=['dump/keys-v6.json (run: python3 unit1-fix2/read_keys.py '
                                  'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend '
                                  'unit3-build/dump/keys-v6.json; pure Python, read-only)'],
    source_classes=dict(src_class), rows=rows)
json.dump(out, open(os.path.join(HERE, 'spec-fill-map.json'), 'w'), indent=1)

lines = []
lines.append('# Unit 3 spec fill map — every TODO_DUMP marker, its exact source, transform, proof')
lines.append('')
lines.append('U3-SPEC-FILL-PREP, Dec 25 2026. Fill is mechanical from this map once U3-DUMP lands.')
lines.append('Counts reconcile exactly: **128 fill markers** in spec JSON = 128 rows in `spec/TODO-FILL.tsv`')
lines.append('= 128 rows below (asserted by `make_spec_fill_map.py`). 16 further `TODO_DUMP` strings are')
lines.append('`_status` prose in each layer file, not markers. `catalogue-allow.json` mentions are mutant')
lines.append('names, not markers. Machine-readable twin: `spec-fill-map.json`.')
lines.append('')
lines.append('## What the dump session actually writes (run_u3_dump.sh)')
lines.append('')
lines.append('- `dump/dump-v6.json`, `dump/dump-v9.json` — build-method dump (`dump_build.py`): scene,')
lines.append('  sequencer, collections, materials, objects (loc/scale/world_loc/parent/constraints/data/anim;')
lines.append('  **no rotation values, no mesh dimensions**), actions, counts.')
lines.append('- `dump/extras-v6.json` — `dump_u3_extras.py`: arrows (scale_keys, delta_scale_keys,')
lines.append('  world_scale_runs, parent; docstring promises first/last presence frame but code does not write it — presence comes from eval pres), tethers (parent, local, parent-inverse identity,')
lines.append('  constraints, world start/end runs), missing Tether.A/B named.')
lines.append('- `dump/v6.json` + `v6.{mw,col,pres,ch}` — evaluated every frame (`gen_proof_dump.py --look auto`):')
lines.append('  world matrices, object colour, presence, scalar channels. `dump/v6-acceptance.json` from check_dump.')
lines.append('- **NOT written: `dump/keys-v6.json`** — 35 fill rows cite it. Produce it with pure Python,')
lines.append('  no Blender: `python3 unit1-fix2/read_keys.py unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend unit3-build/dump/keys-v6.json`')
lines.append('  (every F-curve key unrounded; Unit 2 precedent). Verify its source blend sha matches acceptance.')
lines.append('')
lines.append('## Gaps and decisions (flagged by name, not silently filled)')
lines.append('')
lines.append('1. **Geometry gap** — rod diameter (`shaft_d` x2 + every map_arrows item) and tray top z:')
lines.append('   no dump output carries mesh dimensions/bbox. Source is an SDNA/census parse of the v6')
lines.append('   blend (extract_spec.py `sdna_objects` / kit/blend_census precedent) x evaluated scale.')
lines.append('   The fill job writes that extractor (Unit 2 `extract_spec.py` is the pattern; no U3')
lines.append('   extractor exists yet).')
lines.append('2. **Sequencer fade gap** — `sound.json.mix.end_fade`: dump sequencer strips carry no fade')
lines.append('   fields. SDNA-parse the strip, or add fade fields to dump_build.py before the session.')
lines.append('3. **Rotation gap** — `layout.json.objects` rot: dump has rot_mode only; SDNA parse')
lines.append('   (asserted against dump loc/scale/parent, U2 precedent).')
lines.append('4. **Decisions, not reads** — `arrows.json.overlap_episodes` (Hadi taste Q4 thinner vs')
lines.append('   shrink), `boats_map.json.boats` (story angle/length re-derivation).')
lines.append('5. **Later jobs** — camera rig 13 rows = U3-CAM-RIG fit; `camera.json.proof.worst_px` and')
lines.append('   `u3-hide-render.json.intended_diff_frames` = roundtrip; `assets.json.label_rescale`')
lines.append('   needs U3-ASSETS census.')
lines.append('6. **Expansions** — `arrows.json.map_arrows.items` and `leaders.json.more_items` are single')
lines.append('   TODO strings that expand to record lists (arrow_seat.SPEC_KEYS per arrow; full leader')
lines.append('   record per annotation). Census set-equal is the proof, not row count.')
lines.append('')
lines.append('## Fill order')
lines.append('')
lines.append('1. read_keys -> keys-v6.json. 2. Presence/hide-render from eval dump. 3. Classification')
lines.append('(assets groups, deletions, fades). 4. Layout/anim/look/dictionary. 5. Arrows/leaders/')
lines.append('boats_map/sets grid. 6. U3-CAM-RIG fit, then camera rows. 7. Sound. 8. Intended-difference')
lines.append('spans/objects. 9. INDEX last (hashes of filled files). 10. `check_skeleton.py` green,')
lines.append('review filled values, only then `--freeze` pins (never freeze to silence a failure),')
lines.append('`kit/dryrun_build.py` before any Blender admission.')
lines.append('')
lines.append('## The 128 rows (TSV order)')
lines.append('')
cur = None
for row in rows:
    f = row['path'].split('.json')[0] + '.json'
    if f != cur:
        cur = f
        lines.append(f'### {f}')
        lines.append('')
        lines.append('| spec path | source | transform | proof |')
        lines.append('|---|---|---|---|')
    esc = lambda s: s.replace('|', '\\|')
    lines.append(f"| `{esc(row['path'])}` | {esc(row['source'])} | {esc(row['transform'])} | {esc(row['proof'])} |")
lines.append('')
open(os.path.join(HERE, 'SPEC-FILL-MAP.md'), 'w').write('\n'.join(lines))
print('OK 128 rows; source classes:', dict(src_class))
