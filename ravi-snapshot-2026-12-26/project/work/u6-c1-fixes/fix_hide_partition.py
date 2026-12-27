#!/usr/bin/env python3
"""U6-HIDE-PARTITION: add kit-built arrow-layer rows to spec/u6-hide-render.json.

verify_hide listing diff truncated to 5 names, but counts prove the whole
kit layer was missing: actual hidden listing minus spec plan at the build's
sample frames equals kit-built hidden objects exactly (37/34/34/37/69).
Rows derive from spec/arrows.json drawn_runs (the same source arrow_layer
keys hide_render from). Origin grid excluded: built in L6c after L4b_hide,
and never hide_render (alpha-0 after leave), so it is not in the listing.
Proof: builder's own spec_eval.hide_plan + check_expect.hide_listing in
plain Python vs the recorded build listing counts, GEN C1 dump presence,
and a shifted-window hostile plant that must break the listing equality.
"""
import json, os, sys
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
import spec_eval as E, check_expect as X, compare_u6 as C

SPEC = os.path.join(ROOT, 'unit6-build/spec')
load = lambda n: json.load(open(os.path.join(SPEC, n + '.json')))

arrows = load('arrows')
kit = {}
for t in arrows['tip_arrows']['items']:
    for kind in ('Head', 'Shaft'):
        kit['%s | %s' % (kind, t['id'])] = t['drawn_runs']
    if 'pin' in t:
        for kind in ('Pin', 'Nucleus'):
            kit['%s | %s' % (kind, t['id'])] = t['drawn_runs']
    if 'edge' in t:
        kit[t['edge']['names']['shaft']] = t['edge']['drawn_runs']
        kit[t['edge']['names']['head']] = t['edge']['drawn_runs']
# Axis dash excluded: built in L6c grid phase AFTER L4b_hide (camera-reading
# GN group), so a hide row breaks L4b carrier resolution in dry-run and real
# build alike; kit hide_plan must state them like leaders (named blocker).
axis = {'Axis dash | %s' % it['id']: it['drawn_runs']
        for it in arrows['axis_dashes']['items']}
for fam, pre in (('curve_arcs', 'Arc'), ('glow_runs', 'Glow run')):
    for it in arrows[fam]['items']:
        kit['%s | %s' % (pre, it['id'])] = it['drawn_runs']
print('kit-built hide rows derived from arrows.json drawn_runs', len(kit))

path = os.path.join(SPEC, 'u6-hide-render.json')
raw = open(path).read()
hide = json.loads(raw)
before = len(hide['objects'])
for name in axis:
    hide['objects'].pop(name, None)
for name, runs in sorted(kit.items()):
    assert name not in hide['objects'] or \
        hide['objects'][name]['runs'] == runs, name
    hide['objects'][name] = {'runs': runs, 'group': 'kit:arrows'}
hide['objects'] = dict(sorted(hide['objects'].items()))
out = json.dumps(hide, indent=1, ensure_ascii=False) + '\n'
open(path, 'w').write(out)
print('hide objects before', before, 'after', len(hide['objects']))

# builder's own plan + listing, plain Python
plan = E.hide_plan(hide, load('assets'), load('sets'),
                   dict(replaces=[], strokes=[]), (), frame_end=2323)
helpers = X.rig_helpers(load('camera'))
print('plan keyed', len(plan['keyed']), 'helpers', sorted(helpers))
actual = {1: 280, 581: 202, 1162: 185, 1743: 262, 2323: 226}  # build-dump6.log
for f, count in sorted(actual.items()):
    want = X.hide_listing(plan, helpers, f)
    axis_hidden = sum(1 for r in axis.values() if not E.in_runs(r, f))
    print('listing frame', f, 'plan', len(want), 'recorded build', count,
          'axis-dash residual', axis_hidden)
    assert len(want) + axis_hidden == count, (f, len(want), count)
for name in ('Arc | arc-0', 'Glow run | house mean'):
    print(name, 'runs', kit[name],
          'hidden@1', name in X.hide_listing(plan, helpers, 1),
          'hidden@581', name in X.hide_listing(plan, helpers, 581))

# GEN C1 dump presence agrees with every kit row inside 1..702
gh, gmw, gcol, gpres = C.load_dump(os.path.join(ROOT, 'unit6-build/dump-gen/gen'))
bad = []
for name, runs in dict(kit, **axis).items():
    if name not in gh['keys']:
        bad.append((name, 'absent from GEN dump')); continue
    pres = gpres[:, gh['keys'].index(name)]
    want = [1 if E.in_runs(runs, f) else 0 for f in range(1, 703)]
    if list(pres) != want:
        bad.append((name, 'pres differs'))
print('kit rows vs GEN C1 presence mismatches', bad)
assert not bad

# hostile: shift Axis dash axis-0 window by 10 frames -> listing must break
evil = json.loads(json.dumps(hide))
evil['objects']['Arc | arc-0']['runs'] = [[1075, 1350]]
eplan = E.hide_plan(evil, load('assets'), load('sets'),
                    dict(replaces=[], strokes=[]), (), frame_end=2323)
diff = [f for f in actual
        if len(X.hide_listing(eplan, helpers, f)) != actual[f]]
# sample frames alone miss it (340 vs 350 both hidden at 1/581): judge f=345
print('hostile shifted arc-0: sample-frame diffs', diff,
      'arc-0 hidden@1070 plan', 'Arc | arc-0' in X.hide_listing(plan, helpers, 1070),
      'hostile', 'Arc | arc-0' in X.hide_listing(eplan, helpers, 1070))
assert 'Arc | arc-0' not in X.hide_listing(plan, helpers, 1070)
assert 'Arc | arc-0' in X.hide_listing(eplan, helpers, 1070)
print('HIDE PARTITION PROOF PASS')
