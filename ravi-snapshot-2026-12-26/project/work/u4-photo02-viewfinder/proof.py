"""U4-PHOTO02-VIEWFINDER proof: judge spec-copy + fill per-frame, apply guard entries,
census diffs, Unit 3 precedent, built C2 dump presence, known-bads.
cwd PROJ: python3 work/u4-photo02-viewfinder/proof.py"""
import copy, hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo02_lib as L

PROJ = L.PROJ
SPEC = os.path.join(PROJ, 'unit4-build/spec')
COPY = os.path.join(PROJ, 'work/u4-photo02-viewfinder/spec-copy')
FILL = os.path.join(PROJ, 'unit4-build/spec-rows-photo02-fill.json')

def hashes(specdir):
    return {n: hashlib.sha256(open(os.path.join(specdir, n), 'rb').read()).hexdigest()
            for n in sorted(os.listdir(specdir)) if n.endswith('.json')}

def main():
    live_before = hashes(SPEC)
    spec = L.load_spec(COPY)
    fill = L.J(FILL)
    problems = L.judge(spec, fill)
    print('judge spec-copy problems', len(problems), problems)
    applied, changed = L.apply_fill(spec, fill)
    print('apply changed paths', len(changed), changed)
    print('judge applied problems', len(L.judge(applied, fill)))
    # per-frame presence summary
    hide = spec['u4-hide-render.json']['objects']
    for n in L.FAMILY:
        runs = hide[n]['runs']
        drawn = sum(b - a + 1 for a, b in runs)
        print('presence', n, runs, 'drawn', drawn)
    # scale samples
    keys = L.channel(spec['anim.json'], 'B040', 'scale', 0)['keys']
    for f in (691, 692, 696, 697, 701, 702):
        print('B040 scale f%d' % f, round(L.S.eval_fcurve(keys, f, 'CONSTANT'), 6))
    # Unit 3 precedent
    u3hide = L.J(os.path.join(PROJ, 'unit3-build/spec/u3-hide-render.json'))['objects']
    u3lay = L.J(os.path.join(PROJ, 'unit3-build/spec/layout.json'))['objects']
    print('unit3 corners runs', u3hide['Viewfinder corner']['runs'],
          'counter runs', u3hide['Tag | 01']['runs'],
          'ink body', u3lay['Ink | 01']['data']['body'],
          'flash runs', u3hide['Flash']['runs'])
    # built C2 GEN dump presence (Blender-evaluated, read-only)
    d = L.J(os.path.join(PROJ, 'unit4-build/dump-gen-c02/gen.json'))
    a = np.fromfile(os.path.join(PROJ, 'unit4-build/dump-gen-c02/gen.pres.u8'),
                    dtype=np.uint8).reshape(d['n_frames'], len(d['keys']))
    dump_ok = True
    for n in L.FAMILY:
        fr = np.where(a[:, d['keys'].index(n)] > 0)[0] + d['frames'][0]
        got = [int(fr.min()), int(fr.max()), len(fr)] if len(fr) else []
        print('dump-gen-c02 presence', n, got)
        dump_ok = dump_ok and got == [692, 701, 10]
    # known-bads: each mutant must FAIL judge by name
    mutants = {}
    m = copy.deepcopy(spec); m['u4-hide-render.json']['objects']['Viewfinder corner']['runs'] = [[682, 701]]
    mutants['early corner (v3 SO-2 defect)'] = (m, fill)
    m = copy.deepcopy(spec); m['u4-hide-render.json']['objects']['Tag | 02']['runs'] = [[692, 707]]
    mutants['counter held to flash end'] = (m, fill)
    m = copy.deepcopy(spec); del m['u4-hide-render.json']['objects']['Viewfinder corner.003']
    mutants['missing corner'] = (m, fill)
    m = copy.deepcopy(spec); m['layout.json']['objects']['Ink | 02']['data']['body'] = '2'
    mutants['counter body not 02'] = (m, fill)
    m = copy.deepcopy(spec)
    ch = L.channel(m['anim.json'], 'B040', 'scale', 0)
    ch['keys'][1]['co'][0] = 700.0
    mutants['full scale late (not at flash)'] = (m, fill)
    mutants['empty fill no declaration'] = (spec, {'entries': [], 'values': {}})
    caught = 0
    for name, (ms, mf) in mutants.items():
        probs = L.judge(ms, mf)
        print('known-bad', name, 'caught', bool(probs), probs[:2])
        caught += bool(probs)
    print('known-bads caught', caught, '/', len(mutants))
    # hostile shapes refuse by name
    hostile = 0
    for bad in [None, [], {'entries': 'x'}, {'entries': [42]}]:
        try:
            L.apply_fill(spec, bad); print('hostile NOT refused', bad)
        except L.Refused as e:
            hostile += 1; print('hostile refused by name:', e)
    print('hostile refused', hostile, '/ 4')
    live_after = hashes(SPEC)
    print('live spec unchanged during proof', live_before == live_after,
          'files', len(live_before))
    ok = (not problems and not changed and dump_ok and caught == len(mutants)
          and hostile == 4 and live_before == live_after)
    print('PROOF', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
