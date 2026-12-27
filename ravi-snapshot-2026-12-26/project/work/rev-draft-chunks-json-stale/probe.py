import json, os, shutil, sys, tempfile
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import chunk_stills as CS
fails = []
def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond: fails.append(name)
tmp = tempfile.mkdtemp(prefix='rev-chunks-')
try:
    plan = {'units': [{'unit': 3, 'chunks': [
        {'chunk': 'U3-C1', 'frame_start': 1, 'frame_end': 842},
        {'chunk': 'U3-C2', 'frame_start': 843, 'frame_end': 1300}]}]}
    pp = os.path.join(tmp, 'CHUNKS.json'); json.dump(plan, open(pp, 'w'))
    os.makedirs(os.path.join(tmp, 'u3'))
    live_p = os.path.join(tmp, 'u3', 'chunks.json')
    def set_live(obj, raw=False):
        with open(live_p, 'w') as fh:
            fh.write(obj if raw else json.dumps(obj))
    good = {'unit': 'u3', 'frames': 1302, 'chunks': [
        {'id': 'c01', 'start': 1, 'end': 842}, {'id': 'c02', 'start': 843, 'end': 1302}]}
    set_live(good)
    r = CS.load_chunks(pp, 3)
    check('live 1302 wins over stale plan 1300', r[-1]['frame_end'] == 1302, str(r))
    check('chunk_id filter', CS.load_chunks(pp, 3, 'U3-C2')[0]['frame_end'] == 1302)
    for name, obj, raw in [
        ('gap', {'unit':'u3','frames':1302,'chunks':[{'id':'c01','start':1,'end':842},{'id':'c02','start':900,'end':1302}]}, False),
        ('not json', 'x{', True),
        ('list table', [1,2], False),
        ('bool start', {'unit':'u3','frames':1302,'chunks':[{'id':'c01','start':True,'end':842},{'id':'c02','start':843,'end':1302}]}, False),
        ('unhashable chunk entry', {'unit':'u3','frames':1302,'chunks':[[1],{'id':'c02','start':843,'end':1302}]}, False),
        ('chunks dict', {'unit':'u3','frames':1302,'chunks':{'c01':1}}, False),
        ('frames string', {'unit':'u3','frames':'1302','chunks':good['chunks']}, False),
        ('wrong id order', {'unit':'u3','frames':1302,'chunks':[{'id':'c02','start':1,'end':842},{'id':'c01','start':843,'end':1302}]}, False),
    ]:
        set_live(obj, raw)
        try:
            r = CS.load_chunks(pp, 3)
            check(name + ' refuses no-fallback', False, 'returned ' + str(r))
        except CS.Refuse as e:
            check(name + ' refuses no-fallback', True, str(e)[:90])
        except Exception as e:
            check(name + ' refuses no-fallback', False, 'crash %s: %s' % (type(e).__name__, e))
    os.remove(live_p)
    r = CS.load_chunks(pp, 3)
    check('no live table: plan fallback', r[-1]['frame_end'] == 1300, str(r))
    # symlink live table to malformed: isfile follows, must refuse
    bad = os.path.join(tmp, 'bad.json'); open(bad, 'w').write('nope')
    os.symlink(bad, live_p)
    try:
        CS.load_chunks(pp, 3); check('symlink malformed refuses', False)
    except CS.Refuse: check('symlink malformed refuses', True)
finally:
    shutil.rmtree(tmp)
print('FAILURES', fails or 'none')
sys.exit(1 if fails else 0)
