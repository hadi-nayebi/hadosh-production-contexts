import sys, os, copy
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import ci
keys = ci.film_keys()
now = ci.freshness_hashes()
def rec(results, sha=None, during=None):
    return {'suites': {'kit': 'PASS'}, 'kit': {'results': results, 'kit_sha256': dict(sha or now)}, 'kit_changed_during_run': during or []}
allpass = [{'name': c[1], 'verdict': 'PASS'} for c in ci.CHECKS]
def g(r, n=None, k=None, pr=None): return ci.gate_decision(r, n or now, k or keys, pr or [])
out = []
def P(name, want_ok, res): out.append(('PASS' if res[0] == want_ok else 'FAIL', name, res[1][:110]))
P('control all PASS fresh admits', True, g(rec(allpass)))
r = copy.deepcopy(allpass); r.append({'name': 'arrow-logic', 'verdict': 'FAIL'}); r.insert(0, {'name': 'arrow-logic', 'verdict': 'FAIL'})
P('P1 dup FAIL..PASS refuses', False, g(rec(allpass + [{'name':'arrow-logic','verdict':'FAIL'}])))
P('P1 dup PASS..PASS refuses', False, g(rec(allpass + [{'name':'arrow-logic','verdict':'PASS'}])))
P('P1 dup report row refuses', False, g(rec(allpass + [{'name':'drift','verdict':'PASS'}])))
P('P1b dup with trailing space name', False, g(rec(allpass + [{'name':'arrow-logic ','verdict':'PASS'}])))
r = [dict(x, verdict='FAIL') if x['name']=='arrow-logic' else x for x in allpass]
P('P5 arrow-logic FAIL refuses', False, g(rec(r)))
r = [dict(x, verdict='FAIL') if x['name']=='staging-imports' else x for x in allpass]
P('report staging-imports FAIL admits', True, g(rec(r)))
r = [x for x in allpass if x['name']!='draft-selftest']
P('draft-selftest NOT RUN refuses', False, g(rec(r)))
r = [dict(x, verdict='pass') if x['name']=='arrow-logic' else x for x in allpass]
P('lowercase verdict refuses', False, g(rec(r)))
for f in ['kit/arrow_seat.py','kit/leader_rig.py','kit/world_sizing.py','kit/arrow_pair.py','kit/catalogue_allow.py','draft/draft_core.py','draft/assemble_draft.py','draft/draft_preset.py']:
    n = dict(now); n[f] = 'x'*64
    P('P4 edit %s refuses' % f, False, g(rec(allpass), n=n))
    if f not in keys: out.append(('FAIL','%s not in film_keys' % f,''))
# new kit module after green
n = dict(now); n['kit/new_mod.py'] = 'y'*64
k2 = keys | {'kit/new_mod.py'}
P('new kit module after green refuses (synthetic keys)', False, g(rec(allpass), n=n, k=k2))
# render_chunk.sh / CHUNKS.json
for f in ['draft/render_chunk.sh','draft/CHUNKS.json']:
    out.append(('INFO', '%s in film_keys=%s in freshness_hashes=%s' % (f, f in keys, f in now), ''))
for o in out: print(*o)
