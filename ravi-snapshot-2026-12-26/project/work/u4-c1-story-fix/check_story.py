"""U4-C1-STORY-FIX proof: build fill, apply to a COPY of live spec, per-frame diff
f1-1962 (numpy), sibling census, known-bad mutants. Live spec is never written."""
import copy, hashlib, json, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_lib as S
from ne1_lib import eval_keys

fails = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + detail if detail else ''))
    if not ok:
        fails.append(name)


def load_spec(d):
    return {n: S.J(os.path.join(d, n)) for n in sorted(os.listdir(d)) if n.endswith('.json')}


def presence(spec):
    """{name: bool[1962]} for every judged name; unkeyed members draw every frame."""
    hide = spec['u4-hide-render.json']
    members = set()
    for v in spec['assets.json']['groups'].values():
        members |= set(v.get('members', []))
    universe = sorted(set(hide['objects']) | set(hide['always_visible']) |
                      set(hide['always_hidden']) | members |
                      set(spec['layout.json']['objects']))
    out, unkeyed = {}, []
    for n in universe:
        a = np.zeros(S.FRAMES, dtype=bool)
        if n in hide['objects']:
            for lo, hi in hide['objects'][n]['runs']:
                a[lo - 1:hi] = True
        elif n in hide['always_hidden']:
            pass
        elif n in hide['always_visible']:
            a[:] = True
        else:
            a[:] = True
            unkeyed.append(n)
        out[n] = a
    return out, universe, unkeyed


def judge(before, after, declared):
    """Return list of undeclared (name, first, last) presence diffs."""
    bad = []
    for n in sorted(set(before) | set(after)):
        b = before.get(n, np.zeros(S.FRAMES, bool))
        a = after.get(n, np.zeros(S.FRAMES, bool))
        d = np.where(b != a)[0] + 1
        if len(d) == 0:
            continue
        lo, hi = declared['presence'].get(n, (None, None))
        if lo is None or d[0] < lo or d[-1] > hi:
            bad.append((n, int(d[0]), int(d[-1])))
    return bad


