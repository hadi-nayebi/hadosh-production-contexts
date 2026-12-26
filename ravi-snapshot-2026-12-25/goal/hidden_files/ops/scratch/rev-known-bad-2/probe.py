import sys, copy
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import known_bad_shapes as k

def trial(name, fn):
    try:
        r = fn(); print(name, '->', r)
    except BaseException as e:
        print(name, 'RAISED', type(e).__name__, str(e)[:220].replace('\n',' | '))

# 1 cap: hole at f19, uncapped vs capped
base = {f'f{i:02d}': i for i in range(20)}
def hole19(x): return isinstance(x, dict) and all(f'f{i:02d}' in x for i in range(19))  # f19 unchecked
trial('hole19 uncapped', lambda: k.assert_all_fail(hole19, base, shapes=['missing_vs_empty']))
trial('hole19 capped5', lambda: k.assert_all_fail(hole19, base, shapes=['missing_vs_empty'], max_per_shape=5))
trial('hole19 capped5 allow_unprobed', lambda: bool(k.assert_all_fail(hole19, base, shapes=['missing_vs_empty'], max_per_shape=5, allow_unprobed=['missing_vs_empty'])))
for bad in (0,-1,True,1.5,'3'):
    trial(f'max_per_shape={bad!r}', lambda bad=bad: k.probe(lambda x: True, base, shapes=['missing_vs_empty'], max_per_shape=bad))

# 2 crash handling
trial('always crash', lambda: k.assert_all_fail(lambda x: 1/0, base, shapes=['missing_vs_empty']))
trial('always fail', lambda: k.assert_all_fail(lambda x: False, base, shapes=['missing_vs_empty']))
def crash_mutant(x):
    if len(x) < 20: raise KeyError('boom')
    return True
trial('crash on mutant', lambda: k.assert_all_fail(crash_mutant, base, shapes=['missing_vs_empty']))
def exit_mutant(x):
    if len(x) < 20: raise SystemExit(3)
    return True
trial('SystemExit on mutant', lambda: k.assert_all_fail(exit_mutant, base, shapes=['missing_vs_empty']))

# 3 triage
b2 = {'req': 1, 'opt': 'free text'}
def strict_but_opt(x): return isinstance(x, dict) and x.get('req') == 1
rep = k.probe(strict_but_opt, b2, shapes=['missing_vs_empty'])
print('surviving labels', rep['missing_vs_empty']['passed_wrong'])
allows = {('missing_vs_empty', l): 'opt is optional' for l in rep['missing_vs_empty']['passed_wrong']}
trial('allow all surviving w reason', lambda: bool(k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving=allows)))
trial('allow stale label', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving={**allows, ('missing_vs_empty','nope deleted'):'x'}))
trial('allow killed mutant', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving={**allows, ('missing_vs_empty','req deleted'):'x'}))
trial('allow no reason', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving={('missing_vs_empty','opt deleted'):'  '}))
trial('allow_unprobed stale (uncapped)', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving=allows, allow_unprobed=['missing_vs_empty']))
trial('allow_na stale', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving=allows, allow_not_applicable=['missing_vs_empty']))
trial('allow_surviving malformed int', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_surviving=123))
trial('allow_unprobed malformed int', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_unprobed=123))
trial('allow_na malformed int', lambda: k.assert_all_fail(strict_but_opt, b2, shapes=['missing_vs_empty'], allow_not_applicable=123))

# 4 duplicate labels: dotted key vs nested path
b3 = {'a.b': 'opt', 'a': {'b': 'req'}}
muts = k.mutations(b3, shapes=['missing_vs_empty'])
from collections import Counter
print('dup labels', [l for l,c in Counter(l for _,l,_ in muts).items() if c>1])
def ignore_both_deletions(x):
    # strict on everything except the two deletions sharing label 'a.b deleted'
    return x in (b3, {'a':{'b':'req'}}, {'a.b':'opt','a':{}})
