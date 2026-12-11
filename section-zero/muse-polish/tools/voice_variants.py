#!/usr/bin/env python3
"""Generic: give a split scene's voice clips voice variants (compiler/v2/VOICE_MODES.md). A tool, not the player.

  python tools/voice_variants.py ROOT.json [--modes MODES.json] [--primary hadi] [--previous B007,...]
                                 [--skip B013-B031] [--only B001-B035] [--dry]

For every audio clip whose id starts with "voice" (or "take"), found in the root's "audio" list or in a fragment's
"audio_runs" (joined by $include), that has no "voices" yet:
  voices = {<primary>: <its current asset>, <each other key of the modes>: null}
  ... except clips of beats listed in --previous: their current take is of OLDER wording, so
  voices = {<primary>: null, ..., "previous": <current asset>} (played only until a current take exists).
Clips of beats in --skip are left untouched (another job owns them); with --only, clips outside those beats too. Writes "voice_modes" into the root when absent
(from --modes, a JSON file). Never changes `asset`, `time` or any other field, so the default (first) mode renders
byte-identical to before. Idempotent: clips that already carry "voices" are not touched.
"""
import argparse, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'system', 'capture'))
import scene_include  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('root'); ap.add_argument('--modes'); ap.add_argument('--primary', default='hadi')
ap.add_argument('--previous', default=''); ap.add_argument('--skip', default=''); ap.add_argument('--only', default=''); ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

def beat_set(spec):
    out = set()
    for part in filter(None, spec.split(',')):
        m = re.fullmatch(r'B(\d+)([a-z]?)-B(\d+)', part.strip())
        if m: out |= {f'B{i:03d}' for i in range(int(m.group(1)), int(m.group(3)) + 1)}
        else: out.add(part.strip())
    return out

skip, prev, only = beat_set(a.skip), beat_set(a.previous), beat_set(a.only)
root_path = os.path.abspath(a.root); base = os.path.dirname(root_path)
root = json.load(open(root_path))
if 'voice_modes' not in root:
    if not a.modes: sys.exit('root has no voice_modes: pass --modes MODES.json')
    root['voice_modes'] = json.load(open(a.modes))
keys = []
for M in root['voice_modes']['modes'].values():
    for k in M.get('order', []):
        if k not in keys: keys.append(k)
joined = scene_include.load(root_path)
beats = [b for b in joined.get('beats', []) if 'start' in b and 'end' in b and b['end'] > b['start']]
def beat_of(c):
    m = (c['time'][0] + c['time'][1]) / 2
    return next((b['id'] for b in beats if b['start'] <= m < b['end']), None)

files = {root_path: root}
def clips_in(doc):
    for c in doc.get('audio', []):
        if isinstance(c, dict) and 'id' in c: yield c
    for run in (doc.get('audio_runs') or {}).values():
        for c in run: yield c
for inc in {r['$include'].split('#')[0] for r in root.get('audio', []) if isinstance(r, dict) and '$include' in r}:
    p = os.path.normpath(os.path.join(base, inc)); files[p] = json.load(open(p))

report, changed = [], set()
for p, doc in files.items():
    for c in clips_in(doc):
        if not re.match(r'(voice|take)', str(c.get('id', ''))) or 'voices' in c: continue
        b = beat_of(c)
        if b in skip: report.append((c['id'], b, 'skipped (owned elsewhere)')); continue
        if only and b not in only: continue
        v = {k: None for k in keys}
        if b in prev: v['previous'] = c['asset']; note = 'previous = older-wording take'
        else: v[a.primary] = c['asset']; note = f'{a.primary} = current take'
        c['voices'] = v; changed.add(p); report.append((c['id'], b, note))
for cid, b, note in report: print(f'{cid:16s} {b}  {note}')
if not a.dry:
    changed.add(root_path)
    for p in changed:
        with open(p, 'w') as f: json.dump(files[p], f, ensure_ascii=False, indent=1); f.write('\n')
    print('wrote', len(changed), 'file(s)')