def main():
    wf, take, entries, declared = S.build_fill()
    print('word frame B037 speed =', wf, 'take start', take)
    print('declared presence diffs', json.dumps(declared['presence'], sort_keys=True))
    print('declared scale diffs', json.dumps(declared['scale'], sort_keys=True))
    words, census = S.sibling_census()
    print('spoken words', json.dumps({'%s %s' % k: v for k, v in sorted(words.items())}))
    for n, runs in census:
        chunks = [c for c, (lo, hi) in S.CHUNKS.items()
                  if any(a <= hi and b >= lo for a, b in runs)]
        print('census', n, runs, 'chunks', ','.join(chunks))

    fill = {
        'job': 'U4-C1-STORY-FIX',
        'basis': '1962-frame build basis; live unit4-build/spec read-only at build time; '
                 'apply to live spec with the C1 re-draft after C2 (owner U4-C1-STORY-FIX fill, '
                 'application job to be registered by coordinator at C1 re-draft)',
        'status': 'fill only; this job never writes spec/ (C2 build running); proof on '
                  'work/u4-c1-story-fix/spec-copy',
        'rows': ['REV-U4-GEN-C1-2', 'REV-U4-GEN-C1-3'],
        'apply': {
            'schema': 'entries[] like spec-rows-NE1-fill.json; every op checked against was',
            'replace_runs': 'u4-hide-render.json objects[match.object].runs: assert == was, set value',
            'replace_channel': 'anim.json channels entry (owner,path,index): assert key co list == was_keys, replace with value',
            'add_always_hidden': 'u4-hide-render.json always_hidden += value (each name must be undeclared in objects/always_visible/always_hidden)',
            'reference_applier': 'work/u4-c1-story-fix/story_lib.py apply_fill(spec, fill) (pure; the proof uses it)',
        },
        'values': {
            'speed_word_frame': wf,
            'speed_word_source': 'rows_a_lib.word_frames B037 (locked word list re-anchored to take onsets); take start f%d' % take,
            'pill_family': S.PILL,
            'pill_first_drawn': wf,
            'pill_exit_kept': entries[0]['value'][0][1],
            'right_angle_early_never_drawn': S.RA_EARLY,
            'right_angle_c3_unchanged': S.RA_C3,
            'declared_presence_diff_windows': declared['presence'],
            'declared_scale_diff_windows': declared['scale'],
        },
        'entries': entries,
    }
    with open(S.FILL, 'w') as fh:
        json.dump(fill, fh, indent=1)
        fh.write('\n')
    print('fill written', S.FILL, 'entries', len(entries))

    live = load_spec(S.SPEC)
    copy_dir = os.path.join(S.HERE, 'spec-copy')
    if os.path.isdir(copy_dir):
        shutil.rmtree(copy_dir)
    shutil.copytree(S.SPEC, copy_dir,
                    ignore=shutil.ignore_patterns('__pycache__', '*.py', '*.tsv'))
    after = S.apply_fill(live, fill)
    for fn, doc in after.items():
        with open(os.path.join(copy_dir, fn), 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')
    print('spec copy', copy_dir, 'files', len(after))

    pb, ub, unkeyed_b = presence(live)
    pa, ua, unkeyed_a = presence(after)
    print('judged names before', len(ub), 'after', len(ua),
          'unkeyed-drawn before', len(unkeyed_b), unkeyed_b,
          'after', len(unkeyed_a), unkeyed_a)
    check('unjudged 0', set(ub) == set(ua) and len(ua) > 0)
    check('unkeyed leak closed', not [n for n in S.RA_EARLY if n in unkeyed_a])
    bad = judge(pb, pa, declared)
    check('presence diffs only declared', bad == [], str(bad))
    for n in S.PILL:
        f = np.where(pa[n])[0] + 1
        check('pill %s first/exit' % n, (int(f[0]), int(f[-1])) == (wf, fill['values']['pill_exit_kept']),
              '%d-%d n=%d' % (f[0], f[-1], len(f)))
    for n in S.RA_EARLY:
        check('early RA %s never drawn' % n, not pa[n].any(),
              'before n=%d' % int(pb[n].sum()))
        for c, (lo, hi) in S.CHUNKS.items():
            check('early RA %s absent %s' % (n, c), not pa[n][lo - 1:hi].any())
    for n in S.RA_C3:
        f = np.where(pa[n])[0] + 1
        check('C3 RA %s unchanged' % n, bool((pb[n] == pa[n]).all()),
              '%d-%d' % (f[0], f[-1]))
    # heading scale evaluated per frame, all 3 indices
    for idx in (0, 1, 2):
        def chan(spec):
            return [c for c in spec['anim.json']['channels']
                    if (c['owner'], c['path'], c['index']) == ('B036 | Speed heading', 'scale', idx)][0]
        vb = np.array([eval_keys(chan(live)['keys'], f) for f in range(1, S.FRAMES + 1)])
        va = np.array([eval_keys(chan(after)['keys'], f) for f in range(1, S.FRAMES + 1)])
        d = np.where(np.abs(vb - va) > 1e-9)[0] + 1
        lo, hi = declared['scale']['B036 | Speed heading scale[%d]' % idx]
        check('scale[%d] diff only declared' % idx,
              len(d) > 0 and d[0] >= lo and d[-1] <= hi,
              'diff %d-%d declared %d-%d full_at %d exit_keys %s' % (
                  d[0], d[-1], lo, hi, int(np.where(va >= 1.0)[0][0]) + 1,
                  [k['co'] for k in chan(after)['keys'][2:]]))
    # no other spec file content changed beyond the two targets
    changed = sorted(fn for fn in live if live[fn] != after[fn])
    check('only target files changed', changed == ['anim.json', 'u4-hide-render.json'], str(changed))

    # known-bads: each mutant must be caught by judge / applier by name
    def mutant(name, fn):
        m = copy.deepcopy(after)
        fn(m)
        pm, _, _ = presence(m)
        caught = judge(pb, pm, declared)
        # also direct story assertions
        story_bad = []
        for n in S.PILL:
            f = np.where(pm[n])[0] + 1
            if len(f) == 0 or int(f[0]) != wf or int(f[-1]) != fill['values']['pill_exit_kept']:
                story_bad.append(n)
        for n in S.RA_EARLY:
            if pm[n].any():
                story_bad.append(n)
        check('known-bad caught: ' + name, bool(caught or story_bad),
              'undeclared=%s story=%s' % (caught, story_bad))

    mutant('pill start one frame early', lambda m: m['u4-hide-render.json']['objects']
           ['Tag | SPEED'].__setitem__('runs', [[wf - 1, 514]]))
    mutant('pill exit moved', lambda m: m['u4-hide-render.json']['objects']
           ['SPEED | enamel'].__setitem__('runs', [[wf, 513]]))
    mutant('right angle back (always_hidden dropped)', lambda m: m['u4-hide-render.json']
           .__setitem__('always_hidden',
                        [x for x in m['u4-hide-render.json']['always_hidden']
                         if x not in S.RA_EARLY]))
    mutant('undeclared object run change', lambda m: m['u4-hide-render.json']['objects']
           ['Tag | SIZE'].__setitem__('runs', [[2, 1312]]))
    mutant('C3 right angle shifted', lambda m: m['u4-hide-render.json']['objects']
           ['Right angle.002'].__setitem__('runs', [[1747, 1815]]))
    # applier refusals
    for name, badfill in [
            ('was mismatch refused', {'entries': [dict(entries[0], was=[[1, 2]])]}),
            ('unknown op refused', {'entries': [{'op': 'nope', 'target': 'spec/anim.json'}]}),
            ('double apply refused', fill)]:
        try:
            S.apply_fill(after if name == 'double apply refused' else live, badfill)
            check(name, False, 'applied silently')
        except S.Refused as e:
            check(name, True, str(e))
    print('census rows', len(census))
    print('RESULT', 'PASS' if not fails else 'FAIL %s' % fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
