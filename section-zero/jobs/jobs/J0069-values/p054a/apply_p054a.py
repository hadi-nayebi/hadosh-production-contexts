#!/usr/bin/env python3
"""P054a EXECUTE (J0069 combine): the quoted "twice" token, B013-B015.  Deterministic + idempotent.

  python3 apply_p054a.py <scenes_dir>

<scenes_dir> = folder with section-zero-b001-035.final.json + section-zero/*.json, in which the Ravi takes
voice-13/14/15 are ALREADY placed (fragment b011-015 audio_runs.audio-3).  Writes only:
  - section-zero/b011-015.json (canonical layout json.dumps(indent=1, ensure_ascii=False)+'\\n')
  - <scenes_dir>/assets/opening/muse/b011-015/J0069-twice-token(.|-shadow).webp (copied from ../assets_twice if absent/different)
Every time comes from: placed clip time[0] + measured file onset (onsets_p054a.json, waveform-refined), mapped from SCENE
seconds into the teaching group's local clock by walking the real clock chain (root ancestors of the include point).
Fragment cues twice-m1..twice-m5c (+ twice-m2-end) hold those LOCAL onset times; every key is [cue, offset].
Signals run in scene time (player rule), so the M3 pulse `at` is a scene number.
A re-take: update onsets_p054a.json (offsets + sha) and re-run; nothing else changes by hand.
"""
import hashlib, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.path.abspath(sys.argv[1])
ROOT = os.path.join(SC, 'section-zero-b001-035.final.json')
FRAG = os.path.join(SC, 'section-zero', 'b011-015.json')
INC = 'section-zero/b011-015.json#/nodes/in-teaching-surface-1'
ON = json.load(open(os.path.join(HERE, 'onsets_p054a.json')))
ASRC = os.path.join(os.path.dirname(HERE), 'assets_twice')
ADIR = 'assets/opening/muse/b011-015'
TOKENS = {'j0069-twice-token': ('twice-token.webp', 'J0069-twice-token.webp'),
          'j0069-twice-token-shadow': ('twice-token-shadow.webp', 'J0069-twice-token-shadow.webp')}
TAG = 'P054a'
R4 = lambda v: round(v + 0.0, 4)


def die(m):
    sys.exit('apply_p054a: ' + m)


def save(f, d):
    s = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
    if not os.path.exists(f) or open(f, encoding='utf-8').read() != s:
        open(f, 'w', encoding='utf-8').write(s)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def map_clock(m, t):                        # == player.js mapClock
    if not m: return t
    if t <= m[0][0]: return m[0][1] + (t - m[0][0])
    for (a, b), (c, d) in zip(m, m[1:]):
        if t <= c: return b + (t - a) * (d - b) / (c - a)
    a, b = m[-1][:2]
    return b + (t - a)


root = json.load(open(ROOT, encoding='utf-8'))
frag = json.load(open(FRAG, encoding='utf-8'))
rcues = root['cues']


def cue_time(v, seen=()):
    if isinstance(v, (int, float)): return float(v)
    name, off = (v if isinstance(v, list) else [v, 0])
    if name in seen: die('cue loop ' + name)
    return cue_time(rcues[name], seen + (name,)) + off


# ---- clock chain: ancestors of the include point (outermost first) ----
def chain_to(n, path):
    if isinstance(n, dict):
        if n.get('$include') == INC: return path
        for c in n.get('children') or []:
            r = chain_to(c, path + [n])
            if r is not None: return r
    return None


anc = chain_to(root['root'], [])
if anc is None: die('include point not found in root')
CLOCKS = [[[cue_time(a), b] for a, b, *_ in n['clock']] for n in anc if n.get('clock')]


def L(scene_t):                               # scene seconds -> teaching-surface local seconds
    t = scene_t
    for m in CLOCKS: t = map_clock(m, t)
    return t


# ---- fragment helpers ----
TOP = frag['nodes']['in-teaching-surface-1']


