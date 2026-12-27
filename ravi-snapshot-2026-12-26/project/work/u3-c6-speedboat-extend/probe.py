"""U3-C6-SPEEDBOAT-EXTEND: measure v6 speedboat shaft/head over C6 and spec anim keys."""
import json, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(prefix):
    h = json.load(open(prefix + '.json')); NF, NO = h['n_frames'], len(h['keys'])
    return h, np.fromfile(prefix + '.mw.f32', dtype='<f4').reshape(NF, NO, 3, 4).astype(float), \
        np.fromfile(prefix + '.pres.u8', dtype='u1').reshape(NF, NO)
h, mw, pres = load(os.path.join(ROOT, 'unit3-build/dump/v6'))
keys = {k: i for i, k in enumerate(h['keys'])}; f0 = h['frames'][0]
print('v6 frames', h['frames'], 'sha', h.get('sha256', '')[:12])
for name in ('Shaft | speedboat', 'Vector | speedboat', 'Length | speedboat', 'Head | speedboat'):
    print(name, 'in dump:', name in keys, h['types'].get(name))
si = keys['Shaft | speedboat']
basis_z = np.linalg.norm(mw[:, si, :3, 2], axis=1)
basis_x = np.linalg.norm(mw[:, si, :3, 0], axis=1)
drawn = (pres[:, si] == 1) & (np.linalg.norm(mw[:, si, :3, :3], axis=2).max(1) > 1e-3)
frames = np.arange(f0, f0 + len(basis_z))
# settled value: median basis_z over drawn frames 3462-3700
m = drawn & (frames >= 3462) & (frames <= 3700)
settled = float(np.median(basis_z[m])); print('settled basisZ 3462-3700 median %.6f min %.6f max %.6f' % (settled, basis_z[m].min(), basis_z[m].max()))
dev = drawn & (np.abs(basis_z - settled) > 1e-3) & (frames >= 3400)
if dev.any():
    fr = frames[dev]; print('deviating frames >=3400: %d..%d count %d' % (fr[0], fr[-1], len(fr)))
    pk = fr[np.argmax(basis_z[dev])]; print('peak f%d basisZ %.6f ratio %.4f' % (pk, basis_z[pk-f0], basis_z[pk-f0]/settled))
    for f in range(int(fr[0])-3, int(fr[-1])+4, 6):
        print(' f%d basisZ %.6f basisX %.6f drawn %s origin %s' % (f, basis_z[f-f0], basis_x[f-f0], bool(drawn[f-f0]), np.round(mw[f-f0, si, :3, 3],4)))
# shaft axis angle over episode vs settled
ax = mw[:, si, :3, 2] / np.maximum(basis_z, 1e-12)[:, None]
ang = np.degrees(np.arctan2(ax[:,1], ax[:,0]))
for f in (3600, 3700, 3711, 3739, 3769, 3800, 3900, 4084):
    print('axis angle f%d %.3f deg basisZ %.6f' % (f, ang[f-f0], basis_z[f-f0]))
# head: which v6 name? built_names in intended-differences
decl = json.load(open(os.path.join(ROOT,'unit3-build/spec/intended-differences.json')))
bn = {k:v for k,v in decl.get('built_names',{}).items() if v=='Arrowhead | speedboat'}
print('built_names -> Arrowhead | speedboat:', bn)
# spec anim channels for rig owners
anim = json.load(open(os.path.join(ROOT,'unit3-build/spec/anim.json')))
chs = anim['channels'] if isinstance(anim, dict) and 'channels' in anim else anim
for owner in ('Vector | speedboat','Length | speedboat','Head | speedboat'):
    for ch in chs:
        if ch.get('owner') == owner:
            ks = ch.get('keys') or []
            inr = [(k['co'][0], round(k['co'][1],6)) for k in ks if 3400 <= k['co'][0] <= 4084]
            print(owner, ch.get('path'), ch.get('index'), 'keys total', len(ks), 'in 3400-4084:', inr[:40])
# arrows.json + boats_map
ar = json.load(open(os.path.join(ROOT,'unit3-build/spec/arrows.json')))
e = [x for x in ar['map_arrows']['items'] if x['id']=='speedboat'][0]
print('spec length %.6f shaft_d %.6f overlap %s' % (e['length'], e['shaft_d'], e.get('overlap')))
bm = json.load(open(os.path.join(ROOT,'unit3-build/spec/boats_map.json')))
print('boats_map speedboat:', [b for b in bm['boats'] if b.get('boat')=='speedboat'])

# --- class census: every boat shaft in C6 (3462-4084): basisZ deviation + axis deviation from story angle
ar2 = json.load(open(os.path.join(ROOT,'unit3-build/spec/arrows.json')))
items = {x['id']: x for x in ar2['map_arrows']['items']}
bm2 = {b['boat']: b for b in json.load(open(os.path.join(ROOT,'unit3-build/spec/boats_map.json')))['boats']}
for boat, e in sorted(items.items()):
    nm = 'Shaft | ' + boat
    if nm not in keys: print(boat, 'no shaft in v6'); continue
    i = keys[nm]; bz = np.linalg.norm(mw[:, i, :3, 2], axis=1)
    dr = (pres[:, i] == 1) & (np.linalg.norm(mw[:, i, :3, :3], axis=2).max(1) > 1e-3)
    sel = dr & (frames >= 3462)
    if not sel.any(): print(boat, 'not drawn in C6'); continue
    axv = mw[:, i, :3, 2] / np.maximum(bz, 1e-12)[:, None]
    story = math.radians(bm2[boat]['angle_deg']); want = np.array([math.cos(story), math.sin(story), 0.0])
    dev_ax = np.abs(axv - want).max(1)
    frac = bz / e['length']
    print('%s drawn %d basisZ %.4f..%.4f frac %.4f..%.4f axis_dev_max %.4f frames_axis_dev>1e-3 %d' %
          (boat, sel.sum(), bz[sel].min(), bz[sel].max(), frac[sel].min(), frac[sel].max(),
           dev_ax[sel].max(), int((sel & (dev_ax > 1e-3)).sum())))
# spec Length keys vs v6 fraction at key frames (speedboat)
e = items['speedboat']; hl = min(8.5*e['shaft_d'], 0.35*e['length']) * e['overlap']['factor']
anim2 = json.load(open(os.path.join(ROOT,'unit3-build/spec/anim.json')))['channels']
ch = [c for c in anim2 if c.get('owner')=='Length | speedboat' and c.get('path')=='scale' and c.get('index')==0][0]
worst = 0.0; wf = None
for k in ch['keys']:
    f = int(k['co'][0])
    if 3462 <= f <= 4084:
        errv = abs(k['co'][1]/(e['length']-hl) - basis_z[f-f0]/e['length']) * e['length']
        if errv > worst: worst, wf = errv, f
print('speedboat hl %.6f length-hl %.6f spec-key drawn_fraction err worst %.2e at f%s (compare tol 1e-3)' % (hl, e['length']-hl, worst, wf))
