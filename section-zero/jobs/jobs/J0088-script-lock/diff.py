import json,glob,sys
W='pipeline/wt/system/scenes/' if len(sys.argv)<2 else sys.argv[1]
fs=json.load(open('plans/jobs/P062-full-video/final_script.json'))
want={b['id']:b for b in fs}
have={}
for p in [W+'section-zero-b001-035.final.json']+sorted(glob.glob(W+'section-zero/*.json')):
    for b in json.load(open(p)).get('beats',[]) or []:
        if isinstance(b,dict) and 'id' in b: have[b['id']]=(p.split('/')[-1],(b.get('written') or {}).get('narration'))
mis=[];
for i,b in want.items():
    if i not in have: mis.append((i,'MISSING-IN-SCENE',b['kind'],b['text'][:60]))
    elif (have[i][1] or '').strip()!=b['text'].strip(): mis.append((i,have[i][0],b['kind'],'HAVE: '+str(have[i][1])[:150],'WANT: '+b['text'][:150]))
extra=[i for i in have if i not in want]
for m in mis: print(' | '.join(m))
print('mismatch',len(mis),'extra-in-scene',extra)
