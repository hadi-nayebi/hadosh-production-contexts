"""KIT-CHECK-EXPECT-MPI-TRANSPOSE probe.

Live Unit 3 spec + real library censuses (kit/blend_census, plain Python):
1. placement_problems on the live spec -- mpi problems named.
2. The 4 re-parented objects: census parentinv (raw DNA float[4][4],
   column-major) vs layout mpi (row-major) untransposed and transposed.
3. Known-bad: layout mpi stored column-major (transposed rows) must FAIL
   placement_problems by name for every asymmetric one of the 4.
4. Hostile mpi shapes: missing / NaN / bool / wrong shape / flat list /
   census parentinv short / NaN -- each refused by name, never a pass.
5. Composition proof: spec_eval.world_matrices (layout mpi row-major,
   numpy @) vs the v6 evaluated dump matrices for the 4 objects.

Run from PROJ under cpulock:
  render-slot/cpulock --job KIT-CHECK-EXPECT-MPI-TRANSPOSE -- nice -n 15 \
    python3 work/kit-check-expect-mpi-transpose/probe.py
Exit 0 only when the live spec has no mpi problem, the column-major
known-bad fails by name, hostile shapes refuse by name, and the world
composition matches v6 within 1e-5 (float32 dump).
"""
import copy, json, os, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census, check_expect as X, selftest_checks as ST, spec_eval as E

SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
FOUR = ['History axis', 'Origin', 'Size axis',
        'Shimmer bead | speedboat | rim']


def load(name):
    return json.load(open(os.path.join(SPEC, name + '.json')))


