import json
P='/home/hatch/workspace/projects/section-zero-blender/work/u5-gen-inputs/'
r=json.load(open(P+'retime.json'))['pauses']
over=[x for x in r if x['verdict']=='OVER']
keep=[x for x in over if x['decision']=='keep' and x.get('reason','').startswith(('B049.1','"Look closer.','section'))]
print('over_total',len(over),'kept_named',len(keep),'count_outside',len(over)-len(keep))
