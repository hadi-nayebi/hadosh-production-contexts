#!/usr/bin/env python3
"""music_fill.py: generate a scene's music edit list (generic, video-agnostic).

The scene's top-level `music.plan` holds the editorial decisions (which bar of the score must land at which beat,
how the film ends); this tool turns them into `music.edits` (whole bars on one running downbeat grid, every join on
the downbeat that ends the previous segment) so nobody hand-types music keys. Re-run it in the same commit whenever
a beat time or the duration changes; `--check` fails when the stored edits are stale.

  music.plan = {
    "analysis": "<asset id of the score's analysis JSON>"   (grid, reserved bars, bar self-similarity S),
    "anchors":  [{"beat": "B036", "bar": 65, "why": "..."}, ...]   bar `bar` of the score starts on the downbeat
                 (or {"at": ["B030", 4.05845], "bar": 35, "as_fill": true}: at a beat-local offset;
                  as_fill = crossfade/why as a fill join, used to keep a join that is already live
                  while the film grows)
                 nearest the beat's start (film time); first anchor implied: bar `start_bar` (default 1) at t=0,
                 CUE anchor: + "cue": {"clip": "<audio clip id>", "onset_s": S}  -> bar `bar`'s downbeat lands EXACTLY on
                 the clip's voice onset (clip start + onset_s, measured from the wav) and the running grid restarts there;
                 the edit gets cue {out_from, in_s, clip, onset_s}: the outgoing segment fades (equal-power) from its last
                 own downbeat >= cue.min_fade_beats before the hit to 0 at the hit (film-music cue edit),
                 + "tail_join": true (opt-in, default off) -> the bar choice before the cue counts the bars the outgoing
                 still plays through its fade, so the heard join is (last fading bar -> bar) (no bar replayed under the fade),
    "cue":      {"min_fade_beats": 1, "in_s": 0.01}   cue-edit fade rules (incoming in_s fade centred on its downbeat),
    "ending":   {"bars": [69, 74], "why": "..."}   last segment; placed so its closing downbeat is the first one
                 at or after the film end,
    "xfade":    {"seam_hi": 0.7, "seam_lo": 0.4, "beats": [0.5, 1, 2]}   join crossfade by loop-seam quality
                 (>= seam_hi: beats[0]; >= seam_lo: beats[1]; else / anchor cue: beats[2]),
    "fill":     {"jump": 0.25, "off_phrase": 0.6, "backward": 0.15, "prefer_late": 0.5, "cue_seam_weight": 1.0}
                 DP costs between anchors (see fill() / cue_cost())
  }

Between anchors the bars are chosen by dynamic programming over the bar self-similarity matrix: a jump from the end
of bar b to the start of bar a costs jump + (1 - seam(a, b)) (+ off_phrase unless a starts and b ends a phrase,
+ backward when a <= b); seam(a, b) = mean(S[a, b+1], S[a-1, b]) (self-similarity loop points, Foote 2000).

Beat times come from the scene's beats (after $include) or, with --script FILE (a list of {id, start, dur}), from
that file; the film end is max(scene duration, script end) unless --duration is given.

music.fadeOut ({at, dur}) is normally REMOVED by --write (the ending segment closes on the score's own outro).
Opt in to keep an explicit fade (e.g. music fading with the picture at a temporary film end) with
  music.fadeOut = {"at": S, "dur": S, "keep": true, "why": "..."}   -- --write then leaves it untouched.

  python3 tools/music_fill.py SCENE_ROOT.json [--script final_script.json] [--duration S] [--write] [--check]
"""
import argparse, json, math, pathlib, sys

ap = argparse.ArgumentParser()
ap.add_argument('scene'); ap.add_argument('--script'); ap.add_argument('--duration', type=float)
ap.add_argument('--write', action='store_true', help='write music.edits into the ROOT scene file (keeps everything else)')
ap.add_argument('--check', action='store_true', help='exit 1 if the stored edits differ from the regenerated ones')
ap.add_argument('--report', help='write a JSON report (joins, seams, anchor errors) here')
a = ap.parse_args()

