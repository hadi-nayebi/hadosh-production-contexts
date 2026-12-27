"""KIT-SETS-OPTIONAL probes: mutated temp copies of the frozen Unit 2 spec through kit/dryrun_build.run_spec.
Usage (from PROJ): python3 work/kit-sets-optional/probe.py"""
import json, os, sys, shutil, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import dryrun_build as DR
SRC = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen', 'unit2-build', 'spec')
def run(name, mut, layer, want):
    tmp = tempfile.mkdtemp(prefix='kso-'); d = os.path.join(tmp, 'spec'); shutil.copytree(SRC, d)
    try:
        s = json.load(open(os.path.join(d, 'sets.json'))); mut(s, d)
        json.dump(s, open(os.path.join(d, 'sets.json'), 'w'))
        rep = DR.run_spec(d)
        L = {l['layer']: l for l in rep['layers']}[layer]
        got = L['status'] + ' ' + L.get('error', '')
        if want == 'no-dictionary-read':
            hits = [a for a in rep['accessed'] if a.startswith('dictionary_rig')]
            got += ' dictionary_rig paths read: %d %s' % (len(hits), hits[:3])
            ok = L['status'] == 'ok' and not hits
        else:
            ok = (want == 'ok' and L['status'] == 'ok') or (want != 'ok' and L['status'] != 'ok' and want in got)
        print('%-4s %-62s %s: %s' % ('PASS' if ok else 'FAIL', name, layer, got[:150]))
        return ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
def nolib(s, d, reason='Unit 5 is inside the computer: no workshop set'):
    s['library'] = None
    if reason is not None: s['library_reason'] = reason
def nodict(s, d):
    s['groups']['rigged_assets'] = {}; os.remove(os.path.join(d, 'dictionary_rig.json'))
res = [
 run('library null + reason, no dictionary -> L1 ok (no set linked)', lambda s, d: (nolib(s, d), nodict(s, d)), 'L1_sets', 'ok'),
 run('library null + reason, no dictionary -> L4 never reads dictionary_rig', lambda s, d: (nolib(s, d), nodict(s, d)), 'L4_anim', 'no-dictionary-read'),
 run('library null, no reason -> refused by name', lambda s, d: (nolib(s, d, None), nodict(s, d)), 'L1_sets', 'library_reason is missing'),
 run('library null, reason blank -> refused by name', lambda s, d: (nolib(s, d, '  '), nodict(s, d)), 'L1_sets', 'library_reason is missing'),
 run('library null + rigid movers -> refused by name', lambda s, d: (nolib(s, d), nodict(s, d), s['groups'].__setitem__('rigid_movers', {'tray': {'members': ['x'], 'collection': 'c'}})), 'L1_sets', 'rigid_movers declares movers'),
 run('library "" (string) -> refused by name', lambda s, d: s.__setitem__('library', ''), 'L1_sets', 'must be an object'),
 run('library {} (falsy object) -> refused by name', lambda s, d: s.__setitem__('library', {}), 'L1_sets', 'must be an object'),
 run('library [] (falsy list) -> refused by name', lambda s, d: s.__setitem__('library', []), 'L1_sets', 'must be an object'),
 run('library key deleted -> KeyError library (unchanged)', lambda s, d: s.pop('library'), 'L1_sets', "KeyError: 'library'"),
 run('rigged_assets {} but dictionary_rig.json present -> L4 refused', lambda s, d: s['groups'].__setitem__('rigged_assets', {}), 'L4_anim', 'dictionary_rig.json present but'),
 run('rigged declared, dictionary_rig.json missing -> L1 fails by name', lambda s, d: os.remove(os.path.join(d, 'dictionary_rig.json')), 'L1_sets', 'dictionary_rig'),
 run('rigged_assets key missing -> KeyError rigged_assets', lambda s, d: s['groups'].pop('rigged_assets'), 'L1_sets', 'rigged_assets'),
]
print('PROBES %d/%d PASS' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
