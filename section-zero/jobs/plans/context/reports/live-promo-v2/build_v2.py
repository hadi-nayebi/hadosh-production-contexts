#!/usr/bin/env python3
"""LIVE-PROMO-PREP-V2: live candidate v2 = live head d93aa84 + ONLY the verified voice rows inside B001-B035.1:
  row 8954 TX-B015-ARITH, row 10092 TX-B019-PROPERTY, row 9221 TX-B035-BRIDGE (B035 locked take + new B035.1).
Everything else (B020 gap row 6150, pulse rows 6035/6124, B028-29 pulses, B030/31 nudge, B001-B005 staging work,
B036-B039 staging/parity work, compiler/tools changes) stays at live's bytes; live's B036-B039 is moved later only by
the canonical plans/context/time_insert.py.
Each row's decisions are replayed as written in that row's recipe (work/8954/edits.py+retime.py, work/10092/edits.py+retime.py,
work/9221 changeset): values are copied from the staging candidate (byte-exact staging fragments in ../live-promo/cand) and
re-based by the beat-start offset, never typed by hand. Takes are copied byte-exact from staging.
Usage: build_v2.py OUT_DIR   (OUT_DIR must be a fresh copy of live with writable (non-hardlinked) json files)"""
import json, os, shutil, subprocess, sys, hashlib, copy
HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.path.expanduser('~/workspace/section-zero/polish')
TI = PL + '/plans/context/time_insert.py'
CAND = PL + '/work/live-promo/cand'
OUT = os.path.abspath(sys.argv[1])
SC = OUT + '/system/scenes'
ROOT = SC + '/section-zero-b001-035.final.json'
LOG = []

def ld(p): return json.load(open(p))
def sv(p, d):
    if os.path.exists(p): os.remove(p)          # break any hardlink before writing
    open(p, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
def frag(n): return SC + f'/section-zero/{n}.json'
def cfrag(n): return CAND + f'/system/scenes/section-zero/{n}.json'
def beat(d, bid): return [b for b in d['beats'] if b['id'] == bid][0]
def clip(d, cid):
    for run, lst in d['audio_runs'].items():
        for c in lst:
            if c.get('id') == cid: return run, c
    raise KeyError(cid)
def shift_num(x, off): return round(x + off, 6)
def ti_dry(at, delta):
    rp = f'{HERE}/tidry_{at}_{delta}.json'
    subprocess.run([sys.executable, TI, ROOT, '--at', repr(at), '--delta', repr(delta), '--dry-run', '--report', rp], capture_output=True, text=True)
    return ld(rp)['flags']
def ti(at, delta, allow=()):
    fl = ti_dry(at, delta)
    bad = [f for f in fl if f['kind'] != 'music-edit-spans-T' and (f['kind'], f['where']) not in allow]
    assert not bad, ('dry-run refused, nothing written', at, delta, bad)
    r = subprocess.run([sys.executable, TI, ROOT, '--at', repr(at), '--delta', repr(delta), '--force',
                        '--report', f'{HERE}/ti_{at}_{delta}.json'], capture_output=True, text=True)
    rep = ld(f'{HERE}/ti_{at}_{delta}.json')
    LOG.append({'time_insert': {'at': at, 'delta': delta, 'rc': r.returncode, 'flags': rep['flags'],
                'warnings': rep.get('warnings'), 'files_changed': rep['files_changed'], 'written': rep['written']}})
    assert rep['written'], rep
def take(rel):
    dst = SC + '/' + rel; src = CAND + '/system/scenes/' + rel
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst): os.remove(dst)
    shutil.copyfile(src, dst)
    LOG.append({'take': rel, 'sha256': hashlib.sha256(open(dst, 'rb').read()).hexdigest()})

