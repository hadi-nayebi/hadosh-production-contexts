"""Complete-row leader plants: deepcopy a real items row into more_items,
corrupt only from/local, so consumer-scan enter-missing cannot mask the result."""
import copy, glob, os, sys
sys.path.insert(0, 'unit3-build/spec')
import check_skeleton as C
spec = C.load()
u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, '*.json')))
man = C.manifest_paths()
live = C.check(spec, u2, man)

def variant(name, fn):
    s = copy.deepcopy(spec)
    row = copy.deepcopy(s['leaders.json']['items'][0])
    row['id'] = 'REV plant leader'
    fn(row)
    s['leaders.json']['more_items'].append(row)
    try:
        r = [x for x in C.check(s, u2, man) if x not in live]
        print(('CAUGHT' if r else 'SURVIVED'), name, r[:2])
    except Exception as e:
        print('CRASH', name, type(e).__name__, e)

variant('complete row, honest copy (control-ish, dup anchor)', lambda r: None)
variant('complete row from.local NaN', lambda r: r['from'].update(local=[float('nan')] * 3))
variant('complete row from.local text', lambda r: r['from'].update(local='far'))
variant('complete row from.local short [1,2]', lambda r: r['from'].update(local=[1, 2]))
variant('complete row from = text', lambda r: r.update({'from': 'hub'}))
variant('complete row from.local dead-era', lambda r: r['from'].update(local=[-41100.0, 9000.0, 15700.0]))
print('PLANTS2 DONE')
