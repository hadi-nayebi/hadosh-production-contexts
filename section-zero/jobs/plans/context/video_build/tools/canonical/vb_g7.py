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


def norm_unit(line):
    """M3 2026-12-20: vb_validate relabels root sequence units (U01..U08) to story units (U1..U14);
    the a4cdc6b baseline still carries the old labels. Unit labels are attribution, not the error,
    so both sides compare with every unit label masked - a relabel alone never counts as 'added'."""
    line = re.sub(r'\bseq-unit U\d+(?: \([^)]*\))?', 'unit *', line)
    line = re.sub(r'\bunit U[\d?]+', 'unit *', line)
    line = re.sub(r'\b(?:seq-)?units\[U[\d?]+\]', 'units[*]', line)
    return line


def judge(cur, base, beat, assets=()):
    """(ok, info) - cur/base are ERROR lines from vb_validate / validate_compartments (current tree / baseline)."""
    nb, bb = attributed(cur, beat, assets), attributed(base, beat, assets)
    added = Counter(map(norm_unit, nb)) - Counter(map(norm_unit, bb))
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
        ('M3 relabel only (U06 -> U8) is not added -> PASS', base + ['ERROR   unit U8 beat B079.6.layers[0:None]: no src'], 'B079.6', (), True, ['ERROR   unit U06 beat B079.6.layers[0:None]: no src']),
        ('M3 path relabel units[U06] -> units[U8] is not added -> PASS', base + ["ERROR   root.units[U8].beats[B080.1].visual.nodes[n]: src 'x'"], 'B080.1', (), True, ["ERROR   root.units[U06].beats[B080.1].visual.nodes[n]: src 'x'"]),
        ('M3 relabelled line plus a NEW error -> FAIL', base + ['ERROR   unit U8 beat B079.6.layers[0:None]: no src', 'ERROR   unit U8 beat B079.6.layers[1:None]: no src'], 'B079.6', (), False, ['ERROR   unit U06 beat B079.6.layers[0:None]: no src']),
        ('M3 coverage line on the beat -> FAIL', base + ["ERROR   cov unit U5 beat B055.nodes/x: asset 'y' file missing z"], 'B055', (), False),
    ]
    ok = True
    for name, cur, beat, assets, want, *extra in cases:
        got, info = judge(cur, base + (extra[0] if extra else []), beat, assets)
        good = got == want
        print(f"{'ok' if good else 'FAIL'}: {name} | {info[:110]}"); ok &= good
    print('SELFTEST', 'PASS' if ok else 'FAIL', len(cases), 'cases')
    return 0 if ok else 1


if __name__ == '__main__':
    import sys
    sys.exit(selftest() if sys.argv[1:] == ['--selftest'] else (print(__doc__) or 2))
