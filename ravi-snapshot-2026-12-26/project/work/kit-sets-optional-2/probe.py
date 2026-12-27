import copy, json, os, sys
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit'))
import preflight_build as P, check_expect as X
fails=[]
def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ')+name, detail if not cond else '')
    if not cond: fails.append(name)
u5=json.load(open(os.path.join(ROOT,'unit5-build/spec/sets.json')))
check('live U5 sets is null+reason, movers/rigged empty',
      u5['library'] is None and u5['library_reason'].strip()
      and u5['groups']=={'rigged_assets':{},'rigid_movers':{}})
p=P._probe_L1({'sets':copy.deepcopy(u5),'layout':{'objects':{}}})
check('U5 shape passes _probe_L1', p==[], p)
probs,_=X.builder_resolution({'sets':copy.deepcopy(u5)},{})
bad=[x for x in probs if 'sets_collection' in x or 'no sets census' in x]
check('U5 shape: no sets_collection / sets-census problem', bad==[], bad)
def mut(fn):
    s=copy.deepcopy(u5); fn(s); return s
cases=[
 ('null no reason', mut(lambda s:s.pop('library_reason')), 'library_reason is missing'),
 ('null blank reason', mut(lambda s:s.__setitem__('library_reason',' ')), 'library_reason is missing'),
 ('null + movers', mut(lambda s:s['groups'].__setitem__('rigid_movers',{'g':{'members':['x']}})), 'rigid_movers declares movers'),
 ('library true', mut(lambda s:s.__setitem__('library',True)), 'must be an object {path, collection} or null'),
 ('library missing', mut(lambda s:s.pop('library')), 'sets.library'),
 ('declared missing file', mut(lambda s:s.__setitem__('library',{'path':'no/such.blend','collection':'C'})), 'no/such.blend', 'no sets census'),
]
for name,s,needle,*rest in cases:
    p=P._probe_L1({'sets':copy.deepcopy(s),'layout':{'objects':{}}})
    check('preflight refuses '+name, any(needle in x for x in p), p)
    probs,_=X.builder_resolution({'sets':copy.deepcopy(s)},{})
    check('builder_resolution refuses '+name, any((rest[0] if rest else needle) in x for x in probs), [x for x in probs if 'sets' in x])
for u in (1,2,3,4):
    d=os.path.join(ROOT,'unit%d-build/spec'%u)
    if not os.path.isdir(d): print('skip U%d no spec'%u); continue
    S,_,_,_=P._load_spec(d)
    p=[x for x in P._probe_L1(S) if 'sets.library' in x]
    check('U%d declared set: no library problem'%u, p==[], p)
print('FAILS',fails); sys.exit(1 if fails else 0)
