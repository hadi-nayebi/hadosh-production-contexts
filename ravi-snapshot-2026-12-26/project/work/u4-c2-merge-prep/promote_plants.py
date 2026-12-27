"""Plants for prep_c2 --promote (REV-U4-C2-MERGE-PREP must-fix, rule 14).
Temp copies only; live unit4-build/spec is never touched.
From PROJ `python3 work/u4-c2-merge-prep/promote_plants.py`
"""
import json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prep_c2


def tree(root, files):
    os.makedirs(root)
    for fn, data in files.items():
        p = os.path.join(root, fn)
        if fn.endswith('.json'):
            json.dump(data, open(p, 'w'))
        else:
            open(p, 'w').write(data)


def fixture(base):
    live, copy_root = os.path.join(base, 'live'), os.path.join(base, 'copy')
    tree(live, {'a.json': {'x': 1}, 'b.json': {'y': [1, 2]}, 'notes.tsv': 'same\n'})
    tree(copy_root, {'a.json': {'x': 2}, 'b.json': {'y': [1, 2]}, 'notes.tsv': 'same\n'})
    state = os.path.join(base, 'prep-state.json')
    json.dump({'live_sha256': prep_c2.sha_tree(live),
               'copy_sha256': prep_c2.sha_tree(copy_root)}, open(state, 'w'))
    return live, copy_root, state


def main():
    results = []

    def plant(name, fn, needle=None):
        base = tempfile.mkdtemp(prefix='promote-plant-')
        try:
            live, copy_root, state = fixture(base)
            before = prep_c2.sha_tree(live)
            try:
                out = fn(base, live, copy_root, state)
            except prep_c2.PromoteRefused as exc:
                ok = needle is not None and needle in str(exc) \
                    and prep_c2.sha_tree(live) == before
                results.append((name, ok, str(exc)))
                return
            ok = needle is None and out
            results.append((name, ok, 'promoted' if out else 'no result'))
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def good(base, live, copy_root, state):
        backup = os.path.join(base, 'promote-backup-2026-12-26-1750')
        stats = prep_c2.promote(live, copy_root, backup, state)
        assert stats['identity_diff_paths'] == 0, stats
        assert stats['json_copied'] == 2, stats
        assert json.load(open(os.path.join(live, 'a.json'))) == {'x': 2}
        assert open(os.path.join(live, 'notes.tsv')).read() == 'same\n'
        sums = open(os.path.join(backup, 'SHA256SUMS')).read().strip().splitlines()
        assert len(sums) == stats['backup_files'] == 6, sums
        assert json.load(open(os.path.join(
            backup, 'live-spec-before-promote', 'a.json'))) == {'x': 1}
        named, problems = prep_c2.verify_identity(live, copy_root)
        assert named == [] and problems == [], (named, problems)
        print('good promote: JSON layers copied 2, identity diff paths 0, '
              'backup SHA256SUMS files 6')
        return True

    def drifted_live(base, live, copy_root, state):
        json.dump({'x': 99}, open(os.path.join(live, 'a.json'), 'w'))
        # fixture 'before' was taken pre-drift, so judge refusal + no copy:
        try:
            prep_c2.promote(live, copy_root, os.path.join(base, 'bk'), state)
        except prep_c2.PromoteRefused as exc:
            assert 'live spec drift since prep in a.json' in str(exc), exc
            assert json.load(open(os.path.join(live, 'a.json'))) == {'x': 99}
            assert not os.path.exists(os.path.join(base, 'bk'))
            print('drifted live refused by name: a.json, live value kept 99')
            return True
        return False

    plant('good promote (backup+identity)', good)
    plant('drifted live refused', drifted_live)
    plant('missing backup refused',
          lambda b, l, c, s: prep_c2.promote(l, c, None, s), 'backup missing')
    plant('backup already exists refused',
          lambda b, l, c, s: (os.makedirs(os.path.join(b, 'bk')),
                               prep_c2.promote(l, c, os.path.join(b, 'bk'), s))[1],
          'backup dir already exists')
    plant('missing prep-state refused',
          lambda b, l, c, s: prep_c2.promote(l, c, os.path.join(b, 'bk'),
                                             os.path.join(b, 'nope.json')),
          'prep-state missing')
    def malformed(b, l, c, s):
        open(s, 'w').write('{not json')
        return prep_c2.promote(l, c, os.path.join(b, 'bk'), s)
    plant('malformed prep-state refused', malformed, 'prep-state malformed')
    def copy_drift(b, l, c, s):
        json.dump({'x': 7}, open(os.path.join(c, 'a.json'), 'w'))
        return prep_c2.promote(l, c, os.path.join(b, 'bk'), s)
    # copy drift: live must stay untouched (plant harness checks that)
    plant('drifted copy refused', copy_drift, 'spec-c2 copy drift since prep in a.json')
    def backup_parent_file(b, l, c, s):
        open(os.path.join(b, 'afile'), 'w').write('x')
        return prep_c2.promote(l, c, os.path.join(b, 'afile', 'bk'), s)
    plant('backup creation failure refused', backup_parent_file,
          'backup creation failed')
    plant('live equals copy refused',
          lambda b, l, c, s: prep_c2.promote(l, l, os.path.join(b, 'bk'), s),
          'same dir')
    # verify-only bookkeeping allow: exact named path passes, stale allow fails
    base = tempfile.mkdtemp(prefix='promote-plant-')
    try:
        live, copy_root, state = fixture(base)
        named, problems = prep_c2.verify_identity(
            live, copy_root, allow=['a.json:x'])
        assert named == ['a.json:x'] and problems == [], (named, problems)
        named, problems = prep_c2.verify_identity(
            live, copy_root, allow=['a.json:x', 'b.json:y'])
        assert any('stale allow' in p for p in problems), problems
        named, problems = prep_c2.verify_identity(live, copy_root)
        assert problems and 'a.json:x' in problems[0], problems
        results.append(('verify-only named bookkeeping allow', True,
                        'a.json:x allowed, stale b.json:y refused'))
        print('verify-only: allowed bookkeeping paths 1, stale allow refused')
    finally:
        shutil.rmtree(base, ignore_errors=True)

    for name, ok, detail in results:
        print('plant %-38s %s (%s)' % (name, 'CAUGHT' if ok else 'MISSED', detail))
    bad = [n for n, ok, _ in results if not ok]
    print('promote plants %d/%d caught' % (len(results) - len(bad), len(results)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