def find(n, nid, parent=None):
    if isinstance(n, list):
        for c in n:
            r = find(c, nid, parent)
            if r: return r
    elif isinstance(n, dict):
        if n.get('id') == nid: return n, parent
        for c in n.get('children') or []:
            r = find(c, nid, n)
            if r: return r
    return None


def node(nid):
    r = find(TOP, nid)
    if not r: die('node not found ' + nid)
    return r[0]


# path from TOP to folding-rule must carry no clock (else L() is incomplete)
def path_clocks(n, nid, acc):
    if isinstance(n, list):
        for c in n:
            r = path_clocks(c, nid, acc)
            if r is not None: return r
    elif isinstance(n, dict):
        a2 = acc + ([n['clock']] if n.get('clock') else [])
        if n.get('id') == nid: return a2
        for c in n.get('children') or []:
            r = path_clocks(c, nid, a2)
            if r is not None: return r
    return None


if path_clocks(TOP, 'folding-rule', []): die('a fragment node above folding-rule has a clock: extend L()')

# ---- onsets -> scene -> local cues ----
clips = {c['id']: c for c in frag['audio_runs']['audio-3']}
for cid, tk in ON['takes'].items():
    c = clips.get(cid) or die('clip missing ' + cid)
    src = (frag['assets'].get(c['asset']) or root['assets'].get(c['asset']) or die('asset ' + c['asset']))['src']
    if os.path.basename(src) != tk['file']: die(f'{cid} plays {src}, onsets were measured on {tk["file"]}: re-measure')
    if (c.get('sourceStart') or 0) != 0: die(f'{cid} has sourceStart: handle it')
    p = os.path.join(SC, src)
    if os.path.exists(p) and sha(p) != tk['asset_sha256']: die(f'{cid} take changed (sha): re-measure onsets')
S = {k: clips[o['clip']]['time'][0] + o['offset'] for k, o in ON['onsets'].items()}   # scene seconds
CUE = {k: R4(L(v)) for k, v in S.items()}                                                 # local seconds
for k, v in CUE.items():
    if k in rcues: die('cue name clash in root: ' + k)
frag['cues'] = {**{k: v for k, v in frag['cues'].items() if not k.startswith('twice-')}, **dict(sorted(CUE.items()))}


DELAY = {}                                    # cue -> extra local seconds (guard below)


def K(cue, ds):                               # key time: scene instant (onset + ds) as [cue, local offset]
    return [cue, R4(L(S[cue] + ds) - CUE[cue] + DELAY.get(cue, 0.0))]


# GUARD (VERIFY 03:44 frames): the token lives inside folding-rule, so it must not be born while the rule itself is still
# dropping in (brass-rule-height landing).  If the rule lands after the M1 enter would start (B013 rule cues still keyed to
# the OLD take), M1 waits for the landing: enter starts when the rule is at rest.  Once the rule cues are re-snapped to the
# placed take this guard is 0 and M1 sits exactly at /t/ - 20 ms.
def track_keys(v):
    while isinstance(v, dict) and 'use' in v:
        v = (frag['tracks'].get(v['use']) or root['tracks'].get(v['use']))
    return v


def ltime(k):
    if isinstance(k, (int, float)): return float(k)
    name, off = (k if isinstance(k, list) else [k, 0])
    if name in frag['cues'] and name.startswith('twice-'): return frag['cues'][name] + off
    return cue_time(k)


_brh = track_keys(node('folding-rule')['tracks']['y'])
RULE_REST = None
for a, b in zip(_brh, _brh[1:]):
    if a[1] == b[1] and ltime(b[0]) - ltime(a[0]) >= 1.0:
        RULE_REST = ltime(a[0]); break
if RULE_REST is None: die('could not find the rule landing in brass-rule-height')
_enter0 = L(S['twice-m1'] - 0.02 - 0.29)
DELAY['twice-m1'] = R4(max(0.0, RULE_REST - _enter0))