# ---------------- row 8954 TX-B015-ARITH (B015 window 74.945-83.412 on live) ----------------
T1, D1 = 83.412, 6.0038
assert beat(ld(frag('b011-015')), 'B015')['end'] == T1
ti(T1, D1)                                   # insert first (as row 9221 did), then place the longer take into the new room
d, c = ld(frag('b011-015')), ld(cfrag('b011-015'))
b = beat(d, 'B015')
b['written']['narration'] = beat(c, 'B015')['written']['narration']
r, lc = clip(d, 'voice-15'); _, cc = clip(c, 'voice-15')
assert lc['time'][0] == cc['time'][0] == 75.0371
lc.clear(); lc.update(copy.deepcopy(cc))
d['assets']['ravi-b015']['note'] = c['assets']['ravi-b015']['note']
sig = d['signals']['pulse-8-b012-15']; assert sig['at'][2] == 78.022, sig['at']
sig['at'][2] = c['signals']['pulse-8-b012-15']['at'][-1]          # 78.4671 = new-take EIGHT onset 78.6371 - 0.02 - attack 0.15 (row 8954)
sig['sync'] = sig['sync'] + ' | B015 firing moved to the NEW Ravi take (row 8954): EIGHT onset 3.60 s in clip at 75.0371 -> film 78.6371, at = onset - 0.17.'
# Row 8954 also moved the folding-rule fade +6.0038 (film-local keys) "to after the new voice end". NOT carried: on
# staging the insert shifted every key after T, so +6 there kept the fade after the voice; here time_insert inserts a
# HOLD in the film clock (frames = pre-insert frames shifted), so live's fade (teaching-local 80.953 = global 84.52,
# after T) already lands at 90.52, after the new voice end 86.99. Moving it +6 again made the brass rule hang over B016
# (identity render 2026-12-13: B016 @live 87.595 differed, 5438 px). Same intent, no edit.
sv(frag('b011-015'), d)
beat(d, 'B015')['end'] = round(T1 + D1, 6)    # row 8954: B015 end 83.412 -> 89.4158
sv(frag('b011-015'), d)
take('assets/voice/lines/placeholder-ravi/B015_anything-twice.wav')

# ---------------- row 10092 TX-B019-PROPERTY (B019 window now 112.8488-120.6158) ----------------
d, c = ld(frag('b016-020')), ld(cfrag('b016-020'))
b = beat(d, 'B019'); T2 = b['end']; assert abs(b['start'] - 112.8488) < 1e-6 and abs(T2 - 120.6158) < 1e-6, (b['start'], T2)
cb = beat(c, 'B019'); off = b['start'] - cb['start']; assert abs(off) < 1e-6
D2 = round(cb['end'] - cb['start'] - (b['end'] - b['start']), 6)            # 2.27735
ti(round(T2, 6), D2)
d = ld(frag('b016-020')); b = beat(d, 'B019')
b['end'] = round(T2 + D2, 6)
b['written']['narration'] = cb['written']['narration']
r, lc = clip(d, 'voice-19'); _, cc = clip(c, 'voice-19')
lc.clear(); lc.update(copy.deepcopy(cc))
d['assets']['ravi-b019']['note'] = c['assets']['ravi-b019']['note']
sv(frag('b016-020'), d)
take('assets/voice/lines/placeholder-ravi/voice-19.wav')

# ---------------- row 9221 TX-B035-BRIDGE (B035 locked take + new B035.1, 5.6 s slot at B035 end) ----------------
d, c = ld(frag('b031-035')), ld(cfrag('b031-035'))
b = beat(d, 'B035'); cb = beat(c, 'B035'); T3 = round(b['end'], 6)
off = b['start'] - cb['start']                                              # +0.465 (row 6150 not carried)
D3 = round(beat(c, 'B035.1')['end'] - beat(c, 'B035.1')['start'], 6)        # 5.6
# Live's B036 picture (node b036-world, 3D space 'b036') starts 2.04 s BEFORE B035 ends, and its camera drop moves
# continuously from that first key through B036 ("continuous from B035's last frame"). An exact hold at B035's end would
# freeze the drop mid-move (time_insert refuses: moving-across-T). So the hold goes in where that picture starts:
# B035's own picture holds 5.6 s there while B035's voice line finishes untouched (voice-035 is left in place: it is the
# one allowed audio-spans-T flag, time_insert leaves a flagged clip unmoved), then B035.1 is spoken over the held frame,
# and live's drop + B035 tail play exactly as live, ending into B036 with the same 2.04 s lead.
F36 = ld(frag('b036-040'))
# node time is film-local (held clock above it, = live 248.5997); the space camera keys are global scene time
assert [n for n in F36['nodes']['film'] if n.get('id') == 'b036-world'][0]['time'][0] == 248.5997
TINS = F36['spaces']['b036']['camera']['tracks']['eye']['keys'][0][0]
assert abs(TINS - (248.5997 + D1 + D2)) < 1e-4 and TINS < T3, TINS
# Walk back to the first instant where nothing in the picture is mid-move (dry-run only; nothing written while searching).
import re
for _ in range(400):
    fl = [f for f in ti_dry(TINS, D3) if f['kind'] != 'music-edit-spans-T' and (f['kind'], f['where']) != ('audio-spans-T', 'audio/voice-035')]
    if not fl: break
    cands = []
    for f in fl:
        m = re.search(r'local ([\d.]+) inside moving segment ([\d.]+)->', f['detail'])
        if m: cands.append(TINS - (float(m.group(1)) - float(m.group(2))) - (1e-4 if abs(float(m.group(1)) - float(m.group(2))) < 1e-6 else 0))
        m = re.search(r'segment ([\d.]+)->', f['detail'])
        if m and 'local' not in f['detail']: cands.append(float(m.group(1)))
        if 'arrives and leaves at key' in f['detail']: cands.append(TINS - 1e-3)
    assert cands, fl
    TINS = round(min(cands), 6)
