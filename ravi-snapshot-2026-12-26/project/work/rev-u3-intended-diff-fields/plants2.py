import copy, glob, json, os, sys
PROJ=os.path.expanduser('~/workspace/projects/section-zero-blender'); os.chdir(PROJ)
sys.path.insert(0,'unit3-build/spec')
import check_skeleton as C
live=json.load(open('unit3-build/spec/intended-differences.json'))
_U2=sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2,'*.json'))); _MAN=C.manifest_paths(); _BASE=C.load()
def probs(doc):
    spec=copy.deepcopy(_BASE); spec['intended-differences.json']=doc
    return [p for p in C.check(spec,_U2,_MAN) if 'intended' in p or 'known_bad' in p or 'pattern' in p or 'non-object' in p or 'compare not' in p]
fails=[]
def check(name,doc,want):
    ps=probs(doc); ok=any(want in p for p in ps)
    print(('PASS ' if ok else 'FAIL ')+name, ps[:2])
    if not ok: fails.append(name)
def mut(fn):
    d=copy.deepcopy(live); fn(d); return d
check('known_bad int',mut(lambda d:d['differences'][7].__setitem__('known_bad',123)),'known_bad missing')
check('known_bad dict',mut(lambda d:d['differences'][7].__setitem__('known_bad',{})),'known_bad missing')
check('known_bad nonempty list',mut(lambda d:d['differences'][7].__setitem__('known_bad',['x'])),'known_bad missing')
check('known_bad bool',mut(lambda d:d['differences'][7].__setitem__('known_bad',True)),'known_bad missing')
check('known_bad 2 chars',mut(lambda d:d['differences'][7].__setitem__('known_bad','ab')),'known_bad missing')
check('pattern zero',mut(lambda d:d['differences'][8].__setitem__('pattern',0)),'pattern missing')
check('pattern 1 char',mut(lambda d:d['differences'][8].__setitem__('pattern',' x')),'pattern missing')
check('differences dict',mut(lambda d:d.__setitem__('differences',{})),'no differences list')
check('differences str',mut(lambda d:d.__setitem__('differences','x')),'no differences list')
check('entry non-object',mut(lambda d:d['differences'].__setitem__(0,'x')),'non-object difference')
check('duplicate id',mut(lambda d:d['differences'].__setitem__(1,dict(d['differences'][0]))),'duplicate intended')
check('extra id',mut(lambda d:d['differences'].append(dict(d['differences'][0],id='bonus'))),'not set-equal')
check('id list unhashable',mut(lambda d:d['differences'][0].__setitem__('id',[])),'not set-equal')
check('compare weakened',mut(lambda d:d['differences'][7].__setitem__('compare','exempt')),"compare not 'judged'")
print('live intended problems',probs(live))
print('PLANTS2','ALL PASS' if not fails else f'FAIL {fails}')