# ---- E1: token assets ----
for aid, (srcname, dstname) in TOKENS.items():
    s = os.path.join(ASRC, srcname)
    d = os.path.join(SC, ADIR, dstname)
    if not os.path.exists(s) and not os.path.exists(d): die('token asset missing: ' + s)
    if os.path.exists(s) and (not os.path.exists(d) or sha(s) != sha(d)):
        os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(s, d)
info = json.load(open(os.path.join(ASRC, 'info.json'))) if os.path.exists(os.path.join(ASRC, 'info.json')) else {}
for aid, (srcname, dstname) in TOKENS.items():
    d = os.path.join(SC, ADIR, dstname)
    fi = (info.get('files') or {}).get(srcname, {})
    w, h = fi.get('w'), fi.get('h')
    if not w:
        from PIL import Image
        w, h = Image.open(d).size
    frag['assets'][aid] = {'src': ADIR + '/' + dstname, 'sha256': sha(d), 'w': w, 'h': h,
                           'note': 'P054a (J0069): quoted “twice” die-cut sticker, NotoSans-Bold, ink #184B36 (the numerals\' green) on cream #F1E6CF, '
                                   'asset 2x, display 214x77 (cap 34.3 px as rendered at scale 1). ' +
                                   ('Shadow-only pass, same canvas/origin as the token.' if 'shadow' in aid else 'Ink vs body 8.08:1 (worst 7.84), rim vs tray 3.52:1.')}

# ---- geometry (folding-rule coords: hinge pin = 4 at (0,0); tick 8 at x 328; brass y -16..16) ----
DW, DH = 214, 77                    # display size of the token canvas (asset 428x154 at 2x)
OX, OY = 107, 34.5                  # rotate/scale pivot = slab centre (face 194 x 58 incl. edge)
R1 = (164.0, 86.0)                  # rest: in the numbers' row, centred between 4 and 8, 23 px under the number line
SEAT = (164.0, 24.0)                # seated on the brass 4->8 span (top 14 px under the label plates)
LEAN = (12.0, 8.0)                  # M2: px toward the galleon label (over 8, up-right), degrees
ENTER_SLIDE = 24.0                  # M1: emerges 24 px from the pin's side (unit vector R1->pin)
ux, uy = -R1[0], -R1[1]; nrm = (ux * ux + uy * uy) ** 0.5; ux, uy = ux / nrm, uy / nrm
E0 = (R1[0] + ux * ENTER_SLIDE, R1[1] + uy * ENTER_SLIDE)
TX = lambda cx: R4(cx - OX)
TY = lambda cy: R4(cy - OY)

M1, M2, M2E, M3, M5A, M5B, M5C = 'twice-m1', 'twice-m2', 'twice-m2-end', 'twice-m3', 'twice-m5a', 'twice-m5b', 'twice-m5c'
ENT, LEANT, ATT, TRAV, FADE = 0.29, 0.39, 0.15, 0.62, 0.40
PEAK = -0.02                                           # every event peaks/lands 20 ms before its onset

x = [[K(M1, PEAK - ENT), TX(E0[0])], [K(M1, PEAK), TX(R1[0]), 'smooth'],
     [K(M2, PEAK - LEANT), TX(R1[0])], [K(M2, PEAK), TX(R1[0] + LEAN[0]), 'standard'],
     [K(M2E, 0), TX(R1[0] + LEAN[0])], [K(M2E, LEANT), TX(R1[0]), 'standard'],
     [K(M5B, PEAK - TRAV), TX(SEAT[0])], [K(M5B, PEAK), TX(SEAT[0]), 'smooth']]
y = [[K(M1, PEAK - ENT), TY(E0[1])], [K(M1, PEAK), TY(R1[1]), 'smooth'],
     [K(M5B, PEAK - TRAV), TY(R1[1])], [K(M5B, PEAK), TY(SEAT[1]), 'smooth']]
