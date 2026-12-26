import copy, json, os, sys, tempfile
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit')); sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import spec_eval as E
import roundtrip as R
P=lambda *a: os.path.join(ROOT,*a)
L=lambda n: json.load(open(P('unit2-build/spec',n+'.json')))

# 1 presence
hide=L('u2-hide-render')
for n in R.P1: print('P1',n,hide['objects'][n]['runs'])

# 2 placeholder shapes in temp dirs
def shape(files):
    with tempfile.TemporaryDirectory() as d:
        for name,obj in files.items():
            if obj is None: open(os.path.join(d,name),'w').write('{}')
            else: json.dump(obj,open(os.path.join(d,name),'w'))
        return E.placeholder_problems(d)
print('placeholder file', shape({'fades-placeholder.json':None}))
print('placeholder index', shape({'INDEX.json':{'order':['fades-placeholder']}}))
print('placeholder status lower', shape({'fades.json':{'status':'placeholder'}}))
print('placeholder intended id', shape({'intended-differences.json':{'differences':[{'id':'FADES-PLACEHOLDER'}]}}))
print('authored ok', shape({'fades.json':{'status':'authored'},'INDEX.json':{'order':['fades']}}))
print('no fades ok', shape({}))
# evasions?
print('intended status placeholder, id innocuous', shape({'intended-differences.json':{'differences':[{'id':'FADES','status':'placeholder'}]}}))
print('fades status missing', shape({'fades.json':{'groups':[]}}))
print('index inputs placeholder', shape({'INDEX.json':{'order':['fades'],'inputs':['fades-placeholder']}}))

# hide layer name / plan U1+U2
for unit,specdir in [('U2','unit2-build/spec')]:
    d=P(specdir); print(unit,'hide layer',E.hide_layer_name(d))
    a=L('assets'); s=L('sets'); plan=E.hide_plan(hide,a,s,dict(replaces=[],strokes=[]),(),frame_end=L('render')['frame_end'])
    print(unit,'keyed',len(plan['keyed']),'driven',len(plan['driven']))
    for n in R.P1: print(' plan hidden',n,plan['keyed'].get(n))
# U1 spec locate
import glob
print('u1 hide files',glob.glob(P('unit1-build/spec/*hide*')))
d=P('unit1-build/spec'); print('U1 hide layer',E.hide_layer_name(d), 'placeholder',E.placeholder_problems(d))
a=json.load(open(os.path.join(d,'assets.json'))); s=json.load(open(os.path.join(d,'sets.json')))
dash=json.load(open(os.path.join(ROOT,a['procedural'][0]['spec']))) if a.get('procedural') else dict(replaces=[],strokes=[])
dm=s.get('groups',{}).get('rigged_assets',{}).get('dictionary',{}).get('members',[])
rend=json.load(open(os.path.join(d,'render.json')))
plan=E.hide_plan(json.load(open(os.path.join(d,'u1-hide-render.json'))),a,s,dash,dm,frame_end=rend['frame_end'])
print('U1 keyed',len(plan['keyed']),'frame_end',rend['frame_end'])

# fades applied evasions
fades=L('fades'); print('fades groups',[(g['id'],len(g['members'])) for g in fades['groups']])
print('fades not applied',E.fades_applied_problems(fades,None,None))
print('fades report ok but NO materials ensured empty dict',E.fades_applied_problems(fades,[{'id':fades['groups'][0]['id']}],{}))
print('fades linked-unprepared',E.fades_applied_problems(fades,[{'id':fades['groups'][0]['id']}],{'m':'linked-unprepared'}))

# 3 completeness: load layers like roundtrip main (need inv/keys/audio/clear/leftover)
# clear/leftover derivation needs evaluated_vis in main; instead reconstruct: clear by name, leftover = objects not kept/clear
inv=json.load(open(P('unit2-build/dump/dump-FIX1.json')))
# keys file locate in roundtrip main

keys=json.load(open(P('unit2-build/dump/keys-FIX1.json')))
audio=json.load(open(P('unit2-build/proof/u2-audio-kit.json')))
layers=dict(anim=L('anim'),look=L('look'),layout=L('layout'),hide=hide,assets=L('assets'),
            camera=L('camera'),render=L('render'),sound=L('sound'),index=L('INDEX'),intended=L('intended-differences'))
clear={o['name'] for o in inv['objects'] if o['name'].startswith('Clear plate | ')}
leftover={o['name'] for o in inv['objects']}-set(layers['layout']['objects'])-clear
print('counts objects',len(inv['objects']),'kept',len(layers['layout']['objects']),'clear',len(clear),'leftover',len(leftover))
print('validate clean',R.validate_spec(copy.deepcopy(layers),inv,keys,audio,clear,leftover)[:5])
def probe(label,mut):
    x=copy.deepcopy(layers)
    try:
        mut(x); print(label, R.validate_spec(x,inv,keys,audio,clear,leftover)[:3] or 'PASS ***')
    except Exception as e:
        print(label,'RAISES',type(e).__name__,str(e)[:120])
probe('delete channel',lambda x: x['anim']['channels'].pop(0))
probe('delete static channel',lambda x: x['anim']['static'].pop(0))
probe('delete look param',lambda x: x['look']['params'].pop(0))
probe('delete object',lambda x: x['layout']['objects'].pop(sorted(x['layout']['objects'])[0]))
probe('delete whole assets group',lambda x: x['assets']['groups'].pop(sorted(x['assets']['groups'])[0]))
probe('delete assets dictionary',lambda x: x['assets'].pop('dictionary',None))
probe('perturb assets procedural content',lambda x: x['assets'].update(procedural=[{'bogus':1}]))
probe('perturb layout mpi values (shape ok)',lambda x: x['layout']['objects'][sorted(x['layout']['objects'])[0]].update(mpi=[[9,0,0,0],[0,9,0,0],[0,0,9,0],[0,0,0,1]]))
probe('perturb camera object loc fields extra',lambda x: x['camera'].update(bogus=123))
probe('delete render field samples?',lambda x: x['render'].pop('samples',None))
print('render keys',sorted(layers['render']))
print('assets keys',sorted(layers['assets']),'groups',sorted(layers['assets'].get('groups',{})))
print('camera keys',sorted(layers['camera']))
probe('delete sound takes entry field',lambda x: x['sound']['mix'].pop('takes',None))
probe('perturb intended difference status',lambda x: x['intended']['differences'][0].update(status='pending'))
