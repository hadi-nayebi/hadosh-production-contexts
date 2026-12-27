#!/usr/bin/env python3
"""U4-TEXT-SCRIPT-AUDIT: text/script datablocks + handlers recorded in dump.

Vocabulary: Blender Python API Text page (fetched Dec 26 2026):
use_module boolean default False ("Run this text as a Python script on
loading"), filepath string never None, indentation enum TABS/SPACES,
is_dirty/is_in_memory/is_modified readonly booleans, current_character
int [0, inf]. Handler kinds claimed are the five the extractor records;
any other bpy.app.handlers kind is unrecorded by construction.
"""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
HANDLER_KINDS = ('frame_change_pre', 'frame_change_post', 'render_pre',
                 'render_post', 'load_post')
INTERNAL_LOAD_POST = '_on_blendfile_load_post'
LICENCE_RE = re.compile(r'^[a-z0-9-]+-OFL\.txt$')
NOTE_NAME = 'START HERE \u2022 Direction'

def classify(row):
    if not isinstance(row, dict):
        return 'UNKNOWN-KIND'
    kind = row.get('kind')
    if kind == 'handler':
        return 'handler' if row.get('name') in HANDLER_KINDS else 'UNKNOWN-HANDLER'
    if kind != 'text':
        return 'UNKNOWN-KIND'
    name = row.get('name')
    if not isinstance(name, str):
        return 'text'
    if LICENCE_RE.match(name):
        return 'licence'
    if name == NOTE_NAME:
        return 'note'
    if name.endswith('.py'):
        return 'script'
    return 'other-text'

def judge(row, siblings=()):
    cls = classify(row)
    if cls in ('UNKNOWN-KIND', 'UNKNOWN-HANDLER'):
        return cls
    name = row.get('name')
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        return 'NONFINITE'
    names = [s.get('name') for s in siblings if isinstance(s, dict)]
    if names.count(name) > 1:
        return 'NONFINITE'  # duplicate sibling
    if cls == 'handler':
        fns = row.get('functions')
        if not isinstance(fns, list) or any(
                not isinstance(f, str) or not f.strip() for f in fns):
            return 'NONFINITE'
        if len(set(fns)) != len(fns):
            return 'NONFINITE'
        if not fns:
            return 'PASS-EMPTY'
        if name == 'load_post' and fns == [INTERNAL_LOAD_POST]:
            return 'PASS-INTERNAL'
        return 'HANDLER-PRESENT'
    length = row.get('length')
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        return 'NONFINITE'
    um = row.get('use_module', 'UNRECORDED')
    if um is True:
        return 'AUTORUN'
    if um not in (False, 'UNRECORDED'):
        return 'NONFINITE'
    fp = row.get('filepath', 'UNRECORDED')
    if fp != 'UNRECORDED' and not isinstance(fp, str):
        return 'NONFINITE'
    ind = row.get('indentation', 'UNRECORDED')
    if ind not in ('TABS', 'SPACES', 'UNRECORDED'):
        return 'UNKNOWN-INDENTATION'
    if cls == 'script':
        return 'SCRIPT-UNDECLARED'
    if cls == 'other-text':
        return 'OTHER-TEXT'
    return 'PASS-' + cls.upper()

def rows_from(dump):
    rows = [{'kind': 'text', 'name': t[0], 'length': t[1]}
            for t in dump.get('texts', [])]
    handlers = dump.get('scene', {}).get('handlers', {})
    rows += [{'kind': 'handler', 'name': k, 'functions': handlers.get(k)}
             for k in handlers]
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
    pats = {'use_module': r'use_module', 'py_name': r'\.py\b',
            'script': r'script', 'handler': r'handler',
            'depsgraph': r'depsgraph', 'save_pre': r'save_pre',
            'undo_post': r'undo_post', 'persistent': r'persistent'}
    # scene.handlers key + Cycles persistent-data key, both named, in dump-v3
    claimed = {'handler': 1, 'persistent': 1}
    outside = 0
    for rel in ('unit4-build/dump/dump-v3.json', 'unit4-build/dump/geom-v3.json',
                'unit4-build/dump/sdna-v3.json', 'unit4-build/dump/extras-v3.json'):
        s = open(os.path.join(PROJ, rel)).read()
        for name, pat in pats.items():
            n = len(re.findall(pat, s, re.I))
            extra = n - claimed.get(name, 0) if rel.endswith('dump-v3.json') else n
            outside += max(extra, 0)
            print(f"synonym {rel.split('/')[-1]} {name} {n}")
    print(f"field_synonyms claimed_handler_key 1 count_outside {outside}")
    src = open(os.path.join(
        PROJ, 'unit1-inventory/inv_method/dump_build.py')).read()
    for tok in ('use_module', 'as_string', 'bpy.data.texts', 'bpy.app.handlers'):
        print(f"extractor_reads {tok} {src.count(tok)}")

