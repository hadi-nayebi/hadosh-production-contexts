#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-010 scene with
Beats 011-015 (0:48.667-1:21.267). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-010.json        batch-2 scene (unchanged up to 48.667 s)
  system/scenes/opening-1d-source-b011-015.json   ChatGPT 1D-Approved timeline, workbench group 47.3-80.1 s,
                                                  converted by convert_1d_opening.py + prune_window.py +
                                                  translate_1d_nodes.py (cord / sweep / x tracks)
  measurements (numbers copied below)             teaching clock (scratch-b3 dtw/clockfit), audio fit (afit_b3)
Output: system/scenes/section-zero-b001-015.json. After this runs, the JSON is the source of truth.
"""
import json, copy, pathlib, hashlib, subprocess

SC = pathlib.Path(__file__).resolve().parent.parent / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-010.json').read_text())
D = json.loads((SC / 'opening-1d-source-b011-015.json').read_text())
FPS = 30.0
END = 81.2667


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
old_surface = teaching['children'][0]
assert old_surface['id'] == 'teaching-surface'

# ---------------------------------------------------------------- teaching surface: the full 1D surface
# The batch-2 surface was the 1D node pruned to <= 48 s, then restyled. Take the full node and apply the
# same restyles, so everything visible before 48.667 s is unchanged (verified by rendering).
surf = copy.deepcopy(find(D['root'], 'one-number-teaching-surface'))
surf['id'] = 'teaching-surface'


def restyle(i, asset, crop, station_x, drop_mask=False):
    n = find(surf, i)
    x, y, w, h = crop[0] - station_x, crop[1], crop[2] - crop[0], crop[3] - crop[1]
    ox, oy = n['box'][0], n['box'][1]
    if 'y' in n.get('tracks', {}):
        n['tracks']['y'] = [[a, r4(v + (y - oy))] + rest for a, v, *rest in n['tracks']['y']]
    n['box'] = [x, y, w, h]
    n['asset'] = asset
    if drop_mask:
        n.pop('mask', None)


# identical to assemble_b006_010.py
restyle('canoe-stone', 'canoe-stone-glazed', (411, 337, 577, 414), 494)
restyle('yacht-stone', 'yacht-stone-glazed', (580, 337, 736, 414), 658)
restyle('galleon-stone', 'galleon-stone-glazed', (895, 337, 1077, 414), 986)
restyle('yacht-print', 'yacht-print-motor', (577, 193, 739, 340), 658, drop_mask=True)
restyle('identified-word', 'yacht-selected-glazed', (580, 337, 736, 414), 658)
yn = find(surf, 'yacht-numeral')
yn['tracks']['scale'] = yn['tracks']['scale'] + [[43.7667, 1], [43.9, 1.07], [44.3, 1.07], [44.5667, 1]]

# batch 3: the comparison cards (B013-B015) carry the same cut-only art as the stations (glazed ivory/green
# plaques, motor yacht). Their 1D boxes equal the station boxes, so the same batch-2 stand-ins and crops apply.
restyle('comparison-canoe-stone', 'canoe-stone-glazed', (411, 337, 577, 414), 494)
restyle('comparison-yacht-stone', 'yacht-stone-glazed', (580, 337, 736, 414), 658)
restyle('comparison-galleon-stone', 'galleon-stone-glazed', (895, 337, 1077, 414), 986)
restyle('comparison-yacht-print', 'yacht-print-motor', (577, 193, 739, 340), 658, drop_mask=True)
# the "anything" plaque set over 8 in B015: the cut shows an ivory glazed plaque; the 1D package has a tan stone one.
# Cut-out lifted from cut frame 2330 over clean frame 2425 (screen box 895,337-1077,414), placed in the plaque's
# rest frame (station-galleon x 986, setter y 369), so it rides the setting tool exactly like the 1D plaque.
n = find(surf, 'arbitrary-name')
n['box'] = [895 - 986, 337 - 369, 182, 77]
n['asset'] = 'anything-word-glazed'
# further batch-3 restyles (cut-only art) are applied from STANDIN below
STANDIN = {}
for nid, spec in STANDIN.items():
    n = find(surf, nid)
    n.update(spec)

teaching['children'] = [surf]

# ---------------------------------------------------------------- teaching clock (cut s -> 1D s)
# Measured (scratch-b3/dtw.py + clockfit.py; per-beat lags agree with the voice offsets of afit_b3):
# lag 1.1 s carries on from batch 2; a 10-frame hold at 56.133 (lag -> 1.4 s, B013);
# a 4-frame skip at 64.0 (lag -> 1.2667 s, B014); a 5-frame hold at 71.667 (lag -> 1.4333 s, B015);
# B015 ends on a hold from 79.767 s.
B3 = [[56.1333, 55.0333], [56.4333, 55.0333], [63.9667, 62.5667], [64.0, 62.7333],
      [71.6667, 70.4], [71.8333, 70.4], [79.7667, 78.3333], [END, 78.3333]]
assert teaching['clock'][-1][0] <= 48.6667
teaching['clock'] = teaching['clock'] + B3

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
NEW = {
    'voice-11-revised': ('assets/opening/review-source/voice-11-revised.wav', 'ChatGPT Full-Review-Source voice/11.wav (revised B011 line in the cut: "So one number can serve as a name tag.").'),
    'score-bed-3': ('assets/opening/muse-derived/score-bed-b011-015.wav', 'STAND-IN: the cut soundtrack 48.667-81.267 s minus the fitted voice stems (music bed). Real score candidate: ceramic-and-opening workshop-score.mp3 (pending Hadi).'),
}
NEW['anything-word-glazed'] = ('assets/opening/muse-derived/standin/anything-word-glazed.webp',
    'STAND-IN cut-out lifted from the review cut (frame 2330 over 2425): the ivory glazed "anything" plaque of B015. Not in any package (1D has a tan stone plaque).')
for k, (p, note) in NEW.items():
    A[k] = {'src': p, 'sha256': sha(p), 'note': note}

# ---------------------------------------------------------------- audio (least-squares fit to the cut, scratch-b3/afit_b3)
# start times to 6 decimals = sample-exact at 48 kHz (4 decimals put voice-11/12/13/15 2 samples late: SNR 15 dB)
K = 0.7071
AUD = [('voice-11', 'voice-11-revised', 48.841667, 1.115, 'B011 line (revised take that is in the cut).'),
       ('voice-12', 'voice-12', 52.033333, 1.395, 'B012 line.'),
       ('voice-13', 'fold-voice-13', 57.933333, 1.387, 'B013 line.'),
       ('voice-14', 'swap-voice-14', 64.8, 1.382, 'B014 line.'),
       ('voice-15', 'arithmetic-voice-15', 72.766667, 1.39, 'B015 line.')]
for aid, asset, t0, g, why in AUD:
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(SC / A[asset]['src'])]))
    S['audio'].append({'id': aid, 'asset': asset, 'time': [t0, round(min(END, t0 + dur), 6)], 'gain': round(g * K, 3), 'why': why})
S['audio'].append({'id': 'score-bed-3', 'asset': 'score-bed-3', 'time': [48.6667, END], 'gain': 1.0,
                   'why': 'STAND-IN music bed for Beats 011-015.'})
used |= {a['asset'] for a in S['audio']}
S['assets'] = {k: v for k, v in A.items() if k in used}
for k in S['assets']:
    if 'sha256' not in S['assets'][k]:
        S['assets'][k]['sha256'] = sha(S['assets'][k]['src'])

# ---------------------------------------------------------------- editorial layer for Beats 011-015
D8 = 'draft: needs Hadi'
LAY = {
    'B011': {'text': ['canoe', 'yacht', 'galleon', '2', '4', '8', '4'],
             'layers': [('teaching', 'the 4 counter slides up to the yacht plaque and a linen loop ties it on like a name tag (cord node between tag-eye and tag-stud)')]},
    'B012': {'text': ['2', '4', '8'],
             'layers': [('teaching', 'the plaques and vessels lift away on a clear slip, leaving the bare 2, 4, 8 on the line; a glint scans each numeral as the question is asked')]},
    'B013': {'text': ['2', '4', '8', 'galleon', 'yacht'],
             'layers': [('teaching', 'a folding brass rule measures 0-4, unfolds to 0-8 (twice four); 4 and 8 glint on their words; the galleon card, then the yacht card, drop back in')]},
    'B014': {'text': ['canoe', 'yacht', 'galleon', '2', '4', '8'],
             'layers': [('teaching', 'the canoe card joins; canoe and galleon lift and trade places while the numbers stay put, so the canoe now sits over 8')]},
    'B015': {'text': ['galleon', 'yacht', 'anything', '2', '4', '8'],
             'layers': [('teaching', 'a setting tool swaps the canoe label for "anything" over 8; the brass rule glints 0-4 and 4-8; the cards clear, leaving the rule and numbers')]},
}
for b in S['beats']:
    i = b['id']
    if i not in ('B011', 'B012', 'B013', 'B014', 'B015'):
        continue
    if i in LAY:
        b['visual']['layers'] = [{'layer': l, 'why': w + ' - ' + D8} for l, w in LAY[i]['layers']]
        b['written']['on_screen_text'] = LAY[i]['text']
        b['written']['on_screen_text_note'] = D8 + ' - labels read from the cut frames'
    vid = 'voice-' + i[2:]
    b['audio']['clips'] = [vid, 'score-bed-3']
    b['audio']['voice'] = 'revised cloned-voice take as in the cut (voice-11-revised)' if i == 'B011' else 'cloned-voice take as in the cut (1D ' + vid + ')'
    b['audio']['music'] = 'STAND-IN bed (score-bed-3) until the real score is placed'
    b['audio']['sfx'] = []
    b['audio']['sfx_note'] = 'from the audio list'
    b['status'] = 'built in system (batch 3, section-zero-b001-015.json; awaiting Hadi review)'

S['_readme'][0] = 'Section Zero, Beats 001-015 (0:00.000-1:21.267). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['_readme'] = [r.replace('Only B001-B010 have layers in this file.', 'Only B001-B015 have layers in this file.').replace('0-48.667 s timeline', '0-81.267 s timeline') for r in S['_readme']]
S['duration'] = END
S['title'] = 'Section Zero - Beats 001-015 (0:00.000-1:21.267), faithful rebuild of the current cut'
(SC / 'section-zero-b001-015.json').write_text(json.dumps(S, indent=1))
print('wrote', len(S['assets']), 'assets', len(S['audio']), 'audio clips')
