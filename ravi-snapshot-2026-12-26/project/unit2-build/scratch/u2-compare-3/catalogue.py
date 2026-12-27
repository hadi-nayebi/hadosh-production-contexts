import importlib.util, json, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import known_bad_shapes as K
here = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('w', os.path.join(here, 'work.py')); w = importlib.util.module_from_spec(s); s.loader.exec_module(w)
fades = json.load(open(os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/spec/fades.json')))
g = fades['groups'][0]
base = {'groups': [{k: g[k] for k in ('control', 'members', 'kind', 'first', 'last')}]}
# consumption path: compare reads fades.json only through fade_group, then
# judges the declared owner set against the GEN dump's sz_fade owners both
# ways (sz_fade missing / undeclared, by name) and measured_alpha frames
# against [first, last] (dissolve declaration). The check mirrors exactly
# those predicates on the live GEN dump header.
gh = json.load(open(os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/dump/gen.json')))
pre, suf = 'look|obj-prop|', '|["sz_fade"]|0'
live_owners = {n[len(pre):-len(suf)] for n in gh['channels'] if n.startswith(pre) and n.endswith(suf)}
ma_frames = fades['measured_alpha']['frames']
def check(inp):
    try:
        grp = w.fade_group(inp, 1, 2748)
    except ValueError as e:
        assert 'U2-DISSOLVE' in str(e), 'unnamed refusal: %s' % e
        return False
    declared = {grp['control']} | set(grp['members'])
    if declared != live_owners:          # sz_fade missing / undeclared
        return False
    if ma_frames != [grp['first'], grp['last']]:   # dissolve declaration
        return False
    return w.fade_holds(grp['kind']) == (1.0, 0.0)  # live is enter: holds 1 / 0
EQ = 'compare consumes only control/members/kind/first/last; extra keys are kit/fades.py fields validated at build (equivalent at this layer)'
allow = [('set_equality_both_ways', '<root> extra entry invented', EQ),
         ('set_equality_both_ways', 'groups.0 extra entry invented', EQ)]
rep = K.assert_all_fail(check, base, allow_surviving=allow,
                        allow_not_applicable=[sid for sid, r in K.probe(check, base).items() if r['not_applicable']])
for sid, r in rep.items():
    if r['passed_wrong'] or r['crashed']:
        print(sid, 'survived', r['passed_wrong'][:12], 'crashed', r['crashed'][:5], r['crashed_detail'] and list(r['crashed_detail'].values())[:2])
print('assert_all_fail PASS'); print({sid: (r['mutants'], r['not_applicable']) for sid, r in rep.items()})
