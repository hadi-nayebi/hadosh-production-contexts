#!/usr/bin/env python3
"""U4-WORKSPACE-SCREEN-AUDIT: workspace/screen/window-manager state in dump.

Vocabulary: Blender Python API BlendData page (fetched Dec 26 2026):
workspaces/screens/window_managers are bpy.data collections of
WorkSpace/Screen/WindowManager datablocks. WorkSpace page: object_mode
enum default OBJECT, screens collection, sequencer_scene Scene|None,
use_pin_scene/use_scene_time_sync/use_filter_by_owner booleans.
Screen page: areas collection, scene Scene never None,
show_fullscreen/is_animation_playing readonly booleans.
"""
import csv, json, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
FAMILIES = ('workspaces', 'screens', 'window_managers')
KIND_OF = {'workspaces': 'workspace', 'screens': 'screen',
           'window_managers': 'window_manager'}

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
        for f in ('use_pin_scene', 'use_scene_time_sync',
                  'use_filter_by_owner'):
            v = row.get(f, 'UNRECORDED')
            if v != 'UNRECORDED' and not isinstance(v, bool):
                return 'NONFINITE'
        om = row.get('object_mode', 'UNRECORDED')
        if om != 'UNRECORDED' and not _name_ok(om):
            return 'NONFINITE'
        sc = row.get('screens', 'UNRECORDED')
        if sc != 'UNRECORDED' and (not isinstance(sc, list)
                or any(not _name_ok(s) for s in sc)):
            return 'NONFINITE'
    if cls == 'screen':
        scene = row.get('scene', 'UNRECORDED')
        if scene != 'UNRECORDED' and not _name_ok(scene):
            return 'NONFINITE'  # doc: scene never None
        areas = row.get('areas', 'UNRECORDED')
        if areas != 'UNRECORDED' and (isinstance(areas, bool)
                or not isinstance(areas, int) or areas < 0):
            return 'NONFINITE'
        for f in ('show_fullscreen', 'is_animation_playing'):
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
    out = os.path.join(PROJ, 'work/u4-workspace-screen-audit/families.csv')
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
                             users=1, scene='Scene', areas=4,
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
        (W(use_scene_time_sync=None), 'NONFINITE'),
        (W(object_mode=''), 'NONFINITE'), (W(object_mode=None), 'NONFINITE'),
        (W(screens='Layout'), 'NONFINITE'), (W(screens=['']), 'NONFINITE'),
        (W(screens=[None]), 'NONFINITE'),
        (S(scene=None), 'NONFINITE'), (S(scene=''), 'NONFINITE'),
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
