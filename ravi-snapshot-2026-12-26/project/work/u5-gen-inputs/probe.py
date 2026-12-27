"""Hostile probes for U5-GEN-INPUTS. Each probe must PASS on the real outputs and REFUSE a planted bad case.
Run from PROJ: python3 work/u5-gen-inputs/probe.py > work/u5-gen-inputs/probe.log"""
import json, re, copy
P='/home/hatch/workspace/projects/section-zero-blender/work/u5-gen-inputs/'
O=json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/fix-v8/objs.json'))
inv=json.load(open(P+'inventory.json')); ch=json.load(open(P+'chunks-gen.json')); rt=json.load(open(P+'retime.json'))
res=[]
def probe(name, check, good, bad):
    ok_good=check(good); ok_bad=check(bad)
    v='PASS' if ok_good and not ok_bad else 'FAIL'
    res.append(v); print(f'{v} {name}: real={ok_good} planted_bad_refused={not ok_bad}')
# 1 inventory sums to census and build layer excludes grid/dash rods
def inv_ok(i): return sum(l['objects'] for l in i['layers'].values())==len(O) and i['gen_build_objects']==sum(l['objects'] for k,l in i['layers'].items() if not k.startswith('replace:'))==754
bad=copy.deepcopy(inv); bad['layers']['arrows']['objects']+=10766; bad['gen_build_objects']+=10766
probe('inventory sums to 22528 census; grid rods never counted as build objects',inv_ok,inv,bad)
# 2 chunks tile 1..total, odd start / even end, 9-31 s
T=rt['total_new']
def ch_ok(c):
    return c[0]['gen_start']==1 and c[-1]['gen_end']==T and all(a['gen_end']+1==b['gen_start'] for a,b in zip(c,c[1:])) \
      and all(x['gen_start']%2==1 and x['gen_end']%2==0 and 9<=x['frames']/30<=31 for x in c)
bad=copy.deepcopy(ch); bad[2]['gen_start']+=1; bad[1]['gen_end']+=1
probe(f'chunks tile 1-{T}, parity odd/even, 9-31 s',ch_ok,ch,bad)
# 3 chunk boundaries fall in silence (not inside a word) on GEN basis
W=json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/grammar/ab/words-u5-v7.json'))
new=lambda f,E: f+sum(d for a,d in E if a<f)
def bounds_ok(c, E=rt['edits']):
    spans=[(new(w['f0'],E),new(w['f1'],E)) for w in W]
    return all(not any(s<x['gen_start']<e for s,e in spans) for x in c[1:])
bad=copy.deepcopy(ch); bad[3]['gen_start']=new(1745,rt['edits'])+5
probe('chunk starts never cut a word',bounds_ok,ch,bad)
# 4 retime: words keep order and lengths; every UNDER sentence gap now >= 21 f; rhetorical >=48
def rt_ok(E):
    if any(d<=0 for _,d in E): return False
    for p in json.load(open(P+'pauses.json')):
        if p['verdict']=='UNDER':
            need=21 if p['kind']=='sentence' else 48
            if new(p['last'],E)-new(p['first'],E)+1<need: return False
    return True
bad=[e for e in rt['edits'] if e[0]!=2742]
probe('retime closes every under-floor gap, voice only (positive inserts)',rt_ok,rt['edits'],bad)
# 5 every MUST-FIX names its consumer
F=open(P+'FINDINGS.md').read()
def f_ok(t):
    items=re.split(r'\n(?=F\d+\. )',t.split('## MUST-FIX')[1].split('## Held')[0])[1:]
    return len(items)>=10 and all('Consumer:' in it for it in items)
print('must-fix items',len(re.split(r'\n(?=F\d+\. )',F.split('## MUST-FIX')[1].split('## Held')[0])[1:]))
probe('every must-fix names its consumer',f_ok,F,F.replace('Consumer: arrow builder.','',1))
print('probes',len(res),'pass',res.count('PASS'))
