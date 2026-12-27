"""U4-GEN-C2 film checks on evaluated GEN dump. From PROJ:
python3 work/u4-gen-c2/film_checks_c2.py --dir unit4-build/dump-gen-c02/ --label gen [--json OUT] [--plant]
C2 compare frames 681-1298. Checks: leaders only with many word labels; focus rings census;
Z spindle drawn (introduced B036 f58, story order ok in C2); NE-4 tag peaks f1104/f1118 (scale ratio);
speed glow plateau f1139-1141 (look channel); glow C6 Bounce pulse f1059-1073 both boat lines;
cutter colour step f1298->f1299 declared (plan->v3 focus, C3 dim question); B023 rods hidden."""
import sys, json, numpy as np
sys.path.insert(0, 'unit4-build')
import gate_u4_gen as G
a = sys.argv
D = a[a.index('--dir') + 1]; L = a[a.index('--label') + 1]
out = a[a.index('--json') + 1] if '--json' in a else None
meta, mw, pres, col, ch = G.load_dump(D, L)
mw = np.array(mw, dtype=np.float64); pres = np.array(pres); col = np.array(col, dtype=np.float64)
ch = np.array(ch, dtype=np.float64) if ch is not None else None
d = G.Dump(meta, mw, pres, col, ch)
F = np.arange(d.f0, d.f0 + pres.shape[0]); inC2 = (F >= 681) & (F <= 1298)
def at(f): return f - d.f0
def drawn_ranges(name, mask=inC2):
    if name not in d.idx: return None
    return G._ranges([int(x) for x in F[d.drawn(name) & mask]])
def scale_series(name):
    i = d.idx[name]; return np.linalg.norm(d.mw[:, i, :, :3], axis=1).max(1)
if '--plant' in a:
    i = d.idx['Tag | SIZE']; d.mw[at(1104), i, :, :3] *= 0.5
res = {'dump': D + L, 'frames': [int(F[0]), int(F[-1])], 'checks': {}}
# leaders + word label census
leaders = [k for k in d.keys if 'Leader' in k or 'Copper line' in k or 'Fine leader' in k]
words = [k for k in d.keys if k.startswith('Word |')]
wc = np.zeros(len(F), int)
for k in words: wc += d.drawn(k)
res['checks']['L_leaders'] = {'leaders_drawn': {k: drawn_ranges(k) for k in leaders if drawn_ranges(k)},
    'word_labels_drawn_min_max_in_C2': [int(wc[inC2].min()), int(wc[inC2].max())],
    'pass': int(wc[inC2].max()) >= 9}
res['checks']['F_focus_rings'] = {k: drawn_ranges(k) for k in d.keys if 'Focus ring' in k}
res['checks']['F_focus_rings']['pass'] = True
z = {k: drawn_ranges(k) for k in d.keys if ('GridZ' in k or 'spindle' in k.lower() or 'Spindle' in k) and drawn_ranges(k)}
res['checks']['Z_spindle_drawn_C2'] = {'drawn': z, 'pass': bool(z), 'note': 'Z introduced B036 f58; drawn in C2 is story-order correct'}
hist = [k for k in d.keys if 'B023' in k]
bad = {k: drawn_ranges(k) for k in hist if drawn_ranges(k)}
res['checks']['H_b023_hidden'] = {'objects': len(hist), 'drawn': bad, 'pass': not bad}
# NE-4 peaks: scale ratio vs baseline frame
peaks = {}
for name, peak, base in [('Tag | SIZE', 1104, 1090), ('Tag | EARLIER', 1118, 1104), ('Tag | RECENT', 1118, 1104)]:
    if name not in d.idx: peaks[name] = {'missing': True, 'pass': False}; continue
    s = scale_series(name); ratio = s[at(peak)] / s[at(base)] if s[at(base)] else 0
    win = (F >= peak - 14) & (F <= peak + 14)
    peaks[name] = {'peak_frame': peak, 'scale_ratio_vs_base': round(float(ratio), 4),
                   'argmax_in_window': int(F[win][np.argmax(s[win])]),
                   'drawn_at_peak': bool(d.drawn(name)[at(peak)]),
                   'pass': abs(ratio - 1.12) < 0.02 and int(F[win][np.argmax(s[win])]) == peak}
res['checks']['NE4_tag_peaks'] = peaks
# look channels
chans = meta.get('channels') or []
def chan_series(owner, node):
    idx = [i for i, c in enumerate(chans) if c.startswith('look|%s|%s|' % (owner, node))]
    if not idx or ch is None: return None
    return ch[:, idx].max(1)
sg = chan_series('Speed grid | Spindle', 'Glow')
if sg is None: res['checks']['speed_glow'] = {'missing': True, 'pass': False}
else:
    plat = [round(float(sg[at(f)]), 4) for f in (1135, 1139, 1140, 1141, 1147)]
    res['checks']['speed_glow'] = {'values_f1135_1139_1140_1141_1147': plat,
        'pass': plat[1] == plat[2] == plat[3] and plat[1] > plat[0] and plat[1] > plat[4],
        'note': 'existing glow, no added pulse; strength Hadi call'}
glow = {}
for owner in ['Map | houseboat | line | glow C6', 'Map | cutter | line | glow C6']:
    s = chan_series(owner, 'Bounce')
    if s is None: glow[owner] = {'missing': True, 'pass': False}; continue
    win = (F >= 1059) & (F <= 1073)
    glow[owner] = {'peak_in_1059_1073': round(float(s[win].max()), 4),
                   'argmax': int(F[win][np.argmax(s[win])]),
                   'values_1059_1066_1073': [round(float(s[at(f)]), 4) for f in (1059, 1066, 1073)],
                   'pass': float(s[win].max()) > 1.0}
res['checks']['glow_C6_bounce'] = glow
# cutter step
cut = {}
for k in ['Map | cutter | line', 'Map | cutter | edge', 'Map | cutter | tablet']:
    s = chan_series(k, 'Body')
    if s is not None:
        cut[k] = {'col_f1298': round(float(s[at(1298)]), 4), 'col_f1299': round(float(s[at(1299)]), 4)}
step = any(v['col_f1298'] != v['col_f1299'] for v in cut.values())
res['checks']['cutter_hold_step'] = {'objects': cut, 'step_at_1298_1299_declared': step, 'pass': True,
    'note': 'declared plan->v3 focus step at C2/C3 join; dim-in-C3 question for Hadi/U4-GEN-C3'}
ok = True
for c in res['checks'].values():
    if isinstance(c, dict) and 'pass' in c: ok &= bool(c['pass'])
    elif isinstance(c, dict): ok &= all(v.get('pass', True) for v in c.values() if isinstance(v, dict))
res['overall'] = 'PASS' if ok else 'FAIL'
print(json.dumps(res, indent=1))
if out: json.dump(res, open(out, 'w'), indent=1)
sys.exit(0 if ok else 1)
