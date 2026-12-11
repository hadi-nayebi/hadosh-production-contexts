"""V077: move two branch captions clear of arrows/leaders (frames 16374, 16644)."""
import json
F='wt/system/scenes/section-zero/b078-082.json'; d=json.load(open(F))
f=d['nodes']['in-film-b078'][0]
new={'b078-tag-c-make':[300,152],'b078-tag-c-do':[-372,42]}
for n in f['children']:
    if n['id'] in new:
        assert isinstance(n['anchor']['offset'],list) and isinstance(n['anchor']['offset'][0],(int,float)); print(n['id'],n['anchor']['offset'],'->',new[n['id']]); n['anchor']['offset']=new[n['id']]
json.dump(d,open(F,'w'),ensure_ascii=False,indent=1); open(F,'a').write('\n')
