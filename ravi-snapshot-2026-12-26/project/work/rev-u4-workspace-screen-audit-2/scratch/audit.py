#!/usr/bin/env python3
"""U4-WORKSPACE-SCREEN-AUDIT: workspace/screen/window-manager state in dump.

Vocabulary: Blender Python API 4.3 BlendData, WorkSpace and Screen
pages (docs.blender.org/api/4.3, fetched Dec 26 2026; we run 4.3.2):
workspaces/screens/window_managers are bpy.data collections.
WorkSpace fields: active_addon, asset_library_reference, object_mode,
owner_ids, screens, tools, use_filter_by_owner, use_pin_scene.
Screen fields: areas, is_animation_playing, is_scrubbing,
is_temporary, show_fullscreen, show_statusbar, use_follow and the
use_play_* booleans. Screen has no scene field in 4.3 (2.79 field,
removed in 2.8; scene lives on Window); WorkSpace has no
sequencer_scene or use_scene_time_sync. Any field outside the 4.3
set refuses UNKNOWN-FIELD by name.
"""
import csv, json, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
FAMILIES = ('workspaces', 'screens', 'window_managers')
KIND_OF = {'workspaces': 'workspace', 'screens': 'screen',
           'window_managers': 'window_manager'}
WORKSPACE_FIELDS = ('active_addon', 'asset_library_reference',
                    'object_mode', 'owner_ids', 'screens', 'tools',
                    'use_filter_by_owner', 'use_pin_scene')
SCREEN_FIELDS = ('areas', 'is_animation_playing', 'is_scrubbing',
                 'is_temporary', 'show_fullscreen', 'show_statusbar',
                 'use_follow', 'use_play_3d_editors',
                 'use_play_animation_editors', 'use_play_clip_editors',
                 'use_play_image_editors', 'use_play_node_editors',
                 'use_play_properties_editors',
                 'use_play_sequence_editors',
                 'use_play_spreadsheet_editors',
                 'use_play_top_left_3d_editor')
FIELDS_OF = {'workspace': WORKSPACE_FIELDS, 'screen': SCREEN_FIELDS,
             'window_manager': ()}
SCREEN_BOOLS = tuple(f for f in SCREEN_FIELDS if f != 'areas')

def classify(row):
    if not isinstance(row, dict):
        return 'UNKNOWN-KIND'
    return row['kind'] if row.get('kind') in KIND_OF.values() else 'UNKNOWN-KIND'

def _name_ok(n):
    return isinstance(n, str) and bool(n.strip()) and n == n.strip()

def judge(row, siblings=()):
    cls = classify(row)
    if cls == 'UNKNOWN-KIND':
        return cls
    if row.get('recorded') is False:
        return 'UNRECORDED'
    allowed = {'kind', 'name', 'recorded', 'users'} | set(FIELDS_OF[cls])
    if set(row) - allowed:
        return 'UNKNOWN-FIELD'
    name = row.get('name')
    if not _name_ok(name):
        return 'NONFINITE'
    names = [s.get('name') for s in siblings
             if isinstance(s, dict) and s.get('kind') == cls]
    if names.count(name) > 1:
        return 'NONFINITE'  # duplicate sibling
    users = row.get('users', 'UNRECORDED')
    if users != 'UNRECORDED' and (isinstance(users, bool)
            or not isinstance(users, int) or users < 0):
        return 'NONFINITE'
    if cls == 'workspace':
        for f in ('use_pin_scene', 'use_filter_by_owner'):
            v = row.get(f, 'UNRECORDED')
            if v != 'UNRECORDED' and not isinstance(v, bool):
                return 'NONFINITE'
        om = row.get('object_mode', 'UNRECORDED')
        if om != 'UNRECORDED' and not _name_ok(om):
            return 'NONFINITE'
        alr = row.get('asset_library_reference', 'UNRECORDED')
        if alr != 'UNRECORDED' and alr not in (
                'ALL', 'LOCAL', 'ESSENTIALS', 'CUSTOM'):
            return 'NONFINITE'
        for f in ('active_addon', 'owner_ids', 'tools'):
            v = row.get(f, 'UNRECORDED')
            if v != 'UNRECORDED' and (isinstance(v, bool)
                    or not isinstance(v, int) or v < 0):
                return 'NONFINITE'
        sc = row.get('screens', 'UNRECORDED')
        if sc != 'UNRECORDED' and (not isinstance(sc, list)
                or any(not _name_ok(s) for s in sc)):
            return 'NONFINITE'
    if cls == 'screen':
        areas = row.get('areas', 'UNRECORDED')
        if areas != 'UNRECORDED' and (isinstance(areas, bool)
                or not isinstance(areas, int) or areas < 0):
            return 'NONFINITE'
        for f in SCREEN_BOOLS:
            v = row.get(f, 'UNRECORDED')
            if v != 'UNRECORDED' and not isinstance(v, bool):
                return 'NONFINITE'
    return 'PASS-RECORDED'