rep3 = k.probe(ignore_both_deletions, b3, shapes=['missing_vs_empty'])
print('dup-label surviving', rep3['missing_vs_empty']['passed_wrong'])
trial('one allow covers both dup-label mutants', lambda: bool(k.assert_all_fail(
    ignore_both_deletions, b3, shapes=['missing_vs_empty'],
    allow_surviving={('missing_vs_empty','a.b deleted'):'only the optional dotted key may go'})))

# 5 mutations aliasing base
b4 = {'items': [{'name':'x','v':1},{'name':'y','v':2}]}
m4 = k.mutations(b4, shapes=['duplicate_keep_last'])
m4[0][2]['items'][1]['v'] = 999
print('base after mutating returned mutant:', b4)

# 6 spelling enumeration synthetic
T = k.WINDOW_START + 3600
def cov(jobs): return k.verdict_coverage(jobs)
cases = {
 'superseded spelling': [{'id':'R','review_verdicts':{'A':'shortcut (superseded)'},'finished_at':T}],
 'mixed no per-target': [{'id':'R','method_verdict':'mixed: 1 right way, 1 shortcut','reviews':['A','B'],'finished_at':T}],
 'mixed with per-target': [{'id':'R','method_verdict':'mixed: x','reviews':['A','B'],'review_verdicts':{'A':'shortcut','B':'right way'},'finished_at':T}],
 'summary shortcut reviews str': [{'id':'R','method_verdict':'shortcut','reviews':'A,B','finished_at':T}],
 'summary shortcut reviews empty-str entries': [{'id':'R','method_verdict':'shortcut','reviews':'A,,B','finished_at':T}],
 'unknown spelling': [{'id':'R','review_verdicts':{'A':'mostly fine'},'finished_at':T}],
 'per-target mixed': [{'id':'R','review_verdicts':{'A':'mixed'},'finished_at':T}],
 'garbage time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':'garbage'}],
 'neg time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':-1}],
 'inf time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':float('inf')}],
 'bool time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':True}],
 'empty-str time + valid finished': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':'','finished':T}],
 'summary vs per-target disagree': [{'id':'R','method_verdict':'shortcut','reviews':['A'],'review_verdicts':{'A':'right way'},'finished_at':T}],
 'malformed reviews list': [{'id':'R','method_verdict':'shortcut','reviews':['A',42,None],'finished_at':T}],
 'reviews int': [{'id':'R','method_verdict':'shortcut','reviews':42,'finished_at':T}],
 'orphan copy': [{'id':'A','method_verdict':'shortcut'}],
 'copy with reviews field, no event': [{'id':'A','method_verdict':'shortcut','reviews':['B']}],
 'Z-suffix time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':'2026-12-25T15:00:00Z'}],
 'naive time': [{'id':'R','review_verdicts':{'A':'shortcut'},'finished_at':'2026-12-25T10:00:00'}],
}
for name, jobs in cases.items():
    print(name, '->', cov(jobs))

# 7 generators root-list / expected-actual
print('root list set-eq mutants', len(k.mutations([1,2,3], shapes=['set_equality_both_ways'])))
print('root list malformed mutants', len(k.mutations(['a','b'], shapes=['malformed_mixed_entries'])))
print('expected/actual mutants', [l for _,l,_ in k.mutations({'expected':{'v':1},'actual':{'v':1}}, shapes=['one_side_only'])])
print('GEN/REF caps mutants', [l for _,l,_ in k.mutations({'GEN':{'v':1},'REF':{'v':1}}, shapes=['one_side_only'])])

# dup label, distinct mutants, one allow
b5 = {'a.b': 'opt', 'a': {'b': 'req'}}
m1 = {'a.b': None, 'a': {'b': 'req'}}   # optional dotted key nulled: equivalent
m2 = {'a.b': 'opt', 'a': {'b': None}}   # required nested nulled: REAL HOLE
def hole_nested(x): return x in (b5, m1, m2)
rep5 = k.probe(hole_nested, b5, shapes=['missing_vs_empty'])
print('dup set-None surviving', rep5['missing_vs_empty']['passed_wrong'])
trial('one allow covers opt-null AND req-null (same label)', lambda: bool(k.assert_all_fail(
    hole_nested, b5, shapes=['missing_vs_empty'],
    allow_surviving={('missing_vs_empty','a.b set None'):'optional dotted key may be null'})))