def main():
    assets, layout, anim, sets = (load(n) for n in
                                  ('assets', 'layout', 'anim', 'sets'))
    # Full censuses the way selftest_checks builds them (assets, sets,
    # dictionary, desk_words), so placement is judged on the same inputs
    # the builder gate sees.
    S = ST._load(SPEC)
    layers, censuses, census_probs = ST._resolution_layers_censuses(S)
    paths = layers['library_paths']
    print('census problems:', census_probs)
    cen = {e['name']: e for e in censuses['assets']['object_parents']}

    probs, counts = X.placement_problems(assets, layout, anim,
                                         censuses, paths)
    mpi_probs = [p for p in probs if 'parentinv' in p or 'mpi' in p]
    print('live placement problems total=%d mpi=%d counts=%s'
          % (len(probs), len(mpi_probs), counts))
    for p in mpi_probs:
        print('  MPI-PROBLEM', p)
    for p in probs:
        if p not in mpi_probs:
            print('  other-problem', p)

    print('four re-parented objects: census parentinv vs layout mpi')
    worst_t = 0.0
    for n in FOUR:
        flat_census = cen[n]['parentinv']            # column-major DNA
        rows = layout['objects'][n]['mpi']           # row-major layout
        flat_rows = [x for r in rows for x in r]
        flat_transposed = [rows[r][c] for c in range(4) for r in range(4)]
        d_un = max(abs(a - b) for a, b in zip(flat_census, flat_rows))
        d_tr = max(abs(a - b) for a, b in zip(flat_census, flat_transposed))
        worst_t = max(worst_t, d_tr)
        print('  %-32s untransposed max|diff|=%.6g transposed=%.6g'
              % (n, d_un, d_tr))

    # Known-bad: layout stored column-major (rows transposed) must FAIL.
    bad_layout = copy.deepcopy(layout)
    for n in FOUR:
        m = bad_layout['objects'][n]['mpi']
        bad_layout['objects'][n]['mpi'] = [[m[c][r] for c in range(4)]
                                           for r in range(4)]
    bad_probs, _ = X.placement_problems(assets, bad_layout, anim,
                                        censuses, paths)
    bad_mpi = [p for p in bad_probs if 'parentinv' in p or 'mpi' in p]
    print('known-bad layout mpi stored column-major: mpi problems=%d'
          % len(bad_mpi))
    for p in bad_mpi:
        print('  KNOWN-BAD-CAUGHT', p)
    caught = {n for n in FOUR if any(repr(n) in p for p in bad_mpi)}

    # Hostile shapes on one of the four (asymmetric mpi): refuse by name.
    hostile = {}
    target = FOUR[3]
    shapes = {
        'layout mpi missing': lambda o: o.pop('mpi'),
        'layout mpi NaN': lambda o: o['mpi'][0].__setitem__(0, float('nan')),
        'layout mpi bool': lambda o: o['mpi'][0].__setitem__(0, True),
        'layout mpi flat list': lambda o: o.__setitem__(
            'mpi', [x for r in o['mpi'] for x in r]),
        'layout mpi 3 rows': lambda o: o.__setitem__('mpi', o['mpi'][:3]),
        'layout mpi huge int': lambda o: o['mpi'][0].__setitem__(0, 10 ** 400),
    }
    for label, mutate in shapes.items():
        lay = copy.deepcopy(layout)
        mutate(lay['objects'][target])
        ps, _ = X.placement_problems(assets, lay, anim, censuses, paths)
        named = [p for p in ps if repr(target) in p and 'mpi' in p
                 or repr(target) in p and 'parentinv' in p]
        hostile[label] = named[0] if named else None
        print('  hostile %-22s -> %s' % (label, hostile[label]))
    for label, mutate in {
            'census parentinv short': lambda e: e.__setitem__(
                'parentinv', e['parentinv'][:15]),
            'census parentinv NaN': lambda e: e['parentinv'].__setitem__(
                0, float('nan')),
            'census parentinv bool': lambda e: e['parentinv'].__setitem__(
                0, True)}.items():
        cs = copy.deepcopy(censuses)
        for e in cs['assets']['object_parents']:
            if e['name'] == target:
                mutate(e)
        ps, _ = X.placement_problems(assets, layout, anim, cs, paths)
        named = [p for p in ps if repr(target) in p]
        hostile[label] = named[0] if named else None
        print('  hostile %-22s -> %s' % (label, hostile[label]))

    # Composition: spec_eval world (row-major mpi) vs v6 evaluated dump.
    v6 = json.load(open(os.path.join(ROOT, 'unit3-build', 'dump', 'v6.json')))
    nf, no = v6['shapes']['mw.f32'][0], v6['shapes']['mw.f32'][1]
    mw = np.memmap(os.path.join(ROOT, 'unit3-build', 'dump', 'v6.mw.f32'),
                   dtype='<f4', mode='r', shape=(nf, no, 3, 4))
    idx = {k: i for i, k in enumerate(v6['keys'])}
    # Frames where all four sit at their composed rest/episode pose in
    # v6: the bead is parked elsewhere in v6 before its episode
    # (f1-2500 spec rest vs v6 parked differ 0.0132 by design; from
    # f3000 and through its drawn sweep f3926-3938 they agree).
    frames = [3000, 3500, 3926, 3930, 3938, 4084]
    worst = {}
    for f in frames:
        world = E.world_matrices(layout, anim, f, names=FOUR)
        for n in FOUR:
            ref = np.eye(4)
            ref[:3] = mw[f - 1, idx[n]]
            err = float(np.max(np.abs(world[n] - ref)))
            worst[n] = max(worst.get(n, 0.0), err)
    for n in FOUR:
        print('  world vs v6 %-32s worst max|diff| over %s = %.6g'
              % (n, frames, worst[n]))
    # The transposed (column-major-stored) mpi composed the same way:
    # how far off the v6 world it lands (the ~2 mm / rotation error).
    worst_bad = {}
    for f in frames:
        world = E.world_matrices(bad_layout, anim, f, names=FOUR)
        for n in FOUR:
            ref = np.eye(4)
            ref[:3] = mw[f - 1, idx[n]]
            err = float(np.max(np.abs(world[n] - ref)))
            worst_bad[n] = max(worst_bad.get(n, 0.0), err)
    for n in FOUR:
        print('  column-major mpi world vs v6 %-24s worst = %.6g'
              % (n, worst_bad[n]))

    ok = (not mpi_probs and worst_t <= 3e-8 and caught == set(FOUR)
          and all(hostile.values())
          and all(worst[n] <= 1e-5 for n in FOUR))
    print('PROBE', 'PASS' if ok else 'FAIL',
          'live_mpi_problems=%d transposed_worst=%.3g known_bad_caught=%s '
          'hostile_named=%d/%d world_worst=%.3g'
          % (len(mpi_probs), worst_t, sorted(caught),
             sum(1 for v in hostile.values() if v), len(hostile),
             max(worst.values())))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
