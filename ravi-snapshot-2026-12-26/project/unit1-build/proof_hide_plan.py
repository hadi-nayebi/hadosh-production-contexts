"""U1-HIDE-RENDER plain-Python proof (no Blender): spec/u1-hide-render.json maps onto build carriers consistently.
kit/spec_eval.hide_plan asserts every channel's CONSTANT keys equal its hidden_runs on every frame 1-1356, that all
members sharing one carrier (instancer empty / dash strokes) agree, and that every replaced dash object is covered.
Also checks: every keyed carrier is a builder-editable object (local instancer, ink-dash stroke, or a member of an
overridden asset group), leaves are dictionary members, the sign runs match U1-ARC-SIGN (hidden only f1-985)."""
import json, os, sys
B = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, B + 'kit')
import spec_eval as E  # noqa
J = lambda p: json.load(open(B + p))
S, A, H = J('unit1-build/spec/sets.json'), J('unit1-build/spec/assets.json'), J('unit1-build/spec/u1-hide-render.json')
D = J('unit1-fix2/spec/u1-dash-strokes.json'); SIGN = J('unit1-fix2/spec/U1-ARC-SIGN.json')
dm = S['groups']['rigged_assets']['dictionary']['members']
p = E.hide_plan(H, A, S, D, dm)
editable = {v['instancer'] for v in A['desk_words']['words'].values()}
editable |= {'Instance | ' + v['members'][0] for v in S['groups']['rigid_movers'].values()}
editable |= {s['name'] for s in D['strokes']}
editable |= {n for g in A['groups'].values() if g['animated'] for n in g['members']}   # fully editable overrides
editable |= set(dm)   # dictionary leaves: their override made editable by asset_place.key_presence
fails = [('not editable in build', n) for n in p['keyed'] if n not in editable]
fails += [('dictionary leaf must be keyed, not driven', n) for n in p['driven']]
fails += [('leaf not in dictionary', n) for n in p['driven'] if n not in dm]
if p['keyed'].get('Instance | B007 | On the back bench') != [[1, 985]]:
    fails.append(('sign runs', p['keyed'].get('Instance | B007 | On the back bench')))
out = dict(keyed=p['keyed'], driven=p['driven'], dropped=p['dropped'], n_spec_objects=len(H['objects']),
           frames_checked='1-1356 every channel', fails=fails, result='FAIL' if fails else 'PASS')
json.dump(out, open(B + 'unit1-build/proof/hide-plan-proof.json', 'w'), indent=1)
print('carriers keyed %d, driven %d, dropped %d of %d spec objects' % (len(p['keyed']), len(p['driven']), len(p['dropped']), len(H['objects'])))
print('HIDE PLAN PROOF', out['result'], fails[:5])
