"""W2b verify: blender -b Picture-03-W2b.blend -P verify.py -- <v1 snapshot json> <w2b snapshot json>
Uses the fast renderer's own material formula (opening/fast/__init__.py, no 'Glow' node):
  emission = Bounce strength * Bounce colour ; diffuse = (.91355, .8497, .7492) * Body colour."""
import bpy, json, sys, mathutils
args = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
ok = True
def flag(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg); ok = ok and c

def lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
CREAM = tuple(lin(v) for v in (0xFF, 0xD6, 0x94))
WIN0, WIN1 = 3969, 3983          # sheen window (w > 0 strictly inside)
REN0, REN1 = 3962, 3990          # render range

sh = bpy.data.objects['Shaft | speedboat']; hd = bpy.data.objects['Arrowhead.013']
src = bpy.data.materials['Map | speedboat | line']
mats = [s.material for s in sh.material_slots] + [hd.material_slots[0].material]
flag(len(mats) == 25 and all(m.get('w2b_sheen') for m in mats), '25 sheen materials (24 rings + arrowhead)')
flag(not any(m.get('w2_glint') for m in bpy.data.materials), 'no W2 orange glint materials present')
flag(bpy.data.objects['Porcelain pin.090'].material_slots[0].material == src and
     bpy.data.objects['B035 | Copper line'].material_slots[0].material == src, 'pin + copper line keep original material')
acts = {m.node_tree.animation_data.action.name for m in mats}
flag(len(acts) == 25 and src.node_tree.animation_data.action.name not in acts, 'each sheen material has its own action')
flag([n.name for n in mats[0].node_tree.nodes] == [n.name for n in src.node_tree.nodes] and 'Glow' not in mats[0].node_tree.nodes,
     'node graph unchanged (no Glow node, diffuse kept)')

# --- snapshot diff vs v1 (every F-curve, mesh, material assignment in the file)
a, b = json.load(open(args[0])), json.load(open(args[1]))
chg = [k for k in a['fc'] if k in b['fc'] and a['fc'][k] != b['fc'][k]]
gone = [k for k in a['fc'] if k not in b['fc']]
added = [k for k in b['fc'] if k not in a['fc']]
flag(not chg and not gone, 'no existing F-curve changed or removed (%d checked)' % len(a['fc']))
flag(all(k.split('|')[0:4] and ' | sheen ' in k for k in added), '%d F-curves added, all on sheen materials' % len(added))
mchg = [k for k in a['mesh'] if a['mesh'][k] != b['mesh'].get(k)]
flag(mchg == [sh.data.name], 'only mesh changed: %s' % mchg)
achg = [k for k in a['assign'] if a['assign'][k] != b['assign'].get(k)]
flag(sorted(achg) == sorted(['Shaft | speedboat', 'Arrowhead.013']), 'only material assignments changed: %s' % achg)
flag(sorted(set(b['mats']) - set(a['mats'])) == sorted(m.name for m in mats) and set(a['mats']) <= set(b['mats']), 'only materials added are the 25 sheen copies')
hk = [k for k in a['fc'] if k.startswith('Head | speedboat|')]
flag(hk and all(a['fc'][k] == b['fc'][k] for k in hk), 'Head | speedboat keys identical (%d curves)' % len(hk))

# --- outside 3965..3987 every ring evaluates exactly the original curves (all frames of the scene)
def cv(m, path, i):
    return m.node_tree.animation_data.action.fcurves.find(path, index=i)
CP, SP = 'nodes["Bounce"].inputs[0].default_value', 'nodes["Bounce"].inputs[1].default_value'
frames = [f for f in range(sc.frame_start - 5, sc.frame_end + 6) if not 3965 < f < 3987]
bad = 0
for m in mats:
    for fc in m.node_tree.animation_data.action.fcurves:
        o = cv(src, fc.data_path, fc.array_index)
        for f in frames:
            for sub in (0.0, 0.5):
                ov = o.evaluate(f + sub) if o else 0.36
                if abs(fc.evaluate(f + sub) - ov) > 1e-6: bad += 1
flag(bad == 0, 'outside 3965-3987 every channel equals the original (colour) / 0.36 (strength), %d frames x 2 subframes' % len(frames))

# --- per-ring per-frame emission, read exactly as the renderer does (frame_set -> default_value)
def emis(f):
    sc.frame_set(f); out = []
    for m in mats + [src]:
        bo = m.node_tree.nodes['Bounce']; x, y, z = bo.inputs[0].default_value[:3]; p = bo.inputs[1].default_value
        out.append((p * x, p * y, p * z, p))
    return out
