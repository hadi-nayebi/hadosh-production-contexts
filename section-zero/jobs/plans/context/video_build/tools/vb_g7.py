#!/usr/bin/env python3
"""G7 judge for vb_gate (M2, job-timing trial 2026-12-20).

Old rule: PASS only if no new ERROR line for the beat AND staging-wide total ERRORs <= baseline
a4cdc6b (576). The staging-wide total is 782 now, so G7 failed EVERY beat (B055 had 0 beat errors,
B079.5 the same) - a gate that fails everything checks nothing.

New rule: G7 judges only errors this beat ADDS. An ERROR line is attributed to the beat when it
names the beat ('beat B055', 'beat B086.2.audio', 'beats[B055]') or names an asset the beat uses
('asset <id>'). FAIL iff the beat's attributed lines, counted as a multiset, exceed the same
lines in the baseline (so a beat that worsens a known error by adding a duplicate also fails).
The staging-wide total is reported for information only and never decides a beat.

  python3 vb_g7.py --selftest   planted cases both ways
"""
import re
from collections import Counter


def beat_token(beat):
    b = re.escape(beat)
    # 'beat B086.2' must not match 'beat B086.20' or 'beat B086.2.1'; '.audio' / '.visual' suffixes allowed
    return re.compile(r'(?:\bbeat ' + b + r'|beats\[' + b + r'\])(?![\w]|\.\d)')


def attributed(lines, beat, assets=()):
    tok = beat_token(beat)
    aset = [re.compile(r'\basset ' + re.escape(a) + r'(?![\w.-])') for a in sorted(set(assets or ()))]
    return [l for l in lines if tok.search(l) or any(p.search(l) for p in aset)]


def judge(cur, base, beat, assets=()):
    """(ok, info) - cur/base are ERROR lines from validate_compartments (current tree / baseline)."""
    nb, bb = attributed(cur, beat, assets), attributed(base, beat, assets)
    added = Counter(nb) - Counter(bb)
    new = sorted(added.elements())
    info = (f'beat-attributed errors now={len(nb)} baseline={len(bb)} added={len(new)} '
            f'{[x[:120] for x in new[:3]]} (staging total now={len(cur)} baseline={len(base)}, info only)')
    return not new, info


def selftest():
    base = ['ERROR   unit U05 beat B055.visual: no src',
            'ERROR   asset ravi-b026: dur_s 6.2 but file is 5.8 s',
            'ERROR   unit U06 beat B079.5layers[0:None]: no src']
    noise = [f'ERROR   unit U07 beat B07{i % 9}layers[0:None]: role None' for i in range(300)]
    cases = [
        ('beat unchanged, staging total far above baseline -> PASS (old rule failed this)', base + noise, 'B055', (), True),
        ('beat adds an ERROR -> FAIL', base + noise + ['ERROR   unit U05 beat B055.camera.keys[0]: no "at"'], 'B055', (), False),
        ('beats[B055] path form attributed -> FAIL', base + ["ERROR   root.units[U05].beats[B055].visual.pulses[0]: src 'x' missing"], 'B055', (), False),
        ('duplicate of a baseline error added -> FAIL', base + ['ERROR   unit U05 beat B055.visual: no src'], 'B055', (), False),
        ('beat B055 not matched by B055.1 error -> PASS', base + ['ERROR   unit U05 beat B055.1.visual: no src'], 'B055', (), True),
        ('beat B086.2.audio attributed to B086.2 -> FAIL', base + ['ERROR   unit U06 beat B086.2.audio: missing take'], 'B086.2', (), False),
        ('asset the beat uses gains an error -> FAIL', base + ['ERROR   asset u05-wire-yacht-sloop: sha256 mismatch'], 'B055', ('u05-wire-yacht-sloop',), False),
        ('asset error on an asset the beat does not use -> PASS', base + ['ERROR   asset u05-wire-yacht-sloop: sha256 mismatch'], 'B051', ('u05-cluster',), True),
        ('beat fixed a baseline error -> PASS', base[1:] + noise, 'B055', (), True),
    ]
    ok = True
    for name, cur, beat, assets, want in cases:
        got, info = judge(cur, base, beat, assets)
        good = got == want
        print(f"{'ok' if good else 'FAIL'}: {name} | {info[:110]}"); ok &= good
    print('SELFTEST', 'PASS' if ok else 'FAIL', len(cases), 'cases')
    return 0 if ok else 1


if __name__ == '__main__':
    import sys
    sys.exit(selftest() if sys.argv[1:] == ['--selftest'] else (print(__doc__) or 2))
