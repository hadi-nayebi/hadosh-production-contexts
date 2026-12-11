#!/usr/bin/env python3
"""J0107 / P068: place Ravi takes + write the beat clock from measured take lengths.
Usage: python3 apply_clock.py <WT>   (re-runnable; reads MANIFEST + final_script, rewrites only free fragments + root fields)
Locked fragments (builders own them) keep their beat windows; timeline.json gives them placements."""
import json, glob, os, sys, shutil, hashlib, pathlib
J = pathlib.Path(__file__).resolve().parent
WT = pathlib.Path(sys.argv[1]); SC = WT / 'system/scenes'; FR = SC / 'section-zero'
MAN = json.load(open(J.parent / 'J0084-voice-ravi-full/MANIFEST.json'))
M = {r['id']: r for r in MAN['lines']}
WAV = J.parent / 'J0084-voice-ravi-full/wav'
FS = json.load(open(J.parent / 'P062-full-video/final_script.json'))
FS = FS if isinstance(FS, list) else next(v for v in FS.values() if isinstance(v, list))
TEXT = {b['id']: b['text'] for b in FS}
LOCKED = {'b036-040', 'b041-045', 'b082a-082d'}          # builders P069/P070/P078 hold them
ASSET_DIR = 'assets/audio/voice/placeholder-ravi/'       # relative to the root scene file
GAIN = 0.861   # takes are -20.1 LUFS; live voice clips sit at -21.4 LUFS incl. the -1 dB rule -> -1.3 dB
LEAD = 0.10
A0, A1 = 296.985, 557.455        # span A: B046-B082, between locked b041-045 and b082a-082d (fixed anchors)
B0 = 578.855                     # span B: B083-B109 from the end of locked b082a-082d
TAIL_END = 3.0                   # B109: camera steps back out of the computer, music outro

frags = {}
for f in sorted(FR.glob('*.json')):
    frags[f.stem] = json.load(open(f))
beats = sorted(((b['start'], b['id'], k) for k, d in frags.items() for b in d.get('beats', [])))

def frag_of(bid):
    return next(k for s, i, k in beats if i == bid)

# --- B108/B109 into b102-107 (P089) -------------------------------------------------------------
f107 = frags['b102-107']
if not any(b['id'] == 'B108' for b in f107['beats']):
    last = f107['beats'][-1]
    for bid, title, vis in [
        ('B108', 'Not quite pure: attention',
         'Faint threads run from earlier words into "bank"; their thickness shows how much of each earlier word is carried (rough).'),
        ('B109', 'Learned by predicting the next word; step out of the computer',
         'Threads settle; the camera pulls back out of the CRT to the workshop. Prediction is only named, not taught (P089).')]:
        nb = json.loads(json.dumps(last)); nb.update(id=bid, title=title, start=0, end=0, motifs=[])
        nb['purpose'] = 'Ending (Hadi 2026-12-11 03:30): leave the computer on attention. ' + title
        nb['written'] = {'narration': TEXT[bid], 'on_screen_text': []}
        nb['visual'] = {'notes': vis}; nb['status'] = 'new (P089), rough'
        f107['beats'].append(nb)
    f107['_readme'].append('B108-B109 added by P068/J0107 (P089 ending); file keeps its name b102-107 so root includes do not churn.')
    beats.append((9999, 'B108', 'b102-107')); beats.append((9999.1, 'B109', 'b102-107'))

def span(lo, hi):
    return [(i, k) for s, i, k in beats if lo <= s < hi]
spanA = span(A0 - 0.01, A1 - 0.01)
spanB = [x for x in [(i, k) for s, i, k in beats if s >= B0 - 0.01]]
assert not any(k in LOCKED for i, k in spanA + spanB), 'span touches a locked fragment'

def clock(sp, start, end=None, tail=None):
    durs = [M[i]['duration'] for i, k in sp]
    bound = [i + 1 == len(sp) or sp[i + 1][1] != sp[i][1] for i in range(len(sp))]
    gaps = [0.9 if b else 0.6 for b in bound]
    if tail is not None: gaps[-1] = tail
    if end is not None:
        slack = end - start - sum(durs) - sum(gaps)
        assert slack >= 0, f'span over by {-slack:.2f}s'
        nb = sum(bound); add_b = min(1.3, slack / max(1, nb)); rest = slack - add_b * nb
        add_n = rest / max(1, len(sp) - nb)
        gaps = [g + (add_b if b else add_n) for g, b in zip(gaps, bound)]
    t = start; out = []
    for (i, k), d, g in zip(sp, durs, gaps):
        out.append(dict(id=i, frag=k, start=round(t, 3), line=[round(t + LEAD, 3), round(t + LEAD + d, 3)],
                        end=round(t + LEAD + d + g - LEAD, 3) if False else round(t + d + g, 3), gap=round(g, 3)))
        t += d + g
    if end is not None: out[-1]['end'] = end
    return out

TL = clock(spanA, A0, A1) + clock(spanB, B0, tail=TAIL_END)
END = TL[-1]['end']