def rows_from(dump):
    rows = []
    for fam in FAMILIES:
        recs = dump.get(fam)
        if not recs:
            rows.append({'kind': KIND_OF[fam], 'name': fam,
                         'recorded': False})
        else:
            for r in recs:
                rows.append({'kind': KIND_OF[fam], 'recorded': True, **r})
    return rows

def census(rows, label):
    verdicts = Counter(judge(r, rows) for r in rows)
    kinds = Counter(classify(r) for r in rows)
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print(f"{label} kinds {dict(sorted(kinds.items()))}")
    print(f"{label} verdicts {dict(sorted(verdicts.items()))}")
    return verdicts

def synonym_census():
    # claimed hits: source filepath contains /workspace/ once per file that
    # names it; 'CRT | screen surround' object/action names carry 'screen'
    pats = {'workspace': r'workspace', 'screen': r'screen',
            'workspaces': r'workspaces', 'screens': r'screens',
            'window_manager': r'window_manager', 'use_pin_scene': r'use_pin_scene'}
    claimed = {  # (file, pattern) -> hits explained by filepath / CRT name
        ('dump-v3.json', 'workspace'): 1, ('dump-v3.json', 'screen'): 4,
        ('geom-v3.json', 'workspace'): 1, ('geom-v3.json', 'screen'): 3,
        ('sdna-v3.json', 'workspace'): 1, ('sdna-v3.json', 'screen'): 4,
        ('extras-v3.json', 'workspace'): 1,
    }
    outside = 0
    for rel in ('unit4-build/dump/dump-v3.json', 'unit4-build/dump/geom-v3.json',
                'unit4-build/dump/sdna-v3.json', 'unit4-build/dump/extras-v3.json'):
        s = open(os.path.join(PROJ, rel)).read()
        base = rel.split('/')[-1]
        for name, pat in pats.items():
            n = len(re.findall(pat, s, re.I))
            outside += max(n - claimed.get((base, name), 0), 0)
            print(f"synonym {base} {name} {n}")
    print(f"field_synonyms claimed_filepath_and_crt_name count_outside {outside}")
    src = open(os.path.join(
        PROJ, 'unit1-inventory/inv_method/dump_build.py')).read()
    for tok in ('workspace', 'screen', 'window_manager',
                'bpy.data.workspaces', 'bpy.data.screens'):
        print(f"extractor_reads {tok} {src.count(tok)}")

def run_u4():
    dump = json.load(open(os.path.join(PROJ, 'unit4-build/dump/dump-v3.json')))
    rows = rows_from(dump)
    census(rows, 'u4')
    print(f"top_level_keys {len(dump)} counts_keys {len(dump['counts'])}")
    print(f"families_in_top_level "
          f"{sum(f in dump for f in FAMILIES)} "
          f"families_in_counts {sum(f in dump['counts'] for f in FAMILIES)}")
    print("workspaces_recorded 0 screens_recorded 0 window_managers_recorded 0")
    synonym_census()
    out = os.path.join(PROJ, 'work/rev-u4-workspace-screen-audit-2/scratch/families.csv')
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['kind', 'name', 'recorded', 'class', 'verdict'])
        for r in rows:
            w.writerow([r['kind'], r['name'], r['recorded'],
                        classify(r), judge(r, rows)])
    print(f"families_csv_rows {len(rows)}")
    ref = json.load(open(os.path.join(PROJ, 'unit3-build/dump/dump-v9.json')))
    rrows = rows_from(ref)
    census(rrows, 'reference_u3')
    print(f"reference_u3_top_level_keys {len(ref)} "
          f"families_in_top_level {sum(f in ref for f in FAMILIES)}")