angle = [[K(M2, PEAK - LEANT), 0], [K(M2, PEAK), LEAN[1], 'standard'], [K(M2E, 0), LEAN[1]], [K(M2E, LEANT), 0, 'standard']]
scale_base = [[K(M1, PEAK - ENT), 0.6], [K(M1, PEAK), 1.0, 'decelerate'],
              [K(M5A, PEAK - ATT), 1.0], [K(M5A, PEAK), 1.12, 'smooth'],
              [K(M5B, PEAK - TRAV), 1.12], [K(M5B, PEAK), 1.0, 'smooth']]
# exit (VERIFY 03:50 frames): in B016 the 4->8 leaf folds back (brass-unfold-angle 180->0 from cue size-maybe); the token
# sits on that span, so it fades out over the first 0.30 s of the fold instead of being left behind on the number line.
FOLD = 'size-maybe'
if not (isinstance(track_keys({'use': 'brass-unfold-angle'})[2][0], str) and track_keys({'use': 'brass-unfold-angle'})[2][0] == FOLD):
    die('brass-unfold-angle no longer folds back at ' + FOLD + ': re-check the token exit')
opacity = [[K(M1, PEAK - ENT), 0], [K(M1, PEAK), 1, 'decelerate'], [FOLD, 1], [[FOLD, 0.30], 0, 'accelerate']]
lift = lambda rest, up: [[K(M5A, PEAK - ATT), rest], [K(M5A, PEAK), up, 'smooth'], [K(M5B, PEAK - TRAV), up], [K(M5B, PEAK), rest, 'smooth']]

frag['signals']['pulse-twice-b014'] = {
    'type': 'pulse', 'at': [R4(S[M3] + PEAK - ATT)], 'amount': 0.1, 'attack': ATT, 'release': 0.2,
    'mention': 'B014 "Now a canoe is TWICE a yacht" (the \u201ctwice\u201d token, P054a M3)',
    'sync': 'peak = at+attack = stressed-syllable onset - 20 ms (onset: placed Ravi take voice-14, /t/ burst measured on the waveform, onsets_p054a.json)'}