E = {f: emis(f) for f in range(3955, 4001)}
base = {f: E[f][25] for f in E}
flag(all(all(abs(E[f][j][c] - base[f][c]) < 1e-6 for j in range(25) for c in range(3)) for f in (REN0, REN1)),
     'render start %d and end %d: every ring emits exactly the v1 colour %s' % (REN0, REN1, tuple(round(v, 4) for v in base[REN0][:3])))
flag(all(all(abs(E[f][j][c] - base[f][c]) < 1e-6 for j in range(25) for c in range(3))
         for f in E if f <= WIN0 or f >= WIN1), 'frames <= %d and >= %d identical to v1 emission' % (WIN0, WIN1))

# band weight from strength; colour must be orig + w*(cream-orig) exactly
orig_col = lambda f: (cv(src, CP, 0).evaluate(f), cv(src, CP, 1).evaluate(f), cv(src, CP, 2).evaluate(f))
cerr = 0; W = {}
for f in E:
    sc.frame_set(f); oc = orig_col(f); W[f] = []
    for m in mats:
        bo = m.node_tree.nodes['Bounce']; w = (bo.inputs[1].default_value - 0.36) / 1.12; W[f].append(w)
        for c in range(3):
            if abs(bo.inputs[0].default_value[c] - (oc[c] + w * (CREAM[c] - oc[c]))) > 2e-5: cerr += 1
flag(cerr == 0, 'Bounce colour = original + w * (CREAM - original) on every ring, every frame')
flag(all(-1e-6 <= w <= 1 + 1e-6 for f in W for w in W[f]), 'w within 0..1 (strength 0.36..1.48, no overshoot)')

print('frame  peak  max_w  head_w  ring weights (tail..tip)')
for f in range(3967, 3986):
    w = W[f]; pk = max(range(25), key=lambda j: w[j])
    print(f, (pk + 1) if w[pk] > 1e-4 else '-', round(max(w), 2), round(w[24], 2), ' '.join('%.2f' % x for x in w[:24]))
# onset (first frame w>0) and peak frame per ring must be non-decreasing tail -> head
def first(j): return min(f for f in W if W[f][j] > 1e-6)
def last(j): return max(f for f in W if W[f][j] > 1e-6)
def peakf(j): return max(W, key=lambda f: (W[f][j], -f))
on = [first(j) for j in range(25)]; pf = [peakf(j) for j in range(25)]; off = [last(j) for j in range(25)]
print('onset', on); print('peak ', pf); print('last ', off)
flag(all(x <= y for x, y in zip(on, on[1:])) and all(x <= y for x, y in zip(pf, pf[1:])) and all(x <= y for x, y in zip(off, off[1:])),
     'sweep monotonic tail -> head (onset, peak and last-lit frames non-decreasing)')
flag(pf[24] == max(pf) and on[0] == min(on), 'tail lights first, arrowhead peaks last (%d)' % pf[24])
flag(min(on) >= WIN0 + 1 and max(off) <= WIN1 - 1, 'whole sheen inside %d..%d (lit %d..%d, %d frames)' % (WIN0, WIN1, min(on), max(off), max(off) - min(on) + 1))
mid = [pf[11], pf[12]]
print('mid-shaft rings 12/13 peak at', mid)
blink = 0
for j in range(25):
    v = [W[f][j] for f in sorted(W)]; d = [y - x for x, y in zip(v, v[1:])]
    s = [1 if x > 1e-9 else -1 for x in d if abs(x) > 1e-9]
    if sum(1 for x, y in zip(s, s[1:]) if x != y) > 1: blink += 1
flag(blink == 0, 'every ring: one rise, one fall (no blink)')
# peak emitted colour: cream-tinted
sc.frame_set(pf[12]); bo = mats[12].node_tree.nodes['Bounce']
pc = tuple(bo.inputs[1].default_value * c for c in bo.inputs[0].default_value[:3])
hue = tuple(round(c / pc[0], 3) for c in pc); cre = tuple(round(c / CREAM[0], 3) for c in CREAM)
print('ring 13 at frame %d: emission %s (ratio %s) vs v1 %s; cream ratio %s' % (pf[12], tuple(round(c, 3) for c in pc), hue,
      tuple(round(c, 3) for c in base[pf[12]][:3]), cre))
flag(max(abs(x - y) for x, y in zip(hue, cre)) < 0.02, 'peak emitted colour has the cream #FFD694 hue (within 0.02 channel ratio)')
# arrowhead peak
sc.frame_set(pf[24]); bo = mats[24].node_tree.nodes['Bounce']
print('arrowhead peak frame %d w=%.3f emission %s' % (pf[24], W[pf[24]][24], tuple(round(bo.inputs[1].default_value * c, 3) for c in bo.inputs[0].default_value[:3])))
print('ALL', 'PASS' if ok else 'FAIL')
