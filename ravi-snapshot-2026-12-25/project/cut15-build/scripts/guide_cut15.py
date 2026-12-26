"""Cut 15 guide/manifest update: Unit 2 FINAL (2748 frames) replaces Cut 14 Unit 2 (2782).
Unit 2 local frame map = the pauses of unit2-ravi-v1/scripts/build_audio_u2v1.py (voice takes moved whole).
Words and voice ranges move with their take (offset of the take start); cue firsts use the picture map;
cue lasts = next cue first - 1. Units 3-6 shift by DELTA. Unit 1 untouched. Words text never edited."""
import csv, io, json, re, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
SRC = P + '/work/cut14'; DST = P + '/work/cut15'
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
OLD2, NEW2 = 2782, 2748
U2_START = 1357
DELTA = NEW2 - OLD2
assert DELTA == sum(d for _, d in PAUSES) == -34
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
def ts(fr): s = (fr - 1) / 30; return f'{int(s // 60):02d}:{s % 60:06.3f}'
def read(path):
    raw = open(path, encoding='utf-8-sig').read()
    rows = list(csv.DictReader(io.StringIO(raw)))
    return raw, rows, list(rows[0].keys())
def write(path, raw, rows, fields):
    o = io.StringIO(); w = csv.DictWriter(o, fieldnames=fields, lineterminator='\r\n' if '\r\n' in raw else '\n')
    w.writeheader(); w.writerows(rows); open(path, 'w', encoding='utf-8-sig').write(o.getvalue())

# ---- Cues.csv
raw, cues, cf = read(SRC + '/Guide/Cues.csv')
u2 = [r for r in cues if r['Unit'] == '2']
take_off = {}
for r in u2:
    vf = int(r['Voice local first']); take_off[r['Cue']] = shift(vf) - vf
newfirst = [shift(int(r['Local first'])) for r in u2]
assert newfirst[0] == 1 and newfirst == sorted(newfirst) and len(set(newfirst)) == len(newfirst)
for i, r in enumerate(u2):
    lf = newfirst[i]; ll = (newfirst[i + 1] - 1) if i + 1 < len(u2) else NEW2
    off = take_off[r['Cue']]
    vlf = int(r['Voice local first']) + off; vll = int(r['Voice local last']) + off
    assert lf <= vlf <= vll and vll <= NEW2 + 0, (r['Cue'], lf, vlf, vll)
    r['Local first'], r['Local last'] = str(lf), str(ll)
    r['Master first'], r['Master last'] = str(U2_START + lf - 1), str(U2_START + ll - 1)
    r['Voice local first'], r['Voice local last'] = str(vlf), str(vll)
    r['Voice master first'], r['Voice master last'] = str(U2_START + vlf - 1), str(U2_START + vll - 1)
    r['Picture'] = 'opening/Picture-02-FINAL.blend'
for r in cues:
    if int(r['Unit']) >= 3:
        for c in ('Master first', 'Master last', 'Voice master first', 'Voice master last'):
            if r[c]: r[c] = str(int(r[c]) + DELTA)
for r in cues:
    mf, ml, lf, ll = (int(r[c]) for c in ('Master first', 'Master last', 'Local first', 'Local last'))
    r['Start'], r['End'] = ts(mf), ts(ml + 1)
    if r['Unit'] == '2':
        r['Local start'], r['Local end'] = ts(lf), ts(ll + 1)
write(DST + '/Guide/Cues.csv', raw, cues, cf)
# check Unit 1 rows unchanged
_, old_cues, _ = read(SRC + '/Guide/Cues.csv')
for a, b in zip(old_cues, cues):
    if a['Unit'] == '1': assert a == b
    assert a['Words'] == b['Words'] and a['Cue'] == b['Cue']

# ---- compact cue sheet from the full sheet
raw3, comp, f3 = read(SRC + '/Direction-Cues-01-06.csv')
newcomp = [{k: full[k] for k in f3} for full in cues]
write(DST + '/Direction-Cues-01-06.csv', raw3, newcomp, f3)

# ---- Words.csv
raw2, words, wf = read(SRC + '/Guide/Words.csv')
for r in words:
    u = int(r['Unit'])
    if u == 2:
        lf = int(r['Local frame']) + take_off[r['Cue']]
        assert 1 <= lf <= NEW2
        r['Local frame'] = str(lf); r['Master frame'] = str(U2_START + lf - 1); r['Local start'] = ts(lf)
    elif u >= 3:
        r['Master frame'] = str(int(r['Master frame']) + DELTA)
    if u >= 2:
        r['Start'] = ts(int(r['Master frame']))
write(DST + '/Guide/Words.csv', raw2, words, wf)

# ---- SRT (frame based; Unit 2 lines move with the take of the cue they start in)
def ms(t): h, m, rest = t.split(':'); s, x = rest.split(','); return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(x)
def fmt(v): return f'{v // 3600000:02d}:{v // 60000 % 60:02d}:{v // 1000 % 60:02d},{v % 1000:03d}'
def fr(v): return round(v * 30 / 1000) + 1          # 1-based frame whose start is v
def back(f): return round((f - 1) * 1000 / 30)
oldspans = [(int(r['Master first']), int(r['Master last']), r) for r in old_cues]
def cue_at(f):
    for a, b, r in oldspans:
        if a <= f <= b: return r
    return oldspans[-1][2]
txt = open(SRC + '/Guide/Direction-Cut-14.srt', encoding='utf-8').read()
def rep(mo):
    a, b = ms(mo.group(1)), ms(mo.group(2)); fa, fb = fr(a), fr(b)
    c = cue_at(fa); u = int(c['Unit'])
    if u == 1: return mo.group(0)
    if u == 2: d = take_off[c['Cue']]
    else: d = DELTA
    return fmt(back(fa + d)) + ' --> ' + fmt(back(fb + d))
srt = re.sub(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)', rep, txt)
open(DST + '/Guide/Direction-Cut-15.srt', 'w', encoding='utf-8').write(srt)
strip = lambda s: [l for l in s.splitlines() if '-->' not in l]
assert strip(srt) == strip(txt)

# ---- production.json
p = json.load(open(SRC + '/production.json'))
u = p['units'][1]; u['frames'] = NEW2; u['scene'] = 'opening/Picture-02-FINAL.blend'; u['stem'] = 'Direction-02-FINAL'
assert p['mix_frames'][1:3] == [1391, 1391]; p['mix_frames'][1:3] = [NEW2 // 2, NEW2 - NEW2 // 2]
p['edition'] = 'Direction • Units 01–06 • Cut 15'; p['timeline'] = 'Direction-Cut-15.blend'
p['cut'] = '15'; p['movie'] = 'Direction-Units-01-06-Cut-15.mp4'
json.dump(p, open(DST + '/production.json', 'w'), indent=2, ensure_ascii=False); open(DST + '/production.json', 'a').write('\n')
print(json.dumps(dict(take_off=take_off, frames=sum(x['frames'] for x in p['units']), mix=p['mix_frames'],
                      u3_first=[r['Master first'] for r in cues if r['Unit'] == '3'][0])))