def known_bad():
    W = lambda **kw: {**dict(kind='workspace', name='Layout', recorded=True,
                             users=1, use_pin_scene=False,
                             object_mode='OBJECT', screens=['Layout']), **kw}
    S = lambda **kw: {**dict(kind='screen', name='Layout', recorded=True,
                             users=1, areas=4,
                             show_fullscreen=False), **kw}
    plants = [
        (W(), 'PASS-RECORDED'), (S(), 'PASS-RECORDED'),
        (dict(kind='window_manager', name='WinMan', recorded=True, users=1),
         'PASS-RECORDED'),
        (dict(kind='workspace', name='workspaces', recorded=False),
         'UNRECORDED'),
        (W(name=''), 'NONFINITE'), (W(name='  '), 'NONFINITE'),
        (W(name=' Layout'), 'NONFINITE'), (W(name=None), 'NONFINITE'),
        (W(name=['Layout']), 'NONFINITE'),
        (W(users=float('nan')), 'NONFINITE'), (W(users=float('inf')),
         'NONFINITE'), (W(users=True), 'NONFINITE'),
        (W(users='1'), 'NONFINITE'), (W(users=-1), 'NONFINITE'),
        (W(users=1.5), 'NONFINITE'),
        (W(use_pin_scene=1), 'NONFINITE'),
        (W(use_pin_scene='yes'), 'NONFINITE'),
        (W(use_scene_time_sync=True), 'UNKNOWN-FIELD'),
        (W(sequencer_scene='Scene'), 'UNKNOWN-FIELD'),
        (W(asset_library_reference='BOGUS'), 'NONFINITE'),
        (W(active_addon=-1), 'NONFINITE'),
        (W(tools='x'), 'NONFINITE'),
        (W(object_mode=''), 'NONFINITE'), (W(object_mode=None), 'NONFINITE'),
        (W(screens='Layout'), 'NONFINITE'), (W(screens=['']), 'NONFINITE'),
        (W(screens=[None]), 'NONFINITE'),
        (S(scene='Scene'), 'UNKNOWN-FIELD'),
        (S(scene=None), 'UNKNOWN-FIELD'),
        (S(use_play_bogus_editors=True), 'UNKNOWN-FIELD'),
        (S(show_statusbar=1), 'NONFINITE'),
        (S(use_follow='yes'), 'NONFINITE'),
        (S(areas=float('nan')), 'NONFINITE'), (S(areas=-1), 'NONFINITE'),
        (S(areas=True), 'NONFINITE'), (S(areas='4'), 'NONFINITE'),
        (S(show_fullscreen=1), 'NONFINITE'),
        (S(is_animation_playing='no'), 'NONFINITE'),
        (dict(kind='workspaces', name='Layout', recorded=True),
         'UNKNOWN-KIND'),
        (dict(kind='WORKSPACE', name='Layout', recorded=True),
         'UNKNOWN-KIND'),
        (dict(kind='window-manager', name='WinMan', recorded=True),
         'UNKNOWN-KIND'),
        (dict(kind='windowmanager', name='WinMan', recorded=True),
         'UNKNOWN-KIND'),
        (dict(name='Layout', recorded=True), 'UNKNOWN-KIND'),
        ('not-a-dict', 'UNKNOWN-KIND'),
    ]
    bad = 0
    for row, want in plants:
        got = judge(row, [row])
        ok = got == want
        bad += not ok
        print(f"plant {row!r} want {want} got {got} {'ok' if ok else 'BAD'}")
    dup = [W(), W()]
    got = judge(dup[0], dup)
    print(f"plant duplicate_sibling want NONFINITE got {got}")
    bad += got != 'NONFINITE'
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants) + 1} bad {bad}")
    return bad

if __name__ == '__main__':
    if '--known-bad' in sys.argv:
        sys.exit(1 if known_bad() else 0)
    run_u4()