here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'system' / 'capture')); import scene_include
root_p = pathlib.Path(a.scene).resolve()
spec = scene_include.load(root_p)
root = json.loads(root_p.read_text())
m = root.get('music') or spec.get('music')
if not m or 'plan' not in m: sys.exit('music_fill: scene has no music.plan')
P = m['plan']
an = json.loads((root_p.parent / spec['assets'][P['analysis']]['src']).read_text())
g = an['grid']; bar, d0, beat = g['bar_s'], g['downbeat_s'], g['beat_s']
S = an['S']; NB = len(S)
lo, hi = an['reserved']['body_bars']

# ---- times
times = {b['id']: float(b['start']) for b in spec.get('beats', []) if 'start' in b}
end = float(spec.get('duration', 0))
src = 'scene'
if a.script:
    sc = json.loads(pathlib.Path(a.script).read_text())
    run = 0.0                                  # a beat without 'start' runs on from the previous one (running time)
    for b in sc:
        st = float(b['start']) if 'start' in b else run; times[b['id']] = st; run = st + float(b['dur'])
    end = max(end, run); src = f'script:{pathlib.Path(a.script).name}'
if a.duration: end = a.duration

def seam(x, y):                               # land on bar x after leaving the end of bar y (1-based)
    s = []
    if y < NB: s.append(S[x - 1][y])
    if x >= 2: s.append(S[x - 2][y - 1])
    return sum(s) / len(s)

F = {'jump': 0.25, 'off_phrase': 0.6, 'backward': 0.15, 'prefer_late': 0.5, 'cue_seam_weight': 0.5, **P.get('fill', {})}
ph = g.get('phrase_bars', 4)
def jcost(x, y):
    return F['jump'] + (1 - seam(x, y)) + (0 if (x % ph == 1 and y % ph == 0) else F['off_phrase']) + (F['backward'] if x <= y else 0)

def cue_cost(x, y):                           # into an anchor (a cue change, longer crossfade): the new cue starts its
    return F['jump'] + F['cue_seam_weight'] * (1 - seam(x, y))   # own phrase, the outgoing one may stop on any bar line

def fill(first, n, nxt, tail=0):
    """play n bars starting with bar `first`, then jump/continue to bar `nxt`; returns list of bars.
    prefer_late: a jump at step i of n costs prefer_late*(1 - i/n) extra, so needed repeats sit late in the stretch
    and the music the viewer already knows (approved earlier beats) plays straight."""
    INF = 1e18
    C = [[INF] * (NB + 2) for _ in range(n)]; Pp = {}
    C[0][first] = 0.0
    for i in range(1, n):
        for y in range(lo, hi + 1):
            c0 = C[i - 1][y]
            if c0 >= INF: continue
            if y + 1 <= hi and c0 < C[i][y + 1]: C[i][y + 1] = c0; Pp[(i, y + 1)] = y
            for x in range(lo, hi + 1):
                if x == y + 1: continue
                c = c0 + jcost(x, y) + F['prefer_late'] * (1 - i / n)
                if c < C[i][x]: C[i][x] = c; Pp[(i, x)] = y
    best, by = INF, None
    for y in range(lo, hi + 1 - tail):            # tail > 0 (cue.tail_join): the outgoing plays on y+1..y+tail through
        if C[n - 1][y] >= INF: continue           # its fade, so the join the ear hears is (y+tail -> nxt), not (y -> nxt)
        c = C[n - 1][y] + (0 if nxt == y + tail + 1 else cue_cost(nxt, y + tail))
        if c < best: best, by = c, y
    seq = [by]; i = n - 1
    while i > 0: by = Pp[(i, by)]; seq.append(by); i -= 1
    return seq[::-1]

