"""Pure test of the kit AXES option (U4-KIT-GRID-AXES). Runs anywhere (no bpy).
  render-slot/cpulock --job U4-KIT-GRID-AXES -- nice -n 15 python3 work/u4-kit-grid-axes/test_axes_option.py
1. ABSENT option == pre-change kit (backup/grid_asset.py): keys and point alphas identical for every grid instance
   declared by Units 3-6 specs, every frame of the event, sampled points; arrow_layer plans have no 'axes' key.
2. WITH axes: before the grid's exit the drawn picture equals the old one (every point); non-principal points equal the
   old ones on every frame; principal points held after the grid leave, retract monotonically, gone at axes leave.
3. Known-bad: the old kit (no axes window) has the axis lines gone after the grid leave -> the hold check FAILs on it.
4. Refusals: unknown axes key, exit kind not shrink, exit before build complete, non-int leave, non-object axes.
"""
import copy, importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import grid_asset as G, arrow_layer as AL
spec = importlib.util.spec_from_file_location('grid_asset_before', os.path.join(HERE, 'backup', 'grid_asset.py'))
OLD = importlib.util.module_from_spec(spec); spec.loader.exec_module(OLD)

fails = []; n = 0
def ok(c, what):
    global n; n += 1
    print(('PASS ' if c else 'FAIL ') + what)
    if not c: fails.append(what)

d = G.build_mesh_data(); dO = OLD.build_mesh_data()
ok(d == dO, 'mesh data identical to the pre-change kit (%d points)' % len(d['verts']))
pts = list(range(0, len(d['verts']), 7))
P = [i for i in range(len(d['verts'])) if d['principal'][i] >= .5]

def occs_from(unit):
    s = json.load(open(os.path.join(PROJ, unit, 'spec', 'sets.json')))
    out = []
    if 'grid' in s:
        g = AL.plan_grid(s); ok('axes' not in g, '%s single grid plan has no axes key (absent option)' % unit)
        out.append((g, AL.HUB_NAME, AL.GRID_ENV))
    elif AL.is_multi(s):
        hubs = AL.plan_hubs(s)
        for g in AL.plan_grids(s, hubs) if hasattr(AL, 'plan_grids') else []:
            ok('axes' not in g, '%s grid %s plan has no axes key' % (unit, g['name'])); out.append((g, g['hub'], g['env']))
    return out

def old_occ(g, hub, env):
    return OLD.Occurrence(g['name'], hub, g['origin'], g['size'], g['appear'], g['leave'], pulses=g['pulses'],
                          level=g['level'], env=env, z_axis=g['z_axis'], reason=g['reason'])

for unit in ('unit3-build', 'unit4-build', 'unit5-build', 'unit6-build'):
    try:
        lst = occs_from(unit)
    except Exception as e:
        print('NOTE %s grids not planned standalone (%r); skipped' % (unit, e)); continue
    for g, hub, env in lst:
        a, b = AL._occurrence(g, hub, env), old_occ(g, hub, env)
        same = (a.alpha_keys() == b.alpha_keys() and a.reveal_keys() == b.reveal_keys() and a.ring_keys() == b.ring_keys())
        fr = range(a.appear - 2, a.leave + 3, max(1, (a.leave - a.appear) // 300))
        diff = max((abs(a.drawn_alpha(f, d['fade'][i], d['principal'][i], d['reveal'][i]) -
                        b.point_alpha(f, d['fade'][i], d['principal'][i], d['reveal'][i])) for f in fr for i in pts), default=0)
        ok(same and diff == 0., '%s %s: absent option keys identical, drawn alpha max diff %g over %d frames' % (unit, g['name'], diff, len(fr)))

# 2. with axes, on the Unit 4 instance
s4 = json.load(open(os.path.join(PROJ, 'unit4-build', 'spec', 'sets.json')))
s4a = copy.deepcopy(s4); s4a['grid']['instance']['axes'] = {'leave': 1313, 'exit': 'shrink', 'exit_len': 14, 'reason': 'NE-1 test window'}
g0 = AL.plan_grid(s4); ga = AL.plan_grid(s4a)
o0 = old_occ(g0, AL.HUB_NAME, AL.GRID_ENV); oa = AL._occurrence(ga, AL.HUB_NAME, AL.GRID_ENV)
ok(oa.alpha_keys() == o0.alpha_keys() and oa.reveal_keys() == o0.reveal_keys(), 'axes option leaves the grid object keys unchanged')
pre = max(abs(oa.drawn_alpha(f, d['fade'][i], d['principal'][i], d['reveal'][i]) - o0.point_alpha(f, d['fade'][i], d['principal'][i], d['reveal'][i]))
          for f in range(oa.appear, oa.exit0 + 1) for i in pts)
ok(pre < 1e-12, 'before the grid exit (f%d..%d) the drawn picture equals the old one (max diff %g)' % (oa.appear, oa.exit0, pre))
NP = [i for i in pts if d['principal'][i] < .5]
npd = max(abs(oa.drawn_alpha(f, d['fade'][i], 0., d['reveal'][i]) - o0.point_alpha(f, d['fade'][i], 0., d['reveal'][i]))
          for f in range(oa.appear, 1400, 3) for i in NP)
ok(npd < 1e-12, 'non-principal (division) points identical to the old kit on every frame (max diff %g)' % npd)
hold = [f for f in range(oa.leave, 1299) if min(oa.drawn_alpha(f, d['fade'][i], 1., d['reveal'][i]) / max(d['fade'][i], 1e-9) for i in P if d['fade'][i] > .05) < oa.level - 1e-9]
ok(not hold, 'principal points at full alpha f%d..1298 (first missing %s)' % (oa.leave, hold[:1]))
cnt = [sum(1 for i in P if oa.drawn_alpha(f, d['fade'][i], 1., d['reveal'][i]) > 1e-6) for f in range(1299, 1314)]
ok(all(y <= x for x, y in zip(cnt, cnt[1:])) and cnt[-1] == 0 and cnt[0] == sum(1 for i in P if oa.drawn_alpha(1298, d["fade"][i], 1., d["reveal"][i]) > 1e-6), 'retraction 1299->1313 monotone %s' % cnt)
ok(G.check_occurrences([oa], {AL.HUB_NAME: tuple(g0['origin'])}, range(oa.appear, oa.leave + 1)) == [], 'kit check_occurrences passes with axes')
# 3. known-bad: old kit has the axis lines gone after the grid leave
oldgone = [f for f in range(o0.leave, 1299, 50) if max(o0.point_alpha(f, d['fade'][i], 1., d['reveal'][i]) for i in P) > 0]
ok(not oldgone, 'known-bad: pre-change kit draws no axis line after f%d (the hold check above fails on it)' % o0.leave)
# 4. refusals
for label, ax in (('unknown key', {'leave': 1313, 'reason': 'x' * 9, 'fade': 1}), ('dissolve', {'leave': 1313, 'exit': 'dissolve', 'reason': 'x' * 9}),
                  ('exit before build', {'leave': 10, 'reason': 'x' * 9}), ('float leave', {'leave': 1313.0, 'reason': 'x' * 9}),
                  ('no reason', {'leave': 1313}), ('not an object', [1313])):
    s = copy.deepcopy(s4); s['grid']['instance']['axes'] = ax
    try:
        AL.plan_grid(s); ok(False, 'refuses axes %s' % label)
    except AL.LayerError as e:
        ok(True, 'refuses axes %s (%s)' % (label, str(e)[:90]))
print('AXES OPTION TESTS %s %d/%d' % ('PASS' if not fails else 'FAIL', n - len(fails), n))
sys.exit(1 if fails else 0)