# --- write free fragments ------------------------------------------------------------------------
copied = 0
dst = SC / ASSET_DIR; dst.mkdir(parents=True, exist_ok=True)
for row in TL:
    d = frags[row['frag']]; b = next(x for x in d['beats'] if x['id'] == row['id']); m = M[row['id']]
    b['start'], b['end'] = row['start'], row['end']
    if row['id'] in TEXT: b.setdefault('written', {})['narration'] = TEXT[row['id']]
    b.setdefault('audio', {})['voice'] = ('Ravi TTS placeholder take (P064/J0084), placed by P068/J0107; '
        + ('Hadi take of the same wording exists: ' + m['matched_to'] if m.get('matched_to') else 'no Hadi take of the current wording'))
    b['timing'] = f"measured: line {m['duration']:.2f} s + {row['gap']:.2f} s gap (P068/J0107 beat clock)"
    aid = 'ravi-' + row['id'].lower()
    src = WAV / m['file']; out = dst / m['file']
    if not out.exists() or hashlib.sha256(out.read_bytes()).hexdigest() != m['sha256']:
        shutil.copyfile(src, out); copied += 1
    d.setdefault('assets', {})[aid] = {'src': ASSET_DIR + m['file'], 'sha256': m['sha256'],
        'note': f"Ravi TTS placeholder (not Hadi's voice) for {row['id']}: \"{m['text']}\" {m['duration']:.3f} s, 48 kHz 24-bit mono, -20.1 LUFS. P064/J0084 MANIFEST."}
    runs = d.setdefault('audio_runs', {}); key = 'voice-' + row['frag']
    runs[key] = [c for c in runs.get(key, []) if c['id'] != 'voice-' + row['id'].lower()]
    runs[key].append({'id': 'voice-' + row['id'].lower(), 'asset': aid, 'time': row['line'], 'gain': GAIN,
        'voice_mode': 'ravi' if not m.get('matched_to') else 'ravi (hadi take exists, see beat audio.voice; P063 adds the hadi variant)',
        'why': f"{row['id']} narration, {LEAD:.2f} s after beat start; beat clock from measured take lengths (P068). Gain {GAIN} = -1.3 dB: -20.1 LUFS take -> -21.4 LUFS like the placed clone lines, incl. the -1 dB voice rule."})
    runs[key].sort(key=lambda c: c['time'][0])
for k, d in frags.items():
    if k in LOCKED or k not in {row['frag'] for row in TL}: continue
    open(FR / f'{k}.json', 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')

# --- root: audio includes, units, duration ---------------------------------------------------------
rp = SC / 'section-zero-b001-035.final.json'; r = json.load(open(rp))
inc = {a.get('$include') for a in r['audio'] if isinstance(a, dict)}
pos = max(i for i, a in enumerate(r['audio']) if isinstance(a, dict) and '$include' in a) + 1
for k in sorted({row['frag'] for row in TL}, key=lambda k: min(x['start'] for x in TL if x['frag'] == k)):
    p = f'section-zero/{k}.json#/audio_runs/voice-{k}'
    if p not in inc: r['audio'].insert(pos, {'$include': p}); pos += 1
starts = {row['id']: row['start'] for row in TL}; ends = {row['id']: row['end'] for row in TL}
allb = {i: k for s, i, k in beats}
for u in r['units']:
    if not u.get('beats'): continue
    if u['id'] == 'U08': u['beats'] = ['B102', 'B109']
    a, z = u['beats'][0], u['beats'][-1]
    if a in starts: u['start'] = starts[a]
    if z in ends: u['end'] = ends[z]
r['duration'] = END
r['integration']['timeline'] = ('B046-B082 and B083-B109 timed from the measured Ravi takes (P068/J0107, MANIFEST J0084): line + 0.6 s gap '
    '(0.9 s at a stretch boundary); B046-B082 spread their spare time over the gaps (more at stretch boundaries) because b041-045 and b082a-082d '
    'are fixed anchors while their builders work. B036-B045 and B082a-B082d keep their P066 windows; their builders place the takes '
    '(plans/jobs/J0107-voice-timeline/timeline.json). B001-B035 unchanged.')
open(rp, 'w').write(json.dumps(r, indent=1, ensure_ascii=False) + '\n')

# --- timeline.json for builders (incl. locked fragments' suggested placements) ----------------------
locked_rows = []
for k in sorted(LOCKED):
    for b in frags[k]['beats']:
        m = M.get(b['id'])
        if m: locked_rows.append(dict(id=b['id'], frag=k, window=[b['start'], b['end']], take=m['file'], duration=m['duration'],
                                     fits=b['end'] - b['start'] >= m['duration'] + 0.4,
                                     suggested_line=[round(b['start'] + LEAD, 3), round(b['start'] + LEAD + m['duration'], 3)]))
json.dump(dict(job='P068/J0107', end=END, gain=GAIN, asset_dir=ASSET_DIR, placed=TL, locked=locked_rows,
               overrun_b082a_d=round(sum(M[x]['duration'] for x in ('B082a', 'B082b', 'B082c', 'B082d')) + 4 * 0.6 - (578.855 - 557.455), 2)),
          open(J / 'timeline.json', 'w'), indent=1)
print(json.dumps(dict(placed=len(TL), copied=copied, end=END, spanA_last=TL[len(spanA) - 1]['end'])))
