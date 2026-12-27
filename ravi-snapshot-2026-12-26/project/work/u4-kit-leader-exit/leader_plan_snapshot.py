#!/usr/bin/env python3
"""U4-KIT-LEADER-EXIT no-change proof: for every Unit 1-3 spec dir holding leaders.json, print the planned leaders
(arrow_layer.plan_leaders) and what leader_rig.validate_leader_spec / build_leader hand to the fade step, as JSON.
Run before and after the kit edit; the outputs must be byte-identical. Plain Python, no Blender."""
import glob, json, os, sys

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import arrow_layer as AL
import leader_rig as LR


class _O:
    def __init__(self, name): self.name = name


out = {}
dirs = sorted(set(os.path.dirname(p) for p in glob.glob(os.path.join(PROJ, 'unit[123]-build', 'spec*', 'leaders.json'))))
for d in dirs:
    rel = os.path.relpath(d, PROJ)
    try:
        lead = json.load(open(os.path.join(d, 'leaders.json')))
        plan = AL.plan_leaders(lead)
    except Exception as e:                       # record refusals too: a refusal must not change either
        out[rel] = {'plan_error': '%s: %s' % (type(e).__name__, e)}
        continue
    rows = []
    for it in plan:
        names = {it[k]['obj'] for k in ('from', 'to') if isinstance(it.get(k), dict) and 'obj' in it[k]}
        objs = {n: _O(n) for n in names}
        try:
            lid, ends, r, ent = LR.validate_leader_spec(it, objs)
            rows.append({'id': lid, 'ends': ends, 'radius': r, 'enter': ent, 'item': it})
        except ValueError as e:
            rows.append({'id': it.get('id'), 'validate_error': str(e)})
    out[rel] = {'n': len(plan), 'leaders': rows}
print(json.dumps(out, indent=1, sort_keys=True, default=str))
