import json, collections
d=json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
shapes=collections.Counter(); outside=0
for j in d['jobs']:
    if 'census_evidence' in j:
        r=j['census_evidence']
        if isinstance(r,dict) and r.get('claim')=='none': shapes['claim_none']+=1
        elif isinstance(r,dict) and isinstance(r.get('censuses'),list): shapes['censuses']+=1
        else: outside+=1
print('live census_evidence shapes',dict(shapes))
print('count_outside',outside)
