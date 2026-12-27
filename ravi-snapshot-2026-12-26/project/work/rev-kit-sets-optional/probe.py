"""REV-KIT-SETS-OPTIONAL reviewer probes (unseen shapes + other consumers).
From PROJ: python3 work/rev-kit-sets-optional/probe.py"""
import json, os, sys, shutil, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import dryrun_build as DR, preflight_build as PF
SRC = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen', 'unit2-build', 'spec')

def mutated(mut):
    tmp = tempfile.mkdtemp(prefix='rkso-'); d = os.path.join(tmp, 'spec')
    shutil.copytree(SRC, d)
    s = json.load(open(os.path.join(d, 'sets.json'))); mut(s, d)
    json.dump(s, open(os.path.join(d, 'sets.json'), 'w'))
    return tmp, d, s

def layer(d, name):
    rep = DR.run_spec(d)
    L = {l['layer']: l for l in rep['layers']}[name]
    return L['status'] + ' ' + L.get('error', '')

def nolib(s, d):
    s['library'] = None; s['library_reason'] = 'Unit 5 inside computer'
    s['groups']['rigid_movers'] = {}; s['groups']['rigged_assets'] = {}
    os.remove(os.path.join(d, 'dictionary_rig.json'))

cases = []
def case(name, mut, fn):
    tmp, d, s = mutated(mut)
    try: print('%-58s %s' % (name, fn(d, s)[:220]))
    except Exception as e: print('%-58s CRASH %s: %s' % (name, type(e).__name__, e))
    finally: shutil.rmtree(tmp, ignore_errors=True)

# Documented Unit 5 shape through the other consumers (preflight admission gate)
case('U5 shape -> preflight _probe_L1', nolib,
     lambda d, s: repr(PF._probe_L1({'sets': s, 'layout': {'objects': {}}})))
case('U5 shape -> dryrun L1/L4', nolib,
     lambda d, s: layer(d, 'L1_sets') + ' | ' + layer(d, 'L4_anim'))
# Declared set, file missing / malformed dict (parent's known-bad)
case('library path missing file -> L1', lambda s, d: s['library'].__setitem__('path', 'kit/no-such-set.blend'),
     lambda d, s: layer(d, 'L1_sets'))
case('library {path only} -> L1', lambda s, d: s.__setitem__('library', {'path': 'kit/workshop_set.blend'}),
     lambda d, s: layer(d, 'L1_sets'))
case('library {collection only} -> L1', lambda s, d: s.__setitem__('library', {'collection': 'Workshop'}),
     lambda d, s: layer(d, 'L1_sets'))
case('library {path:123,collection:456} -> L1', lambda s, d: s.__setitem__('library', {'path': 123, 'collection': 456}),
     lambda d, s: layer(d, 'L1_sets'))
# Unseen shapes around the new helpers
case('library null + rigged declared -> L1 (dictionary built?)',
     lambda s, d: (s.__setitem__('library', None), s.__setitem__('library_reason', 'x'),
                   s['groups'].__setitem__('rigid_movers', {})),
     lambda d, s: layer(d, 'L1_sets'))
case('rigged_assets="dictionary" (string) -> L4',
     lambda s, d: s['groups'].__setitem__('rigged_assets', 'dictionary'),
     lambda d, s: layer(d, 'L4_anim'))
case('rigged_assets=["dictionary"] (list) -> L4',
     lambda s, d: s['groups'].__setitem__('rigged_assets', ['dictionary']),
     lambda d, s: layer(d, 'L4_anim'))
case('groups deleted, library null+reason -> L1',
     lambda s, d: (s.__setitem__('library', None), s.__setitem__('library_reason', 'x'), s.pop('groups')),
     lambda d, s: layer(d, 'L1_sets'))
case('library_reason=123 (non-string) -> L1',
     lambda s, d: (nolib(s, d), s.__setitem__('library_reason', 123)),
     lambda d, s: layer(d, 'L1_sets'))
case('library=true -> L1', lambda s, d: s.__setitem__('library', True),
     lambda d, s: layer(d, 'L1_sets'))
# Census: live spec sets.json shapes Units 1-4 (+ any unit5 spec yet)
import glob
outside = 0
for p in sorted(glob.glob(os.path.join(ROOT, 'unit*-build', 'spec', 'sets.json'))):
    s = json.load(open(p)); lib = s.get('library', 'MISSING')
    if not (isinstance(lib, dict) and lib.get('path')) and lib is not None: outside += 1
    print('CENSUS %-40s library=%s rigged=%s' % (os.path.relpath(p, ROOT),
          type(lib).__name__ if not isinstance(lib, dict) else lib.get('path'),
          list((s.get('groups') or {}).get('rigged_assets') or {})))
print('CENSUS count_outside %d' % outside)
