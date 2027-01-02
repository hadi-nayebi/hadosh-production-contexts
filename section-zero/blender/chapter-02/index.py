"""Lock the approved source and explain visibility and dependencies of the editable art."""
from pathlib import Path
import sys,json,gzip,hashlib,collections,math
from edits import read,sha,compact,digest,picture_source,atomic
import motion
ROOT=Path(__file__).resolve().parent
def table(name):
    with gzip.open(ROOT/'art'/(name+'.json.gz')) as f:return json.load(f)
def inventory():
    assets=table('registry');stage=table('stage');look=table('look');phrases=table('phrases')
    edges=collections.defaultdict(set)
    def register(owner,key):
        if key and key!=owner:edges[key].add(owner)
    def find(owner,v):
        if isinstance(v,dict):
            if 'resource'in v:register(owner,v['name'])
            for item in v.values():find(owner,item)
        if isinstance(v,list):
            if len(v)==6 and v[0] in ('OBJECT','CAMERA'):register(owner,'@camera' if v[0]=='CAMERA' else v[1])
            for item in v:find(owner,item)
    data={}
    def note(key,kind,windows,record):
        data[key]=dict(kind=kind,visible=windows,version=1,record_sha256=digest(record))
    for k,a in assets.items():
        note(k,a['kind']+' · '+a['label'],[],a)
        for m in a['materials']:register(k,m)
        find(k,look['data'].get(k))
        if a['label'].startswith(('Crowns • wave','Point and cone','Concept | Shared head')) or a['label']=='tip':
            register(k,'profile')
    for k,v in look['materials'].items():
        note(k,'material',[],v)
        find(k,v)
    for n,v in stage.items():
        note(n,v['kind'],v['windows'],v)
        register(n,v['parent']);register(n,v['asset']);register(n,v.get('ink'))
        find(n,v['drivers']);find(n,v['constraints']);find(n,v['geometry'])
        for g in v['geometry']:
            register(n,g['group'])
            if g['name']=='Grid screen width':register(n,'grid_width')
        for ref in v['motion'].values():register(n,'curve/'+ref)
    for key,rows in phrases.items():note('curve/'+key,'control',[],rows)
    for n,t in motion.tracks().items():
        def intervals(attr):
            spans=[]
            for cur,nxt in zip(t.keys,t.keys[1:]):
                if getattr(cur,attr):spans.append([cur.frame,nxt.frame-1])
            if getattr(t.keys[-1],attr):spans.append([11608,11608])
            return compact(spans)
        n0='arrow/'+n
        note(n0,'bearing',intervals('visible'),list(t.keys))
        for part in ('head','shaft'):
            register(n0+'/'+part,n0)
            register(n0,n0+'/'+part)
        register(n0,'profile')
    for word in motion.BOATS:
        source='arrow/boat.'+word
        for n,v in stage.items():
            if word in n.lower().replace('|',' ').split() or (v['asset'] and ('| '+word+' |')in assets[v['asset']]['label']):
                register(n,'identity/'+word)
        register(source,'identity/'+word)
    for j,word in enumerate(motion.HOMES):
        k='identity/home.'+word
        register('arrow/home.'+word,k);register('Tip | Home %02d'%j,k)
    for n in motion.CONCEPTS:
        src='arrow/concept.'+n
        for name in ['arrow/english','Type | end '+n,'Opal | '+n,'Address | '+n]:
            if name in data:register(name,src)
    for copied,prior in [('step.houseboat','boat.houseboat'),('concept.house','step.houseboat'),('step.patrol','boat.cutter'),('step.transport','boat.carrack')]:
        register('arrow/'+copied,'arrow/'+prior)
    for word in motion.M['sport']:register('arrow/step.sport','arrow/boat.'+word)
    for word in ['wood','brick','stone','patrol','sport','transport']:
        register('arrow/concept.'+word,'arrow/step.'+word)
    # A record for every additional generated dependency. The small maps
    # still use the base-anchored profile, plus live world-space label rigs.
    def generated(k,windows,desc,*controls):
        note(k,'teaching geometry',windows,desc)
        for c in controls:register(k,c)
    guide=sha(ROOT/'normal.py')
    generated('fleet/common-perpendicular',[[1711,1899]],guide,'normal.py','Common run',*('arrow/boat.'+w for w in motion.BOATS))
    spec=read('families.json')
    for family in spec['spaces']:
        names=family['pair']
        k='family/'+names[0]
        visible=[[10326,10557]] if names[0] in ('boat','house') else [[9814,10272]]
        generated(k,visible,[family,sha(ROOT/'families.py')],'families.py','families.json','profile','Raised hub | '+names[0])
        for w in names+[r[0] for r in family['neighbors']]:
            register(k,'word/'+w)
            if w in motion.BOATS:register(k,'identity/'+w)
            if w in motion.HOMES:register(k,'identity/home.'+w)
            if w in motion.CONCEPTS:register(k,'arrow/concept.'+w)
    maps=sha(ROOT/'context_maps.py')
    for group,span,words in [('boat',[9379,9515],motion.BOATS),('concept',[9417,9519],motion.CONCEPTS)]:
        generated('interior/'+group,[span],[maps,words],'context_maps.py','profile','families.py',
                  *('arrow/'+group+'.'+word for word in words))
    generated('wood/scores',[[6334,6485]],maps,'context_maps.py',*['identity/home.'+w for w in motion.HOMES])
    register('Lettering | Destination','caption')
    register('arrow/concept.house','copy_scale')
    register('@camera','identity/houseboat')
    for k in list(edges):
        if k not in data:note(k,'control or relation',[],k)
    # All foreground motion, typography, map projections and compositing depend on optics.
    note('@camera','optical rail',[[1,11608]],read('camera/rail.json'))
    for k in data:
        data[k]['consumers']=sorted(edges[k])
    return data

def trace(db,subject):
    seen=set();pending=[subject]
    while pending:
        key=pending.pop()
        if key in seen:continue
        seen.add(key)
        pending+=db[key]['consumers']
    if '@camera' in seen:seen.update(db)
    items={k:db[k]['visible'] for k in sorted(seen)if db[k]['visible']}
    return dict(definition=subject,possible=compact([span for v in items.values()for span in v]),effects=items)

if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--freeze':
        db=inventory()
        raw=gzip.compress(json.dumps(db,ensure_ascii=False,separators=(',',':')).encode(),6,mtime=0)
        atomic(ROOT/'art/index.json.gz',raw)
        lock={'version':2,'scene':sha(ROOT/'Chapter-2.blend'),'picture':picture_source(),
              'assets':{p.name:sha(p) for p in sorted((ROOT/'art').glob('*')) if p.is_file()},
              'sound':read('sound/mix.json')['pcm_sha256'],'records':len(db)}
        atomic(ROOT/'release.json',json.dumps(lock,indent=2).encode())
        print('Locked',len(db),'definitions and consumers')
    else:
        data=table('index')
        for n in sys.argv[1:]:print(json.dumps(trace(data,n),ensure_ascii=False,indent=1))