# ---- anchors -> film bar index K (film bar K+1 starts at tpos[K]).  A plain anchor snaps to the nearest downbeat of
# the running grid; a CUE anchor (anchor.cue = {clip, onset_s}) puts the bar's downbeat EXACTLY on the clip's voice onset
# (clip start + onset_s) and restarts the running grid there; the outgoing segment fades out from one of its own
# downbeats to zero at the cue downbeat (no overlapping grids, no time-stretch).
CU = {'min_fade_beats': 1.0, 'in_s': 0.01, **P.get('cue', {})}
clipT = {c.get('id'): float(c['time'][0]) for c in spec.get('audio', []) if c.get('id') and c.get('time')}
anchors = [{'beat': None, 'bar': P.get('start_bar', 1), 'K': 0, 't': 0.0, 'D': d0, 'why': 'film start'}]
O, KO = d0, 0                                # running grid: film bar K starts at O + (K - KO) * bar
for x in P['anchors']:
    if 'at_s' in x: sys.exit('music_fill: anchor at_s is film seconds; anchor to a beat: {"at": ["Bxxx", offset], "bar": n}')
    if isinstance(x.get('at'), list):                                        # beat anchor ["Bxxx", offset]
        if x['at'][0] not in times: sys.exit(f"music_fill: anchor beat {x['at'][0]} has no time ({src})")
        t = times[x['at'][0]] + float(x['at'][1]); x = {'beat': x['at'][0], **x}
    elif x['beat'] not in times: sys.exit(f"music_fill: anchor beat {x['beat']} has no time ({src})")
    else: t = times[x['beat']]
    A = anchors[-1]
    if x.get('cue'):
        cq = x['cue']
        if cq.get('clip') not in clipT: sys.exit(f"music_fill: cue anchor {x['beat']}: clip {cq.get('clip')} not in audio")
        hit = clipT[cq['clip']] + float(cq.get('onset_s', 0.0)); D = round(hit, 4)
        if D <= A['D'] + CU['min_fade_beats'] * beat: sys.exit(f"music_fill: cue anchor {x['beat']} not after the previous one")
        j = math.floor((D - CU['min_fade_beats'] * beat - A['D']) / bar + 1e-9)   # last own downbeat leaving >= min fade
        out_from = round(A['D'] + j * bar, 4)
        tail = math.ceil((D - out_from) / bar - 1e-9)        # bars the outgoing PLAYS ON through its fade (no DP choice)
        K = A['K'] + j + tail                                # the fill decides the j whole bars before out_from only
        anchors.append({**x, 'K': K, 'j': j, 'tail': tail, 't': hit, 'D': D, 'beat_start': t,
                        'cue_e': {'out_from': out_from, 'in_s': CU['in_s'], 'clip': cq['clip'], 'onset_s': float(cq.get('onset_s', 0.0))}})
        O, KO = D, K
    else:
        K = KO + round((t - O) / bar)
        if K <= A['K']: sys.exit(f"music_fill: anchor {x['beat']} not after the previous one")
        anchors.append({**x, 'K': K, 't': t, 'D': O + (K - KO) * bar, 'beat_start': t})
eb = P['ending']['bars']; nend = eb[1] - eb[0] + 1
Kclose = KO + math.ceil((end - O) / bar - 1e-9)       # first film downbeat at/after the end (running grid)
Kend = Kclose - nend
if Kend <= anchors[-1]['K']: sys.exit('music_fill: ending overlaps the last anchor')
anchors.append({'beat': '(end)', 'bar': eb[0], 'K': Kend, 't': end, 'D': O + (Kend - KO) * bar, 'beat_start': end, 'why': P['ending'].get('why', '')})

seq = []                                     # one score bar per film bar
for i in range(len(anchors) - 1):
    A, B = anchors[i], anchors[i + 1]
    if B.get('cue_e'):
        tj = B['tail'] if B['cue'].get('tail_join') else 0   # opt-in per anchor; absent/false = previous behaviour
        sq = fill(A['bar'], B['j'], B['bar'], tj); sq += [sq[-1] + 1 + i for i in range(B['tail'])]
        if sq[-1] > hi: sys.exit(f"music_fill: cue {B['beat']}: outgoing fade plays on past the last body bar {hi}")
        seq += sq
    else:
        seq += fill(A['bar'], B['K'] - A['K'], B['bar'])
seq += list(range(eb[0], eb[1] + 1))
tpos = []                                    # film time of each film bar's downbeat (grid restarts at each cue)
for i in range(len(anchors)):
    A = anchors[i]; Kn = anchors[i + 1]['K'] if i + 1 < len(anchors) else len(seq)
    tpos += [A['D'] + (K - A['K']) * bar for K in range(A['K'], Kn)] if i else [d0 + K * bar for K in range(0, Kn)]
tpos += [anchors[-1]['D'] + n * bar for n in range(len(seq) - len(tpos))]