token_group = {
    'id': 'twice-token', 'type': 'group', 'box': [TX(R1[0]), TY(R1[1]), DW, DH], 'origin': [R4(OX / DW), R4(OY / DH)],
    'time': [K(M1, PEAK - ENT), 'closing-cut'],
    'why': 'P054a (Hadi 02:29): the word "twice" shown as a quoted token printed in the numbers\' green ink. It lives INSIDE the folding rule '
           '(it belongs to the measuring, i.e. to the numbers), so it inherits the rule\'s transform; it fades as its 4->8 leaf folds back in B016; '
           'rest R1 = the numbers\' row between 4 and 8 (clear of every name label by layout, measured in VERIFY).',
    'tracks': {
        'x': x, 'y': y, 'angle': angle, 'opacity': opacity,
        'scale': {'base': scale_base, 'add': [{'signal': 'pulse-twice-b014', 'out': 'scale', 'gain': 1}]}},
    'children': [
        {'id': 'twice-token-shadow', 'type': 'image', 'asset': 'j0069-twice-token-shadow', 'box': [0, 0, DW, DH],
         'time': [K(M1, PEAK - ENT), 'closing-cut'],
         'tracks': {'x': lift(0, 4), 'y': lift(0, 8), 'blur': lift(0, 2.0), 'opacity': lift(1, 0.7)},
         'why': 'contact shadow pass of the sticker (same canvas as the token): at rest 0 px offset (tight 1D sticker shadow); on the M5a lift it '
                'drops away x2 and softens, and returns to contact as the token seats (M5b), so the lift reads as height, not as a scale pop.'},
        {'id': 'twice-token-face', 'type': 'image', 'asset': 'j0069-twice-token', 'box': [0, 0, DW, DH],
         'time': [K(M1, PEAK - ENT), 'closing-cut'],
         'why': 'the \u201ctwice\u201d die-cut sticker itself (1D material stage: thick cream body, ~2 poker chips, numerals\' green ink #184B36, cap 34.3 px).'}],
    'motion': [
        {'event': 'M1 enter', 'cue': M1, 'why': 'Eight is TWICE four: emerges from the hinge pin\'s side (the pin = where the rule measured 4 and 4 again), '
                                                 'scale 0.6->1 and opacity 0->1 decelerate, settles in the numbers\' row 20 ms before /t/. Short slide (24 px) keeps peak speed under 6 px/frame. '
                                                 'Guard: never born while the rule is still dropping in; if it is, M1 starts the moment the rule lands (key offsets carry the delay, see p054a_timing.json guards).'},
        {'event': 'M2 lean', 'cue': M2, 'why': 'meant TWICE a yacht?: tilts 8 deg and leans 12 px toward the galleon label (standard ease, peak 20 ms before /t/), '
                                                 'holds through "yacht?", returns upright in the pause after: acts out the question without answering it.'},
        {'event': 'M3 pulse', 'cue': M3, 'why': 'Now a canoe is TWICE a yacht: one pulse in place (signal pulse-twice-b014). It did not move during the label trade: '
                                                 'the names swapped, twice stayed with the numbers.'},
        {'event': 'M4 none', 'cue': None, 'why': 'anything TWICE yacht\'s number: no motion, the "anything" entrance owns this moment (one primary event; Hadi kept it).'},
        {'event': 'M5a lift', 'cue': M5A, 'why': 'That TWICE: lifts (scale 1.12, shadow x2 and softer), peak 20 ms before /t/: "this one".'},
        {'event': 'M5b seat', 'cue': M5B, 'why': 'belongs to the NUMbers: one eased travel (smooth, 0.62 s so peak speed <= 6 px/frame) from the numbers\' row onto the brass 4->8 span, '
                                                  'landing 20 ms before /n/ together with the span-2 brass glint (same event): twice attaches to the measured doubling.'},
        {'event': 'M5c', 'cue': M5C, 'why': 'not to the WORDS: the galleon and yacht names leave (withdraw-* re-keyed); the token stays seated on the span.'},
        {'event': 'exit', 'cue': 'size-maybe', 'why': 'B016: when the 4->8 leaf it sits on folds back, the token fades in place over the first 0.30 s of the fold (accelerate), '
                                                      'so it never floats detached on the number line; the rule then fades as before.'}]}

# ---- E2: place the group as the top child of folding-rule (idempotent) ----
fr = node('folding-rule')
fr['children'] = [c for c in fr['children'] if c.get('id') != 'twice-token'] + [token_group]

# ---- E7: brass glints ----
s2 = node('matching-brass-span-2')
s2['time'] = [K(M5B, PEAK - 0.16), K(M5B, PEAK + 0.45)]
s2['tracks'] = {'opacity': [[K(M5B, PEAK - 0.16), 0], [K(M5B, PEAK), 0.76], [K(M5B, PEAK + 0.30), 0.76], [K(M5B, PEAK + 0.45), 0]],
                'stretchX': -1, 'sweep': [[K(M5B, PEAK - 0.16), 1.42], [K(M5B, PEAK + 0.45), -0.42]]}
s2['why'] = ('P054a M5b: the 4->8 brass leaf glints as the \u201ctwice\u201d token lands on it (opacity 0.76 at NUMbers onset - 20 ms): '
             'the same event as the seat, not a second cue. Re-keyed from the old "arithmetic relationship" words.')
s1 = node('matching-brass-span-1')
s1['time'] = [K(M5B, PEAK - 0.16), K(M5B, PEAK + 0.45)]
s1['tracks'] = {'opacity': 0}
s1['why'] = 'superseded by twice token seat, P054a: a second glint (0->4) on "TWICE" would be a second event inside M5a. Retired (never visible).'

