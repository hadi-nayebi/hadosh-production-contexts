import ast, copy, hashlib, json, os, re, sys
PROJ=os.path.expanduser('~/workspace/projects/section-zero-blender')
os.chdir(PROJ)
out=[]
def p(name,ok,detail=''):
    out.append(f"{'PASS' if ok else 'FAIL'} {name} {detail}"); return ok
# pins: live vs pre-pins, input SHAs recomputed
pins={'unit':'draft/u3/compare.json',**{f'c0{i}':f'draft/u3/c0{i}/compare.json' for i in range(1,7)}}
for name,path in pins.items():
    live=json.load(open(path)); pre=json.load(open(f'work/u3-intended-diff-fields/pre-pins/{name}-compare.json'))
    p(f'pin {name} pinned_by', live.get('pinned_by')=='U3-INTENDED-DIFF-FIELDS', str(live.get('pinned_by')))
    for k in ('verdict','frames','range','result','status'):
        if k in pre or k in live: p(f'pin {name} {k} unchanged', pre.get(k)==live.get(k), f"{pre.get(k)} -> {live.get(k)}")
    # inputs structure
    li=live.get('inputs_sha256') or live.get('inputs') or {}
    pi=pre.get('inputs_sha256') or pre.get('inputs') or {}
    p(f'pin {name} input keys same', set(li)==set(pi), f"{sorted(li)}")
    changed=[k for k in li if li[k]!=pi.get(k)]
    p(f'pin {name} changed inputs', all('intended' in k for k in changed), str(changed))
    stale=[]
    items=li.items() if isinstance(li,dict) else []
    for k,v in items:
        sha=v if isinstance(v,str) else (v.get('sha256') if isinstance(v,dict) else None)
        fp=k if os.path.exists(k) else None
        if fp and sha:
            h=hashlib.sha256(open(fp,'rb').read()).hexdigest()
            if h!=sha: stale.append(k)
        elif sha: stale.append(f'{k}:no-file')
    p(f'pin {name} input SHAs live', not stale, str(stale))
    print(name, {k:live.get(k) for k in live if k not in ('inputs_sha256','inputs')})
# before/after LIVE buckets
def live_problems(fn):
    txt=open(fn).read()
    m=re.search(r'^LIVE FAIL (\[.*\])$',txt,re.M)
    return ast.literal_eval(m.group(1)) if m else None
b=live_problems('work/u3-intended-diff-fields/before.log'); a=live_problems('work/u3-intended-diff-fields/after.log')
p('before LIVE count 490', len(b)==490, str(len(b))); p('after LIVE count 479', len(a)==479, str(len(a)))
from collections import Counter
cb,ca=Counter(b),Counter(a)
new=[x for x in ca if ca[x]>cb.get(x,0)]; gone=[x for x in cb if cb[x]>ca.get(x,0)]
p('no new live problem', not new, str(new[:3]))
p('gone = 11 intended', sum(cb[x]-ca.get(x,0) for x in gone)==11 and all(('known_bad' in x or 'pattern' in x) for x in gone), str(gone))
p('after intended problems 0', not [x for x in a if 'known_bad' in x or ': pattern' in x])
p('after camera 477', sum('consumer expects a container at camera.json' in x for x in a)==477)
p('after leaders 2', sum('leaders.json' in x for x in a)==2, str([x for x in a if 'leaders' in x]))
# hostile plants via check_skeleton.check on in-memory spec copies (builder probe pattern)
sys.path.insert(0,'unit3-build/spec')
import importlib.util
specmod=importlib.util.spec_from_file_location('check_skeleton','unit3-build/spec/check_skeleton.py')
cs=importlib.util.module_from_spec(specmod)
try:
    specmod.loader.exec_module(cs)
    print('check_skeleton functions:',[x for x in dir(cs) if not x.startswith('_')][:30])
except SystemExit as e:
    print('module exec SystemExit',e)
print('\n'.join(out))
print('PLANTS-PART1', 'ALL PASS' if all(x.startswith('PASS') for x in out) else 'FAIL')
