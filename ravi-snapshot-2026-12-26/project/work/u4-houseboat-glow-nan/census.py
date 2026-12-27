import json, numpy as np, collections, math, os
PROJ='/home/hatch/workspace/projects/section-zero-blender'
def load(d,label):
 meta=json.load(open(f'{PROJ}/{d}/{label}.json'))
 ch=np.fromfile(f'{PROJ}/{d}/{label}.ch.f32',dtype=np.float32).reshape(meta['shapes']['ch.f32'])
 return meta,ch
for d,label in [('unit4-build/dump-gen-c02','gen'),('unit4-build/dump-gen-c02','v3'),('unit4-build/dump-gen-c01','gen'),('unit4-build/dump-gen-c01','v3')]:
 meta,ch=load(d,label); chans=meta['channels']
 look=[i for i,c in enumerate(chans) if c.startswith('look|')]
 print(d,label,'frames',meta['frames'],'channels',len(chans),'look_channels',len(look))
 nan_counts={}
 for i in look:
  n=int(np.isnan(ch[:,i]).sum()); inf=int(np.isinf(ch[:,i]).sum())
  if n or inf: nan_counts[chans[i]]=(n,inf)
 print(' look_nan_or_inf_channels',len(nan_counts))
 for k,v in nan_counts.items(): print('  ',k,v)
 # all channels nan summary
 allnan=[chans[i] for i in range(len(chans)) if np.isnan(ch[:,i]).all()]
 partnan=[(chans[i],int(np.isnan(ch[:,i]).sum())) for i in range(len(chans)) if 0<np.isnan(ch[:,i]).sum()<ch.shape[0]]
 print(' all_channels_all_nan',len(allnan),'partial_nan',len(partnan))
 for k in allnan:
  if not k.startswith('look|'): print('   nonlook_all_nan',k)
 for k,n in partnan[:20]: print('   partial',k,n)
lk=json.load(open(f'{PROJ}/unit4-build/spec/look.json'))
params=lk['params']
print('spec_params',len(params),'replaced_by',collections.Counter(str(p.get('replaced_by')) for p in params))
props=[p['prop'] for p in params]
print('spec_unique_props',len(set(props)),'dup_props',[p for p,c in collections.Counter(props).items() if c>1])
# nonfinite in spec keys
bad=[]
for p in params:
 for k in p.get('keys',[]):
  for field in ('co','hl','hr'):
   for v in k.get(field,[]):
    if isinstance(v,(int,float)) and not math.isfinite(v): bad.append((p['prop'],field,v))
print('spec_nonfinite_key_values',len(bad),bad[:10])
# dump look names vs spec props
meta,ch=load('unit4-build/dump-gen-c02','gen')
dump_look=[c for c in meta['channels'] if c.startswith('look|')]
spec_names=[p['prop'] if p['prop'].startswith('look|') else 'look|'+p['prop'] for p in params]
print('dump_look',len(dump_look),'spec_names',len(spec_names))
print('in_dump_not_spec',sorted(set(dump_look)-set(spec_names)))
print('in_spec_not_dump',sorted(set(spec_names)-set(dump_look)))
print('dump_look_dupes',[p for p,c in collections.Counter(dump_look).items() if c>1])
lk2=json.load(open(f'{PROJ}/unit4-build/spec/look.json'))
for owner in ['Map | houseboat | line','Map | houseboat | line | glow C6']:
 for p in lk2['params']:
  if p['owner']==owner and p['index']==0:
   print(owner,p['path'],[(k['co'][0],round(k['co'][1],4)) for k in p['keys'] if 1050<=k['co'][0]<=1080])
print('sz_fade_channels',len(sorted(set(dump_look)-set(spec_names))))
