"""NE-1 proof (U4-KIT-GRID-AXES): FAILS on the current spec (= v3 behaviour: axis lines leave with the grid at f94,
tags shrink f23-37), PASSES on spec + spec-rows-NE1-fill.json, and every known-bad fill probe FAILS.
  render-slot/cpulock --job U4-KIT-GRID-AXES -- nice -n 15 python3 work/u4-kit-grid-axes/proof_ne1.py
Exit 0 only when all three hold.
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne1_lib as L


def show(label, rows):
    print('== %s' % label)
    for n, ok, d in rows:
        print('  %s %s%s' % ('PASS' if ok else 'FAIL', n, ('  [' + d + ']') if (d and not ok) else ''))


def mutate(fill, fn):
    f = copy.deepcopy(fill); fn(f); return f


def ent(f, op, **m):
    return [e for e in f['entries'] if e['op'] == op and all(e.get('select', e.get('match', {})).get(k) == v for k, v in m.items())]


def main():
    wf, R = L.word_frames()
    spec = L.load_spec(); fill = json.load(open(L.FILL))
    ok = True
    rows, fails = L.check(spec, wf, R); show('current spec (v3 behaviour) -- must FAIL', rows)
    print('RESULT current spec: %s (%d fails)' % ('FAIL' if fails else 'PASS', len(fails)))
    ok &= bool(fails) and any(n.startswith('A1') for n, _, _ in fails)
    live = L.apply_fill(spec, fill)
    rows, fails = L.check(live, wf, R); show('spec + NE-1 fill -- must PASS', rows)
    print('RESULT spec+fill: %s (%d fails)' % ('FAIL' if fails else 'PASS', len(fails)))
    ok &= not fails
    # known-bad fills: each must FAIL the check (or be refused by the kit / applier)
    def axes_set(f, **kv):
        e = ent(f, 'set_grid_axes')[0]; e['value'].update(kv)
    def chan(f, owner, fn):
        for e in ent(f, 'replace_channel', owner=owner): fn(e['value'])
    def shift_pulse(v, df):
        for k in v['keys'][:3]:
            k['co'][0] += df; k['hl'][0] += df; k['hr'][0] += df
    probes = {
        'axes leave at f94 (old behaviour)': lambda f: axes_set(f, leave=94),
        'no axes window (option absent)': lambda f: f['entries'].remove(ent(f, 'set_grid_axes')[0]),
        'axes exit inside PA-3 stillness (1281->1295)': lambda f: axes_set(f, leave=1295),
        'axes exit after register (->1330)': lambda f: axes_set(f, leave=1330),
        'axes exit kind dissolve': lambda f: axes_set(f, exit='dissolve'),
        'grid z_axis true': lambda f: f.setdefault('_z', 1),
        'SIZE pulse 30 f late': lambda f: chan(f, 'Tag | SIZE', lambda v: shift_pulse(v, 30)),
        'RECENT pulse missing': lambda f: chan(f, 'Tag | RECENT', lambda v: v.update(keys=[k for k in v['keys'] if k['co'][1] < 1.05])),
        'EARLIER runs left at [1,36]': lambda f: ent(f, 'replace_runs', object='Tag | EARLIER')[0].update(value=[[1, 36]]),
        'Ink | SIZE runs left at [1,36]': lambda f: ent(f, 'replace_runs', object='Ink | SIZE')[0].update(value=[[1, 36]]),
        'tags kept past exit (runs to 1962)': lambda f: ent(f, 'replace_runs', object='Tag | SIZE')[0].update(value=[[1, 1962]]),
    }
    print('== known-bad probes -- each must FAIL')
    for name, fn in probes.items():
        bad = mutate(fill, fn)
        try:
            s = L.apply_fill(spec, bad)
            if bad.get('_z'):
                s['sets.json']['grid']['instance']['z_axis'] = True
            rows, fails = L.check(s, wf, R)
            caught = bool(fails); why = '; '.join(n for n, _, _ in fails[:2])
        except Exception as e:
            caught, why = True, 'refused: %r' % (e,)
        print('  %s %s  [%s]' % ('CAUGHT' if caught else 'MISSED', name, why[:200]))
        ok &= caught
    print('PROOF NE-1 %s' % ('PASS' if ok else 'FAIL'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