LOG.append({'b035_hold_point': TINS, 'b035_end': T3, 'search_flags_left': fl})
ti(TINS, D3, allow={('audio-spans-T', 'audio/voice-035')})
d = ld(frag('b031-035'))
b = beat(d, 'B035')
b['end'] = T3                                   # beat ends >= the hold point moved; B035 keeps its window
for x in d['beats']:
    pass
for k in ('narration', 'narration_source'):
    if k in cb['written']: b['written'][k] = cb['written'][k]
b['audio']['voice'] = cb['audio']['voice']
for i, ly in enumerate(b['visual'].get('layers', [])):
    if i < len(cb['visual'].get('layers', [])) and 'why' in ly: ly['why'] = cb['visual']['layers'][i]['why']
nb = copy.deepcopy(beat(c, 'B035.1')); nb['start'] = T3; nb['end'] = round(T3 + D3, 6)
nb['visual']['notes'] = nb['visual']['notes'].replace('250.17-255.77', f'{T3:.2f}-{T3 + D3:.2f}')
i = [x['id'] for x in d['beats']].index('B035'); d['beats'].insert(i + 1, nb)
r, lc = clip(d, 'voice-035'); rc, cc = clip(c, 'voice-035')
for k in ('asset', 'why', 'voices'): lc[k] = copy.deepcopy(cc[k])
assert abs((lc['time'][1] - lc['time'][0]) - (cc['time'][1] - cc['time'][0])) < 1e-6
_, cc1 = clip(c, 'voice-035-1'); n1 = copy.deepcopy(cc1)
n1['time'] = [shift_num(t, off) for t in cc1['time']]; assert abs(n1['time'][0] - (T3 + 0.2)) < 1e-4, (n1['time'], T3)
d['audio_runs'][r].insert(d['audio_runs'][r].index(lc) + 1, n1)
d['assets']['ravi-b035'] = copy.deepcopy(c['assets']['ravi-b035'])
d['assets']['ravi-b035-1'] = copy.deepcopy(c['assets']['ravi-b035-1'])
# B035.1 slower re-take (row 14270 follow-up, 2026-12-13 ~10:00 EST): v1 take 6.07 syl/s by this report's method (above
# 4.8-5.4); new take 5.167 s / 5.11 syl/s, ASR exact, same clip start, window unchanged. Same edit as staging queue
# 1797174223908-LIVE-PROMO-PREP-V2, applied by work/b351-retake/edit_stage.py (clip end, asset sha/note).
sys.path.insert(0, PL + '/work/b351-retake'); import edit_stage
d = edit_stage.fix(d)
sv(frag('b031-035'), d)
take('assets/audio/voice/placeholder-ravi/B035_ravi.wav')
_dst = SC + '/assets/audio/voice/placeholder-ravi/B035.1_ravi.wav'
if os.path.lexists(_dst): os.remove(_dst)
shutil.copyfile(edit_stage.TAKE, _dst)
LOG.append({'take': 'assets/audio/voice/placeholder-ravi/B035.1_ravi.wav (b351 re-take)', 'sha256': hashlib.sha256(open(_dst, 'rb').read()).hexdigest()})

# ---------------- root provenance ----------------
R = ld(ROOT)
R['provenance'] = R['provenance'].rstrip() + (' | LIVE CANDIDATE v2 (LIVE-PROMO-PREP-V2): live d93aa84 + rows 8954 TX-B015-ARITH, '
  f'10092 TX-B019-PROPERTY, 9221 TX-B035-BRIDGE only; time_insert holds at {T1}+{D1}, {round(T2,6)}+{D2}, {TINS}+{D3} '
  f'(B035.1 window {T3}-{round(T3+D3,6)}); every other staging change not carried; built by work/live-promo-v2/build_v2.py.')
# integration.playUntil (live plays only up to it; 'a number = seconds') = live's B039 end 278.907; time_insert does not
# own integration fields, so follow the inserts here: new B039 end.
assert R['integration']['playUntil'] == 278.907, R['integration']['playUntil']
F36 = ld(frag('b036-040')); R['integration']['playUntil'] = beat(F36, 'B039')['end']
LOG.append({'playUntil': [278.907, R['integration']['playUntil']]})
sv(ROOT, R)
json.dump(LOG, open(HERE + '/build_v2.log.json', 'w'), indent=1)
print(json.dumps(LOG, indent=1)[:4000])