# ---- E8: names leave on WORDS (galleon + yacht; "anything" keeps its timing) ----
for wid in ('withdraw-galleon', 'withdraw-yacht'):
    n = node(wid)
    t0 = cue_time_local = None
    ys = n['tracks']['y']
    def kt(k):
        return CUE[k[0]] + k[1] if isinstance(k, list) else float(k)
    t0 = kt(ys[0][0])
    new_start = L(S[M5C] + PEAK)
    for tk in ('y', 'x'):
        n['tracks'][tk] = [[[M5C, round(L(S[M5C] + PEAK) - CUE[M5C] + (kt(k[0]) - t0), 6)]] + k[1:] for k in n['tracks'][tk]]
    n['tracks']['opacity'] = [[K(M5C, PEAK), 1.0], [K(M5C, PEAK + FADE), 0.0, 'accelerate']]
    n['why'] = ('P054a M5c: the name card leaves on "not to the WORDS": lift/fly-off (shape unchanged) and fade both start 20 ms before /w/, '
                'fade 0.40 s exit ease accelerate = cubic-bezier(0.4,0,1,1); the \u201ctwice\u201d token stays seated on the numbers\' rule.')

# ---- beats B013-B015: story layer + on-screen text ----
LAYERS = {
    'B013': 'P054a: a quoted \u201ctwice\u201d sticker in the numbers\' green ink emerges from the hinge pin on "Eight is TWICE four" and rests in the numbers\' row between 4 and 8; '
            'on "meant TWICE a yacht?" it leans toward the galleon label without touching it (acts out the question).',
    'B014': 'P054a: the \u201ctwice\u201d token does not move while the labels trade (the names swap, twice stays with the numbers) and pulses once in place on "canoe is TWICE".',
    'B015': 'P054a: no token motion on "anything TWICE" (the anything entrance owns it); on "That TWICE" the token lifts, on "NUMbers" it seats on the brass 4->8 span with the span glint, '
            'on "WORDS" the galleon and yacht names leave; the token stays on the rule and leaves with it in B016.'}
for b in frag['beats']:
    if b['id'] not in LAYERS: continue
    lay = b['visual']['layers']
    lay[:] = [l for l in lay if not str(l.get('why', '')).startswith('P054a:')]
    for l in lay:
        l['why'] = l['why'].replace('the brass rule glints 0-4 and 4-8; ', '')
    lay.append({'layer': 'teaching', 'why': LAYERS[b['id']]})
    ost = b['written']['on_screen_text']
    if '\u201ctwice\u201d' not in ost: ost.append('\u201ctwice\u201d')

# no use of the retired root cues left in this fragment
blob = json.dumps(frag)
for c in ('arithmetic-arithmetic', 'arithmetic-relation'):
    if c in blob: die('fragment still uses cue ' + c)

save(FRAG, frag)

# ---- report (stdout + p054a_timing.json next to the script, scene + local times) ----
rep = {'clock_chain': [n.get('id') for n in anc if n.get('clock')],
       'guards': {'rule_rest_local': R4(RULE_REST), 'm1_delay_s': DELAY['twice-m1'],
                  'note': 'm1_delay_s > 0 = the rule was still dropping in at the M1 onset (rule cues keyed to the old take); M1 waits for it. Re-snap B013 rule cues to the placed take and re-run -> 0.'},
       'onsets': {k: {'clip': ON['onsets'][k]['clip'], 'offset': ON['onsets'][k]['offset'], 'scene': R4(S[k]), 'cue_local': CUE[k]} for k in S},
       'events_scene': {'M1_enter': [R4(S[M1] + PEAK - ENT), R4(S[M1] + PEAK)], 'M2_lean_peak': R4(S[M2] + PEAK),
                        'M2_return': [R4(S[M2E]), R4(S[M2E] + LEANT)], 'M3_pulse_peak': R4(S[M3] + PEAK),
                        'M5a_lift_peak': R4(S[M5A] + PEAK), 'M5b_travel': [R4(S[M5B] + PEAK - TRAV), R4(S[M5B] + PEAK)],
                        'M5c_fade': [R4(S[M5C] + PEAK), R4(S[M5C] + PEAK + FADE)]}}
open(os.path.join(HERE, 'p054a_timing.json'), 'w').write(json.dumps(rep, indent=1) + '\n')
print(json.dumps(rep, indent=1))
