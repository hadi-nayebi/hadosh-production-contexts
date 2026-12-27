import json,os,sys,copy,collections
P=os.path.expanduser("~/workspace/projects/section-zero-blender"); sys.path.insert(0,P+"/unit4-build")
import merge_spec_u4 as M
# census row labels in fills vs owned vocabulary
owned=set(M.ROW_FILLS['U4-C1-ROWS-A'][1])|set(M.ROW_FILLS['U4-C1-ROWS-B'][1])
labels=[]
for n in ("spec-rows-A-fill.json","spec-rows-B-fill.json"):
 d=json.load(open(P+"/unit4-build/"+n))
 for e in d.get('rows',[])+d.get('entries',[]): labels += [r for r in e['row'].replace('+','/').split('/')]
print("row-label census",collections.Counter(labels),"outside_owned",sorted(set(labels)-owned))
# unseen plants: trailing-space and lowercase row spellings must refuse by name, write nothing
spec={'anim.json':{'channels':[],'static':[]},'layout.json':{'objects':{'Arrowhead':{}}}}
for bad in ("NE-1 ","cc-1","RD-J28 "):
 f={'entries':[{'row':bad,'op':'replace_channel','target':'spec/anim.json','select':{'owner':'Arrowhead','path':'scale','index':0},'value':{'owner':'Arrowhead','path':'scale','index':0,'keys':[{'co':[1,1]}]}}]}
 try:
  M.apply_rows_b(copy.deepcopy(spec),f,{}); print("PLANT",repr(bad),"ACCEPTED - BAD")
 except AssertionError as ex: print("PLANT",repr(bad),"refused_by_name",ex)
# unseen bad merged value: mutate a copy, census equality must catch
sp=json.load(open(P+"/unit4-build/spec/anim.json")); fb=json.load(open(P+"/unit4-build/spec-rows-B-fill.json"))
v=[e['value'] for e in fb['entries'] if e['row']=='MG-3'][0]
hit=[e for e in sp['channels'] if (e['owner'],e['path'],e['index'])==(v['owner'],v['path'],v['index'])][0]
mut=copy.deepcopy(hit); mut['keys'][0]['co'][1]+=0.5
print("PLANT mutated merged key detected", {**mut,'action':v.get('action')}!=v)