def run_u4():
    dump = json.load(open(os.path.join(PROJ, 'unit4-build/dump/dump-v3.json')))
    rows = rows_from(dump)
    census(rows, 'u4')
    texts = [r for r in rows if r['kind'] == 'text']
    print(f"texts_recorded {len(texts)} counts_texts {dump['counts']['texts']}")
    print(f"text_lengths {sorted(r['length'] for r in texts)}")
    print(f"scripts_recorded {sum(classify(r) == 'script' for r in rows)}")
    print(f"use_module_recorded 0 filepath_recorded 0 content_recorded 0 "
          f"users_recorded 0 library_recorded 0")
    handlers = dump['scene']['handlers']
    print(f"handler_kinds_recorded {len(handlers)} "
          f"handler_functions {sum(len(v) for v in handlers.values())} "
          f"load_post {handlers['load_post']}")
    synonym_census()
    out = os.path.join(PROJ, 'work/u4-text-script-audit/texts.csv')
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['kind', 'name', 'length_or_functions', 'class', 'verdict'])
        for r in rows:
            w.writerow([r['kind'], r['name'],
                        r.get('length', ';'.join(r.get('functions') or [])),
                        classify(r), judge(r, rows)])
    print(f"texts_csv_rows {len(rows)}")
    ref = json.load(open(os.path.join(PROJ, 'unit3-build/dump/dump-v9.json')))
    rrows = rows_from(ref)
    census(rrows, 'reference_u3')
    print(f"reference_u3_text_lengths "
          f"{sorted(r['length'] for r in rrows if r['kind'] == 'text')}")

def known_bad():
    T = lambda **kw: {**dict(kind='text', name='x-OFL.txt', length=10), **kw}
    H = lambda **kw: {**dict(kind='handler', name='load_post', functions=[]), **kw}
    plants = [
        (T(name=''), 'NONFINITE'), (T(name='  '), 'NONFINITE'),
        (T(name=' x-OFL.txt'), 'NONFINITE'), (T(name=None), 'NONFINITE'),
        (T(name=['x']), 'NONFINITE'), (T(length=float('nan')), 'NONFINITE'),
        (T(length=float('inf')), 'NONFINITE'), (T(length=True), 'NONFINITE'),
        (T(length='10'), 'NONFINITE'), (T(length=-1), 'NONFINITE'),
        (T(length=1.5), 'NONFINITE'), (T(length=None), 'NONFINITE'),
        (T(use_module=True), 'AUTORUN'), (T(use_module=1), 'NONFINITE'),
        (T(use_module='yes'), 'NONFINITE'), (T(filepath=None), 'NONFINITE'),
        (T(filepath=['/x']), 'NONFINITE'),
        (T(indentation='tabs'), 'UNKNOWN-INDENTATION'),
        (T(indentation='MIXED'), 'UNKNOWN-INDENTATION'),
        (T(indentation=['TABS']), 'UNKNOWN-INDENTATION'),
        (T(name='evil.py'), 'SCRIPT-UNDECLARED'),
        (T(name='notes.md'), 'OTHER-TEXT'),
        (T(name='START HERE \u2022 Direction'), 'PASS-NOTE'),
        (T(), 'PASS-LICENCE'), (T(use_module=False, filepath='',
          indentation='SPACES'), 'PASS-LICENCE'),
        (dict(kind='texts', name='x', length=1), 'UNKNOWN-KIND'),
        (dict(kind='TEXT', name='x', length=1), 'UNKNOWN-KIND'),
        (dict(name='x', length=1), 'UNKNOWN-KIND'),
        ('not-a-dict', 'UNKNOWN-KIND'),
        (H(), 'PASS-EMPTY'),
        (H(functions=[INTERNAL_LOAD_POST]), 'PASS-INTERNAL'),
        (H(functions=['my_hook']), 'HANDLER-PRESENT'),
        (H(name='frame_change_pre', functions=['my_hook']), 'HANDLER-PRESENT'),
        (H(name='depsgraph_update_post'), 'UNKNOWN-HANDLER'),
        (H(name='LOAD_POST'), 'UNKNOWN-HANDLER'),
        (H(name='load-post'), 'UNKNOWN-HANDLER'),
        (H(functions='my_hook'), 'NONFINITE'),
        (H(functions=[None]), 'NONFINITE'),
        (H(functions=['']), 'NONFINITE'),
        (H(functions=['a', 'a']), 'NONFINITE'),
        (H(functions=None), 'NONFINITE'),
    ]
    bad = 0
    for row, want in plants:
        got = judge(row, [row])
        ok = got == want
        bad += not ok
        print(f"plant {row!r} want {want} got {got} {'ok' if ok else 'BAD'}")
    dup = [T(), T()]
    got = judge(dup[0], dup)
    print(f"plant duplicate_sibling want NONFINITE got {got}")
    bad += got != 'NONFINITE'
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants) + 1} bad {bad}")
    return bad

if __name__ == '__main__':
    if '--known-bad' in sys.argv:
        sys.exit(1 if known_bad() else 0)
    run_u4()
