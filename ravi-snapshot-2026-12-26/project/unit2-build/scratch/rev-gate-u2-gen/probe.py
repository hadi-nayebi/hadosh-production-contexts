"""REV-GATE-U2-GEN probes: mutated dump copies against gate_u2_gen checks.
Each probe mutates loaded dump state, runs the relevant check(s), restores.
'HOLE' = mutation that should fail the gate but passes."""
import copy, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import gate_u2_gen as G
import check_expect as X

d = G.load()
results = []
def report(name, probs, expect_fail=True):
    hole = expect_fail and not probs
    results.append((name, hole))
    print(('HOLE ' if hole else 'OK   ') + name + (' -> ' + str(probs[0]) if probs else ' PASSED'))

# live baseline
rows = G.run(d)
print('LIVE', 'PASS' if all(r['ok'] for r in rows) else 'FAIL')

# 1 provenance: missing fields (GATE-EVAL-HOLES: missing not_evaluated FAILs)
m = d['meta']; saved = {k: m.pop(k) for k in ('not_evaluated','late_keys','unreadable')}
report('missing not_evaluated/late_keys/unreadable', G.check_provenance(d)[0])
m.update(saved)
shapes = m.pop('shapes')
report('missing shapes (no size integrity)', G.check_provenance(d)[0])
m['shapes'] = shapes
one = m['shapes'].pop('col.f32')
report('shapes entry col.f32 deleted', G.check_provenance(d)[0])
m['shapes']['col.f32'] = one
# type value mutation: rendered MESH relabelled EMPTY
mesh = next(k for k in m['keys'] if m['types'][k] == 'MESH')
m['types'][mesh] = 'EMPTY'
report('type value MESH->EMPTY (%s)' % mesh, G.check_provenance(d)[0])
m['types'][mesh] = 'MESH'

# 2 presence: flip a rendered key the hide spec does not cover
hide = d['spec']['u2-hide-render']
covered = set(hide['objects']) | set(hide.get('always_visible',[])) | set(hide.get('always_hidden',[]))
unc = [k for k in m['keys'] if k not in covered and m['types'][k] in ('MESH','FONT','CURVE')]
name = unc[0]; i = d['ki'][name]; old = d['pres'][:, i].copy()
d['pres'][:, i] = 1 - old
report('presence flipped all frames, uncovered rendered key %r (of %d uncovered)' % (name, len(unc)),
       G.check_presence(d)[0])
d['pres'][:, i] = old

# 3 colour mutation: gate itself never judges col; compare proof is not hash-bound to dump
col0 = d['col']; col = np.array(col0); d['col'] = col
vis = next(n for n, info in hide['objects'].items() if any(a <= 1000 <= b for a,b in info['runs']))
ci = d['ki'][vis]; oldc = col[999, ci].copy(); col[999, ci] = [1.0, 0.0, 1.0, 1.0]
rows = G.run(d)
report('colour magenta f1000 %r, full gate (compare proof unchanged)' % vis,
       [p for r in rows for p in r['problems']])
col[999, ci] = oldc; d['col'] = col0

# 4 matrix mutation at a non-proof frame (composition checks 5 proof frames only)
mw0 = d['mw']; pf = X.proof_frames(d['spec']['render'], d['spec']['anim'])
comp = X.composition_names(d['spec']['layout'])[0]
row = np.array(mw0[999]); row[d['ki'][comp], 3] += 0.5
class MW:
    def __getitem__(self, k):
        if isinstance(k, tuple):
            return row[k[1]] if k[0] == 999 else mw0[k]
        if isinstance(k, slice):
            a = np.array(mw0[k])
            lo = k.start or 0
            if lo <= 999 < (k.stop or d['F']):
                a[999 - lo] = row
            return a
        return row if k == 999 else mw0[k]
d['mw'] = MW()
rows = G.run(d)
report('matrix +0.5 x f1000 %r (proof frames %r), full gate' % (comp, pf),
       [p for r in rows for p in r['problems']])
d['mw'] = mw0

# 5 compare proof content not pinned: truncated required, absurd camera/stats
c0 = d['compare']; bad = copy.deepcopy(c0)
bad['required'] = bad['required'][:1]; bad['camera']['worst_px'] = 99.0
bad['stats']['object_frames'] = 0; bad['stats']['compared'] = 0
d['compare'] = bad
report('compare proof required 42->1, worst_px=99, object_frames=0', G.check_compare(d)[0])
d['compare'] = c0

# 6 fades: measured_alpha declared-but-missing silently skipped
fs = d['spec']['fades']; ma = fs.pop('measured_alpha')
report('measured_alpha deleted from fades spec', G.check_fades(d)[0])
fs['measured_alpha'] = ma
ma2 = copy.deepcopy(ma); ma2['frames'] = [1, 16]; fs['measured_alpha'] = ma2
report('measured_alpha frames wrong [1,16]', G.check_fades(d)[0])
fs['measured_alpha'] = ma

# 7 positive controls (must fail)
i0 = d['ki'][next(iter(hide['objects']))]; oldp = d['pres'][0, i0]
d['pres'][0, i0] = 1 - oldp
report('control presence flip covered object', G.check_presence(d)[0])
d['pres'][0, i0] = oldp
g = fs['groups'][0]; mem = g['members'][0]
fi = d['ci']['look|obj-prop|%s|["sz_fade"]|0' % mem]; mid = (g['first']+g['last'])//2
oldf = d['ch'][mid-1, fi]; d['ch'][mid-1, fi] = 0.0
report('control sz_fade flat 0 mid-fade', G.check_fades(d)[0])
d['ch'][mid-1, fi] = oldf

print('HOLES', sum(1 for _, h in results if h), 'of', len(results), 'probes')
