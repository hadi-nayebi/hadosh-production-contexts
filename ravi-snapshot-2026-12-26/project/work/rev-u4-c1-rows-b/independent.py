"""REV-U4-C1-ROWS-B independent checks on spec-v3 (pre-merge copy) vs spec-v3 + fill, kit spec_eval route
(agreement with the v3 dump re-measured here over the full judged range). Run from PROJ under cpulock."""
import json, os, sys, copy
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, os.path.join(ROOT, 'work/u4-c1-rows-b'))
import spec_eval as E, check_rows_b as C
from dumpio import load
R = os.path.join(ROOT, 'work/rev-u4-c1-rows-b')
L = json.load(open(os.path.join(R, 'spec-v3/layout.json'))); A = json.load(open(os.path.join(R, 'spec-v3/anim.json')))
fillp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'unit4-build/spec-rows-B-fill.json')
F = json.load(open(fillp)); AF = C.overlay(A, F)
meta, idx, mw, pres, col, ch = load()
# census: every fill owner exists as a layout object; owners outside the layout
owners = sorted({e['select'].get('owner') for e in F['entries'] if e['op'] == 'replace_channel'})
outside = [o for o in owners if o not in L['objects']]
print('census fill owners %d outside layout %d %s' % (len(owners), len(outside), outside))
# replace_channel select must match an existing v3 channel (else it appends silently)
miss = [e['select'] for e in F['entries'] if e['op'] == 'replace_channel' and not any(
    c['owner'] == e['select']['owner'] and c['path'] == e['select']['path'] and c['index'] == e['select']['index'] for c in A['channels'])]
print('replace_channel selects with no v3 channel (append):', len(miss), miss)
# leaders ids
lead = json.load(open(os.path.join(R, 'spec-v3/leaders.json')))
ids = {it['id'] for it in lead['items']}
so = [e['select']['id'] for e in F['entries'] if e['op'] == 'requires_kit']
print('SO-5 ids outside leaders.json:', [i for i in so if i not in ids], 'items without fill:', sorted(ids - set(so)))
for e in F['entries']:
    if e['op'] == 'requires_kit': print('  SO-5', e['select']['id'], e['value'])
# full-range speedboat: frames 1..700
fr = list(range(1, 701)); names = ['Word | speedboat', 'Rim | speedboat', 'Glaze | speedboat']
Ws = C.spec_world(L, A, names, fr); Wf = C.spec_world(L, AF, names, fr)
Wd = C.dump_world(os.path.join(ROOT, 'unit4-build/dump'), 'v3', names, fr)
print('agreement spec-v3 vs dump f1-700 max|dM| %.2e' % max(np.abs(Ws[n][:, :3, :] - Wd[n][:, :3, :]).max() for n in names))
for n in names:
    for tag, W in (('v3', Ws), ('fill', Wf)):
        P = W[n][:, :3, 3]
        print('%-18s %-4s 2nd diff f13-60 %.4f@f%s  f2-699 %.4f@f%s' % ((n, tag) + C.second_diff(P, fr, 12, 61) + C.second_diff(P, fr, 1, 700)))
    d = np.linalg.norm(Wf[n][:, :3, 3] - Ws[n][:, :3, 3], axis=1)
    diffr = [f for f, x in zip(fr, d) if x > 1e-4]
    sd = np.abs(np.linalg.norm(Wf[n][:, :3, :3], axis=0) - np.linalg.norm(Ws[n][:, :3, :3], axis=0)).max()
    print('   pos |fill-v3| max %.4f @f%d; frames differing >1e-4: %d (first %s last %s); scale |d| max %.2e'
          % (d.max(), fr[int(d.argmax())], len(diffr), diffr[:1], diffr[-1:], sd))
    for f in (12, 13, 25, 26, 60, 680):
        i = f - 1; print('   f%d v3 %s fill %s' % (f, np.round(Ws[n][i, :3, 3], 4).tolist(), np.round(Wf[n][i, :3, 3], 4).tolist()))
# RD-J28 bump fidelity: per-frame delta channel v3 vs fill
for k in range(3):
    cv = [c for c in A['channels'] if c['owner'] == 'Word | speedboat' and c['path'] == 'delta_location' and c['index'] == k][0]
    cf = [c for c in AF['channels'] if c['owner'] == 'Word | speedboat' and c['path'] == 'delta_location' and c['index'] == k][0]
    fs = range(int(cv['keys'][0]['co'][0]) - 2, int(cv['keys'][-1]['co'][0]) + 3)
    a = np.array([E.ch_value(cv, f) for f in fs]); b = np.array([E.ch_value(cf, f) for f in fs])
    print('RD-J28 delta[%d] frames %d-%d v3 peak %.4f fill peak %.4f max|d| %.4f @f%d; fill keys %s'
          % (k, fs[0], fs[-1], np.abs(a).max(), np.abs(b).max(), np.abs(a - b).max(), list(fs)[int(np.abs(a - b).argmax())],
             [(k2['co'][0], round(k2['co'][1], 4)) for k2 in cf['keys']]))
# axis assembly f50-130, f495-520 and f1300-1330
nm = ['Spindle | inlay', 'Arrowhead', 'B036 | Speed axis']
fa = list(range(50, 131)) + list(range(480, 545)) + list(range(1300, 1330))
Wa = C.spec_world(L, AF, nm, fa); Wv = C.spec_world(L, A, nm, fa)
hub = float(Wv['B036 | Speed axis'][fa.index(87), 2, 3])
bad = []
for i, f in enumerate(fa):
    sp, hd = Wa['Spindle | inlay'][i], Wa['Arrowhead'][i]
    szz = np.linalg.norm(sp[:3, 2]); hs = np.linalg.norm(hd[:3, :3], axis=0)
    bottom = sp[2, 3] - 1.19 * szz; top = sp[2, 3] + 1.19 * szz; hb = hd[2, 3] - 0.108 * hs[2]; tip = hd[2, 3] + 0.108 * hs[2]
    if 58 <= f <= 500 and (abs(bottom - hub) > 1e-4 or abs(hb - top) > 1e-3 or (hs.max() > 1e-6 and np.ptp(hs) / hs.max() > 0.01)):
        bad.append((f, round(bottom - hub, 5), round(hb - top, 5), np.round(hs, 4).tolist()))
    if f in (57, 58, 60, 65, 70, 87, 100, 300, 500, 508, 515, 516, 538, 1313, 1320, 1326):
        print('axis f%d spindle bottom-hub %.5f top %.4f headbase-top %.5f tip %.4f head scale %s root scale %s pres sp/hd %s/%s'
              % (f, bottom - hub, top, hb - top, tip, np.round(hs, 4).tolist(),
                 np.round(np.linalg.norm(Wa['B036 | Speed axis'][i][:3, :3], axis=0), 4).tolist(),
                 pres[f - 1, idx['Spindle | inlay']] if f <= pres.shape[0] else '-', pres[f - 1, idx['Arrowhead']] if f <= pres.shape[0] else '-'))
print('axis seat faults f58-500 (bottom off hub / head base off top / squashed):', len(bad), bad[:6])
# v3 visibility before draw-on
print('dump pres Spindle f40-60:', [int(pres[f - 1, idx['Spindle | inlay']]) for f in range(40, 61)])
print('dump pres Arrowhead f40-60:', [int(pres[f - 1, idx['Arrowhead']]) for f in range(40, 61)])
