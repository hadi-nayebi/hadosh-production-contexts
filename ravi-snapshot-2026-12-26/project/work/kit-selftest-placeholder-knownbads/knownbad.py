import json, os, shutil, sys, tempfile
sys.path.insert(0, 'kit')
import spec_eval as E
import selftest_checks as ST

src = 'unit3-build/spec-chunk-0001-0842'
d = tempfile.mkdtemp(prefix='kb-chunk-', dir='work')
try:
    for f in os.listdir(src):
        if f.endswith('.json'):
            shutil.copy(os.path.join(src, f), os.path.join(d, f))
    # plant TODO in an in-range chunk file the builder reads
    p = os.path.join(d, 'sets.json'); sets = json.load(open(p))
    sets['planted'] = 'TODO_DUMP:unfilled'
    json.dump(sets, open(p, 'w'))
    print('refuse_placeholder on TODO-planted chunk copy:', E.refuse_placeholder(d))
    S = dict(dir=os.path.abspath(d), hide_name=E.hide_layer_name(d))
    print('selftest placeholder known-bads on planted copy (accepted=True is a MISS):')
    for name, m in [
        ('fades-placeholder file', lambda f: f.__setitem__('fades-placeholder', dict(status='PLACEHOLDER'))),
        ('fades status', lambda f: f.__setitem__('fades', dict(f.get('fades', {}), status='PLACEHOLDER'))),
    ]:
        print(' ', name, ST._actual_spec_copy(S, m)[0])
    # adjacent fill with planted TODO: nothing in selftest reads it
    fill = json.load(open('unit3-build/spec-hub-fill.json'))
    fill['hub'] = dict(fill.get('hub', {}), point='TODO_DUMP:unfilled')
    print('adjacent spec-hub-fill TODO: refuse_placeholder reads fills?', 
          'no API' )
finally:
    shutil.rmtree(d, ignore_errors=True)
