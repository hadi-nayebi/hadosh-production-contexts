"""U6 C1 story-order check on GEN dump: house/leaders/sign absent in C1,
declared removed objects undrawn in GEN, first-drawn census. Exit 1 on
violation, 2 on malformed input refused by name.

Removed declarations are read in the consumer vocabulary compare_u6.py
routes (exact kind match): 'removed_v6', 'must_not_draw_gen' and the
combined 'removed_v6/must_not_draw_gen' (the spelling Unit 6 actually
declares; missing it reported "removed declarations found 2" and judged
nothing, REV-U6-GEN-C1 must-fix 6). A removed object drawn in GEN on any
frame inside its span_gen (drawn = presence AND world scale > 1e-3, as
compare_u6) FAILs by name; absent from the GEN keys is undrawn.

Usage: python3 work/u6-gen-c1/story_check.py [--dump-prefix PREFIX]
       [--diff intended-differences.json]   (defaults: C1 GEN dump + spec)
"""
import argparse
import json
import sys

import numpy as np

REMOVED_KINDS = ('removed_v6', 'must_not_draw_gen', 'removed_v6/must_not_draw_gen')
KNOWN_KINDS = REMOVED_KINDS + ('intended', 'gen_only')


def load_entries(path):
    diff = json.load(open(path))
    entries = diff.get('entries') if isinstance(diff, dict) else diff
    if not isinstance(entries, list):
        raise ValueError('intended-differences entries not a list: %s' % path)
    for e in entries:
        if not isinstance(e, dict) or not isinstance(e.get('object'), str) \
                or not (isinstance(e.get('span_gen'), list) and len(e['span_gen']) == 2
                        and all(isinstance(x, int) and not isinstance(x, bool)
                                for x in e['span_gen'])
                        and e['span_gen'][0] <= e['span_gen'][1]):
            raise ValueError('intended-differences entry malformed: %r' % (e,))
        if e.get('kind') not in KNOWN_KINDS:
            raise ValueError('intended-differences kind not in vocabulary '
                             '(exact match, no substring): %r' % (e,))
    return entries


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump-prefix', default='unit6-build/dump-gen/gen')
    ap.add_argument('--diff', default='unit6-build/spec/intended-differences.json')
    a = ap.parse_args(argv)
    try:
        hdr = json.load(open(a.dump_prefix + '.json'))
        keys = hdr['keys']
        f0, f1 = hdr['frames']
        if not keys or len(set(keys)) != len(keys):
            raise ValueError('dump keys empty/duplicate: %s' % a.dump_prefix)
        nf, n = f1 - f0 + 1, len(keys)
        mw = np.fromfile(a.dump_prefix + '.mw.f32', np.float32)
        pres = np.fromfile(a.dump_prefix + '.pres.u8', np.uint8)
        if mw.size != nf * n * 12 or pres.size != nf * n:
            raise ValueError('dump array sizes disagree with header: %s' % a.dump_prefix)
        mw = mw.reshape(nf, n, 3, 4)
        pres = pres.reshape(nf, n)
        entries = load_entries(a.diff)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print('STORY FAIL input-malformed:', exc)
        return 2
    scale = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
    drawn = (pres == 1) & (scale > 1e-3)
    pos = {k: i for i, k in enumerate(keys)}
    fails = []

    def check_absent(pred, label):
        hits = [(keys[i], int(np.argmax(drawn[:, i])) + f0) for i in range(n)
                if pred(keys[i]) and drawn[:, i].any()]
        print(label, 'drawn-in-C1', hits)
        if hits:
            fails.append((label, hits))

    check_absent(lambda k: k.lower().startswith('house') and 'houseboat' not in k.lower(),
                 'house (word at GEN ~1927, MF3)')
    check_absent(lambda k: 'leader' in k.lower(), 'leaders (MF4 removed)')
    check_absent(lambda k: 'LANGUAGE MODELS' in k or 'Models |' in k,
                 'workshop sign (MF16 computer space)')

    removed = [e for e in entries if e['kind'] in REMOVED_KINDS]
    print('removed declarations found', len(removed))
    in_gen, violations = 0, []
    for e in removed:
        lo, hi = max(e['span_gen'][0], f0), min(e['span_gen'][1], f1)
        if lo > hi:
            continue
        for name in (e['object'], e['object'] + '#2'):
            i = pos.get(name)
            if i is None:
                continue
            in_gen += 1
            bad = np.nonzero(drawn[lo - f0:hi - f0 + 1, i])[0]
            if len(bad):
                violations.append((name, e['kind'], int(len(bad)),
                                   int(lo + bad[0]), int(lo + bad[-1])))
    print('removed objects present in GEN keys (span overlapping dump)', in_gen)
    print('removed drawn violations', violations)
    if violations:
        fails.append(('removed drawn in GEN', violations))

    drawn_keys = [keys[i] for i in range(n) if drawn[:, i].any()]
    print('source_count', n, 'judged_count', n, 'named_unjudged_count', 0)
    print('keys', n, 'frames', f0, f1, 'drawn-in-C1 keys', len(drawn_keys))
    print('drawn per frame min/max', int(drawn.sum(axis=1).min()), int(drawn.sum(axis=1).max()))
    busy = int(np.argmax(drawn.sum(axis=1))) + f0
    print('busiest frame', busy, int(drawn[busy - f0].sum()))
    print('STORY', 'FAIL ' + str(fails) if fails else 'PASS')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