# ---- segments
xr = {'seam_hi': 0.7, 'seam_lo': 0.4, 'beats': [0.5, 1, 2], **P.get('xfade', {})}
anchorK = {x['K']: x for x in anchors[1:]}
edits, rows = [], []
s0 = 0
for k in range(1, len(seq) + 1):
    if k < len(seq) and seq[k] == seq[k - 1] + 1 and not (anchorK.get(k) or {}).get('cue_e'): continue   # continuous: no edit
    bars = [seq[s0], seq[k - 1]]; at = round(tpos[s0], 4)
    _sb = sorted(times.items(), key=lambda kv: kv[1])   # edits anchor to beats, never seconds
    _anchor = lambda t: ([b for b, st in _sb if st <= t + 1e-9][-1],
                         round(t - [st for b, st in _sb if st <= t + 1e-9][-1], 6)) if _sb else t
    _a = _anchor(at)
    e = {'bars': bars, 'at': [_a[0], _a[1]] if isinstance(_a, tuple) else at}
    if not edits: e['pre_s'] = d0; why = 'score from its first bar on the film grid'
    else:
        sm = seam(bars[0], edits[-1]['bars'][1]); ax = anchorK.get(s0)
        if ax and ax.get('cue_e'):
            e['cue'] = dict(ax['cue_e']); _o = _anchor(e['cue']['out_from'])
            if isinstance(_o, tuple): e['cue']['out_from'] = [_o[0], _o[1]]
            e['seam'] = round(sm, 3)
            why = (f"cue: bar {bars[0]} downbeat ON {ax['cue_e']['clip']} voice onset ({ax['t']:.3f} s; {ax['beat']} beat start "
                   f"{ax['beat_start']:.3f}); outgoing bar {edits[-1]['bars'][1]} fades from its downbeat {ax['cue_e']['out_from']:.3f} "
                   f"to 0 at the cue - {ax.get('why', '')}")
        else:
            if ax and ax.get('as_fill'): ax = None        # anchor that keeps a fill join: crossfade/why by the fill rule
            xb = xr['beats'][2] if ax else (xr['beats'][0] if sm >= xr['seam_hi'] else xr['beats'][1] if sm >= xr['seam_lo'] else xr['beats'][2])
            e['xfade_beats'] = xb; e['seam'] = round(sm, 3)
            why = (f"anchor: bar {bars[0]} on {ax['beat']} ({ax['t']:.3f} s, downbeat {at - ax['t']:+.3f} s) - {ax.get('why', '')}" if ax
                   else f"fill: loop seam {sm:.2f} (bar {edits[-1]['bars'][1]} -> {bars[0]})")
    e['why'] = why
    edits.append(e); s0 = k
gen = {'edits': edits, 'generated': {'by': 'tools/music_fill.py', 'times': src,
       'note': 'derived: end = last beat end; closing downbeat = last edit anchor + its bars'}}

rep = {'times': src, 'end': end, 'segments': len(edits), 'joins': len(edits) - 1,
       'anchors': [{'beat': x['beat'], 'bar': x['bar'], 'beat_t': round(x['t'], 3), 'downbeat_t': round(x['D'], 3),
                    'err_s': round(x['D'] - x['t'], 3), **({'cue': True, 'beat_start': round(x['beat_start'], 3)} if x.get('cue_e') else {})}
                   for x in anchors[1:]],
       'min_fill_seam': min([e['seam'] for e in edits[1:] if e['why'].startswith('fill')] or [None])}
print(json.dumps(rep, indent=1))
if a.report: pathlib.Path(a.report).write_text(json.dumps({'report': rep, **gen}, indent=1))

if a.check:
    cur = (root.get('music') or {}).get('edits')
    strip = lambda E: [{k: v for k, v in e.items() if k != 'why'} for e in (E or [])]
    if strip(cur) != strip(edits): print('music_fill --check: music.edits are STALE (re-run with --write)'); sys.exit(1)
    print('music_fill --check: edits current'); sys.exit(0)
if a.write:
    root['music']['edits'] = edits; root['music']['generated'] = gen['generated']
    fo = root['music'].get('fadeOut')
    if not (isinstance(fo, dict) and fo.get('keep')):
        root['music'].pop('fadeOut', None)   # the ending segment closes the film on the score's own outro
    root_p.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    print('music_fill: wrote', len(edits), 'edits to', root_p.name)
