#!/usr/bin/env python3
"""VC-WIRE-VALIDATOR (row 51565) tests. Usage: test_compartment_visual_wire.py [staging-tree-copy]
Default tree: work/compartments/wt (staging-like copy). Tree is hardlink-copied to /tmp first;
the original is never written. Full VC.check per tree case (~14 s each on this machine)."""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compartment_visual_wire as WIRE
import validate_visual_compartments as VVC

ROOT_REL = 'system/scenes/section-zero-b001-035.final.json'
U5 = 'system/scenes/section-zero/unit-05.json'
results = []


def check(name, ok, note=''):
    results.append((bool(ok), name, note))
    print(('PASS' if ok else 'FAIL'), name, '' if ok else note)


# ---- doc level: good + all planted cases through the validator the wire calls
e, _ = VVC.validate(VVC.good_doc(), VVC.TEST_AUDIO, stds=VVC.TEST_STDS, take_root='/nonexistent')
check('good unit-05 sample passes', not e, str(e[:2]))
refused = 0
for name, doc in VVC.PLANTS:
    e, _ = VVC.validate(doc, VVC.TEST_AUDIO, stds=VVC.TEST_STDS, take_root='/nonexistent')
    refused += bool(e)
    if not e:
        check('plant REFUSED: ' + name, False, 'accepted')
check(f'all {len(VVC.PLANTS)} planted visual cases REFUSED (23 v1 + v2 timing-chain)', refused == len(VVC.PLANTS),
      f'{refused}/{len(VVC.PLANTS)}')

# ---- wire opt-in semantics on live-format blocks (L-802)
frag = json.load(open(os.path.join(HERE, '..', '..', 'work', 'compartments', 'wt', U5))) \
    if os.path.exists(os.path.join(HERE, '..', '..', 'work', 'compartments', 'wt', U5)) else None
if frag:
    beats = {b['id']: b for b in frag['beats']}
    ids = [b['id'] for b in frag['beats']]
    e, w, info = WIRE.visual_block_errors(frag['units'], beats, ids)
    check('audio-layer placeholder visual {layers:[],why} does not opt in',
          not e and info['visual_units_checked'] == [], f'{e[:2]} {info}')
    bad = copy.deepcopy(frag)
    bad['units'][0]['visual'] = {'src': 'x', 'material': 'wire', 'assets': {}, 'carry': []}
    beats = {b['id']: b for b in bad['beats']}
    e, w, info = WIRE.visual_block_errors(bad['units'], beats, ids)
    check('unit.visual opt-in with placeholder beats ERRORs (no background)',
          info['visual_units_checked'] == ['unit-05'] and any('no background' in x for x in e),
          f'{e[:2]} {info}')

# ---- patcher + tree level on a copy of the staging tree
tree_src = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.normpath(
    os.path.join(HERE, '..', '..', 'work', 'compartments', 'wt'))
tmp = tempfile.mkdtemp(prefix='.vc-wire-test-', dir=os.path.dirname(tree_src))  # hardlinks: same fs
tree = os.path.join(tmp, 'tree')
os.makedirs(tree)
subprocess.run(['cp', '-rl', '--no-preserve=all', tree_src + '/.', tree], check=True)
try:
    done = WIRE.patch_staging(tree)
    print('patch:', '; '.join(done))
    again = WIRE.patch_staging(tree)
    check('patcher idempotent', all('already patched' in x for x in again
          if x.startswith(('tools/validate_compartments.py:', 'tools/test_compartments.py:'))),
          str(again))
    os.environ['VC_CONTEXT_ROOT'] = HERE  # src corpus = this plans/context checkout
    sys.path.insert(0, os.path.join(tree, 'tools'))
    for m in ('validate_compartments', 'compartment_visual_wire', 'validate_visual_compartments'):
        sys.modules.pop(m, None)
    import validate_compartments as VC

    def fresh():
        d = tempfile.mkdtemp(prefix='vc-wire-case-', dir=tmp)
        subprocess.run(['cp', '-rl', '--no-preserve=all', tree + '/.', d], check=True)
        return d

    def edit(t, fn):
        p = os.path.join(t, U5)
        d = json.load(open(p)); fn(d)
        open(p + '.tmp', 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
        os.replace(p + '.tmp', p)

    def skeleton(d):
        # the authored live-format skeleton (plans/context/visual/unit-05.visual.json)
        doc = json.load(open(os.path.join(HERE, 'visual', 'unit-05.visual.json')))
        u = doc['units'][0]
        d['units'][0]['visual'] = u['visual']
        vis = {b['id']: b['visual'] for b in u['beats']}
        for b in d['beats']:
            b['visual'] = vis[b['id']]

    t = fresh()
    e, w, info = VC.check(os.path.join(t, ROOT_REL))
    check('patched validator on unmodified staging copy: 0 errors, no unit opted in',
          not e and info.get('visual_units_checked') == [], f'{e[:2]} {info}')
    shutil.rmtree(t, ignore_errors=True)

    t = fresh(); edit(t, skeleton)
    e, w, info = VC.check(os.path.join(t, ROOT_REL))
    check('authored unit-05 visual skeleton planted in tree passes, unit-05 checked',
          not e and info.get('visual_units_checked') == ['unit-05'], f'{e[:3]} {info}')
    shutil.rmtree(t, ignore_errors=True)

    def beat(d, bid):
        return next(b for b in d['beats'] if b['id'] == bid)

    for name, mutate, expect in [
            ('tree plant absolute film time',
             lambda d: beat(d, 'B050')['visual']['layers'][0].update(time=[346.3, 352.0]),
             'outside the beat'),
            ('tree plant missing layer src',
             lambda d: beat(d, 'B050')['visual']['layers'][0].pop('src'), 'no src'),
            ('tree plant undeclared carry',
             lambda d: d['units'][0]['visual'].update(carry=[]),
             'not declared in unit.visual.carry')]:
        t = fresh()
        edit(t, lambda d, m=mutate: (skeleton(d), m(d)))
        e, w, info = VC.check(os.path.join(t, ROOT_REL))
        check(name + ' REFUSED by patched validate_compartments',
              any(expect in x for x in e), f'expected {expect!r} got {e[:3]}')
        shutil.rmtree(t, ignore_errors=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"{sum(1 for r in results if r[0])}/{len(results)} wire cases pass")
sys.exit(0 if all(r[0] for r in results) else 1)
