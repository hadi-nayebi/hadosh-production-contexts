#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-015 scene with
Beats 016-020 (1:21.267-2:01.433). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-015.json        batch-3 scene (unchanged up to 81.267 s)
  system/scenes/opening-1d-source-b016-020.json   ChatGPT 1D-Approved timeline, workbench group pruned to
                                                  79.0-120.467 s (1D time), converted by convert_1d_opening.py +
                                                  prune_window.py + translate_1d_nodes.py (now also stationIndex -> x)
  measurements (numbers copied below)             teaching clock (scratch-b4 dtw/clockfit), audio fit (afit_b4)
Output: system/scenes/section-zero-b001-020.json. After this runs, the JSON is the source of truth.
"""
import json, copy, pathlib, hashlib, subprocess

SC = pathlib.Path(__file__).resolve().parent.parent / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-015.json').read_text())
D = json.loads((SC / 'opening-1d-source-b016-020.json').read_text())
FPS = 30.0
END = 121.4333
MEAS = json.loads((SC / '..' / '..' / 'tools' / 'data_b016_020_measured.json').read_text())


def find(n, i):
    if n.get('id') == i:
        return n
    for c in n.get('children', []):
        r = find(c, i)
        if r:
            return r


def r4(x):
    return round(x, 4)


roots = {c['id']: c for c in S['root']['children']}
teaching = roots['teaching']
surf = teaching['children'][0]
assert surf['id'] == 'teaching-surface'
new_surf = find(D['root'], 'one-number-teaching-surface')


# ---------------------------------------------------------------- teaching surface: add the 1D nodes of B016-B020
# The batch-3 surface is kept node for node (so everything before 81.267 s is unchanged). Nodes that only
# appear in the B016-B020 window are inserted at their 1D place in the draw order (after the previous 1D
# sibling), and nodes present in both keep the batch-3 version (same 1D data, plus batch-2/3 restyles).
added = []


def merge(old, new):
    kids = old.setdefault('children', [])
    have = {c['id']: c for c in kids}
    prev = None
    for nc in new.get('children', []):
        if nc['id'] in have:
            merge(have[nc['id']], nc)
            prev = nc['id']
            continue
        c = copy.deepcopy(nc)
        ids = [k['id'] for k in kids]
        pos = ids.index(prev) + 1 if prev in ids else 0
        kids.insert(pos, c)
        added.append(c['id'])
        prev = c['id']


merge(surf, new_surf)


def restyle_centred(i, asset, size, dy=0, dx=0):
    """swap a 1D stone/print image for a cut-only STAND-IN cut-out of `size`, centred where the 1D box was"""
    n = find(surf, i)
    x, y, w, h = n['box']
    cx, cy = x + w / 2 + dx, y + h / 2 + dy
    n['box'] = [r4(cx - size[0] / 2), r4(cy - size[1] / 2), size[0], size[1]]
    n['asset'] = asset
    n.pop('mask', None)


# same cut-out sizes as the batch-2 station crops (canoe 166x77, yacht 156x77, galleon 182x77, motor yacht 162x147)
for st in MEAS['restyle']:
    restyle_centred(st['id'], st['asset'], st['size'], st.get('dy', 0), st.get('dx', 0))
for nid, spec in MEAS.get('node_edits', {}).items():
    n = find(surf, nid)
    for k, v in spec.items():
        if k == 'tracks':
            n.setdefault('tracks', {}).update(v)
        else:
            n[k] = v

# cut-only motion that must not touch siblings: wrap the named children of a prop in a new 1x1 group
# (pivot = the parent's origin point) that carries the measured tracks
for w in MEAS.get('wrap', []):
    par = find(surf, w['parent'])
    kids = par['children']
    pos = min(i for i, k in enumerate(kids) if k['id'] in w['children'])
    moved = [k for k in kids if k['id'] in w['children']]
    par['children'] = [k for k in kids if k['id'] not in w['children']]
    par['children'].insert(pos, {'id': w['id'], 'type': 'group', 'box': [0, 0, 1, 1], 'why': w['why'],
                                 'tracks': w['tracks'], 'children': moved})

# ---------------------------------------------------------------- teaching clock (cut s -> 1D s)
clk = teaching['clock']
assert clk[-1][0] == 81.2667, clk[-1]
# frames <= 2437 (t <= 81.2333) sit in the batch-3 end hold; the hold now ends just before frame 2438
clk[-1] = [81.25, clk[-1][1]]
teaching['clock'] = clk + MEAS['teaching_clock']

# ---------------------------------------------------------------- shared tracks / cues used by the new nodes
txt = json.dumps(S['root'])
for k, v in D['tracks'].items():
    if json.dumps({'use': k})[1:-1] in txt:
        if k in S['tracks'] and S['tracks'][k] != v:
            raise SystemExit('shared track clash ' + k)
        S['tracks'][k] = v
for k, v in D['cues'].items():
    if k in S['cues'] and S['cues'][k] != v:
        print('cue differs (batch value kept)', k, S['cues'][k], v)
    S['cues'].setdefault(k, v)


# ---------------------------------------------------------------- assets
def sha(p):
    return hashlib.sha256((SC / p).read_bytes()).hexdigest()


used = set()


def walk(n):
    for k in ('asset', 'mask'):
        if k in n:
            used.add(n[k])
    for f in n.get('frames', []):
        used.add(f[1])
    for v in n.get('views', []):
        used.add(v[0])
    for c in n.get('children', []):
        walk(c)


walk(S['root'])
A = dict(D['assets'])
A.update(S['assets'])
for k, (p, note) in MEAS['new_assets'].items():
    A[k] = {'src': p, 'sha256': sha(p), 'note': note}

# ---------------------------------------------------------------- audio (least-squares fit to the cut, scratch-b4/afit_b4)
K = 0.7071
for aid, asset, t0, src0, dur, g, why in MEAS['audio']:
    if dur is None:
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(SC / A[asset]['src'])])) - src0
    clip = {'id': aid, 'asset': asset, 'time': [t0, round(min(END, t0 + dur), 6)], 'gain': round(g * K, 3), 'why': why}
    if src0:
        clip['sourceStart'] = src0
    S['audio'].append(clip)
S['audio'].append({'id': 'score-bed-4', 'asset': 'score-bed-4', 'time': [81.2667, END], 'gain': 1.0,
                   'why': 'STAND-IN music bed for Beats 016-020.'})
used |= {a['asset'] for a in S['audio']}
S['assets'] = {k: v for k, v in A.items() if k in used}
for k in S['assets']:
    if 'sha256' not in S['assets'][k]:
        S['assets'][k]['sha256'] = sha(S['assets'][k]['src'])

# ---------------------------------------------------------------- editorial layer for Beats 016-020
D8 = 'draft: needs Hadi'
for b in S['beats']:
    i = b['id']
    if i not in MEAS['editorial']:
        continue
    e = MEAS['editorial'][i]
    b['visual']['layers'] = [{'layer': l, 'why': w + ' - ' + D8} for l, w in e['layers']]
    b['written']['on_screen_text'] = e['text']
    b['written']['on_screen_text_note'] = D8 + ' - labels read from the cut frames'
    b['audio']['clips'] = e['clips']
    b['audio']['voice'] = e['voice']
    b['audio']['music'] = 'STAND-IN bed (score-bed-4) until the real score is placed'
    b['audio']['sfx'] = []
    b['audio']['sfx_note'] = e.get('sfx_note', 'from the audio list')
    b['status'] = e.get('status', 'built in system (batch 4, section-zero-b001-020.json; awaiting Hadi review)')

S['_readme'][0] = 'Section Zero, Beats 001-020 (0:00.000-2:01.433). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['_readme'] = [r.replace('Only B001-B015 have layers in this file.', 'Only B001-B020 have layers in this file.').replace('0-81.267 s timeline', '0-121.433 s timeline') for r in S['_readme']]
S['duration'] = END
S['title'] = 'Section Zero - Beats 001-020 (0:00.000-2:01.433), faithful rebuild of the current cut'
(SC / 'section-zero-b001-020.json').write_text(json.dumps(S, indent=1))
print('wrote', len(S['assets']), 'assets', len(S['audio']), 'audio clips; added nodes:', len(added))
print(' '.join(added))
