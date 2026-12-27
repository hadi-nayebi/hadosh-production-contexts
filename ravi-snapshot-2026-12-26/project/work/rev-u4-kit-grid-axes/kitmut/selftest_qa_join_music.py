"""Self-test for kit.qa.join_music depth criterion (KIT-QA-JOIN-MUSIC-DEPTH, Dec 26 2026).

Known-bad first: the published faded Units 1-2 join passed the old duration-only
rule (1.0 s below -55 dB under voice, like the locked Cut 16 1->2 join) while
sitting below -65 dB for 0.5 s at 100 ms resolution. Live joins are judged in
work/kit-qa-join-music-depth/probe.py (8 cases: 5 pass, 3 fail); this test pins
the criterion boundaries and hostile shapes on synthetic beds. Plain Python.

Run from PROJ: python3 kit/selftest_qa_join_music.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import qa as Q  # noqa: E402
from known_bad_shapes import assert_all_fail  # noqa: E402

SR = 1000
FAILS = []
N = [0]


def ok(cond, what, info=''):
    N[0] += 1
    print(('PASS ' if cond else 'FAIL ') + what, info)
    if not cond:
        FAILS.append(what)


def bed_with(db, spans):
    """8 s mono bed at -45 dB with (start_s, end_s, db) spans replaced. Constant
    amplitude, so RMS dBFS of a block is exactly its span dB."""
    b = np.full(8 * SR, 10 ** (-45 / 20))
    for a, z, d in spans:
        b[int(a * SR):int(z * SR)] = 10 ** (d / 20)
    return b


VOICE = np.full(8 * SR, 10 ** (-40 / 20))
SILENT = np.zeros(8 * SR)


def verdict(bed, voice=VOICE, **kw):
    return Q.join_music(bed, voice, SR, 4.0, **kw)


# reference + duration rule (unchanged)
ok(verdict(bed_with(-45, []))[1] == 'pass', 'reference loud bed passes')
ok(verdict(bed_with(-45, [(3.5, 4.5, -60)]))[1] == 'pass', 'duration boundary 1.0 s below -55 under voice passes')
ok(verdict(bed_with(-45, [(3.5, 5.0, -60)]))[1] == 'fail', 'duration 1.5 s below -55 under voice fails')
ok(verdict(bed_with(-45, [(3.0, 5.0, -60)]), SILENT)[1] == 'pass',
   'duration rule stays voice-gated: 2.0 s at -60 dB, voice silent, passes')

# depth criterion: near-silence below -65 dB at 100 ms, more than 0.4 s contiguous, not voice-gated
ok(verdict(bed_with(-45, [(3.6, 4.0, -70)]), SILENT)[1] == 'pass',
   'depth boundary 0.4 s below -65 passes (Cut 16 4->5 natural gap shape)')
r = verdict(bed_with(-45, [(3.5, 4.0, -70)]), SILENT)
ok(r[1] == 'fail' and '0.5 s below -65 dB near-silence' in r[2],
   'depth 0.5 s below -65 fails with voice silent (published faded shape)', r[2])
ok(verdict(bed_with(-45, [(3.5, 4.5, -65)]), SILENT)[1] == 'pass',
   'depth level boundary exactly -65 dB is not below -65')
ok(verdict(bed_with(-45, [(3.5, 4.0, -66)]), SILENT)[1] == 'fail', 'depth -66 dB for 0.5 s fails')
ok(verdict(bed_with(-45, [(3.4, 3.7, -70), (3.8, 4.1, -70)]), SILENT)[1] == 'pass',
   'depth runs are contiguous: 0.3 s + loud block + 0.3 s passes')
ok(verdict(np.stack([bed_with(-45, [(3.5, 4.0, -70)])] * 2, 1), SILENT)[1] == 'fail',
   'stereo bed judged the same as mono')

# hostile shapes: fail by name, never pass vacuously, never raise
good = bed_with(-45, [])
nan_bed = good.copy(); nan_bed[4000] = np.nan
inf_voice = VOICE.copy(); inf_voice[4000] = np.inf
hostile = [
    ('NaN bed sample', (nan_bed, VOICE, SR, 4.0), {}),
    ('inf voice sample', (good, inf_voice, SR, 4.0), {}),
    ('empty bed', (np.zeros(0), VOICE, SR, 4.0), {}),
    ('None bed', (None, VOICE, SR, 4.0), {}),
    ('string bed', ('loud', VOICE, SR, 4.0), {}),
    ('int16 bed', ((good * 32767).astype(np.int16), VOICE, SR, 4.0), {}),
    ('bool bed', (np.ones(8 * SR, bool), VOICE, SR, 4.0), {}),
    ('3-channel bed', (np.stack([good] * 3, 1), VOICE, SR, 4.0), {}),
    ('3-d bed', (good.reshape(8, SR, 1), VOICE, SR, 4.0), {}),
    ('bed shorter than window', (good[:6000], VOICE, SR, 4.0), {}),
    ('voice shorter than window', (good, VOICE[:6000], SR, 4.0), {}),
    ('sr zero', (good, VOICE, 0, 4.0), {}),
    ('sr bool', (good, VOICE, True, 4.0), {}),
    ('sr NaN', (good, VOICE, float('nan'), 4.0), {}),
    ('join NaN', (good, VOICE, SR, float('nan')), {}),
    ('join before window fits', (good, VOICE, SR, 2.0), {}),
    ('join past end', (good, VOICE, SR, 20.0), {}),
    ('window zero', (good, VOICE, SR, 4.0), {'window_s': 0}),
    ('depth_step zero', (good, VOICE, SR, 4.0), {'depth_step_s': 0}),
    ('depth_db inf', (good, VOICE, SR, 4.0), {'depth_db': float('inf')}),
    ('max_depth negative', (good, VOICE, SR, 4.0), {'max_depth_s': -1}),
]
for name, args, kw in hostile:
    r = Q.join_music(*args, **kw)
    ok(r[1] == 'fail' and 'refused' in r[2], 'hostile %s fails by name' % name, r[2])

# known-bad catalogue over the declared input record
def check_record(rec):
    if not isinstance(rec, dict) or set(rec) != {'bed', 'voice', 'sr', 'join_s', 'window_s'}:
        return False
    if not isinstance(rec['bed'], list) or not isinstance(rec['voice'], list):
        return False
    return Q.join_music(rec['bed'], rec['voice'], rec['sr'], rec['join_s'],
                        window_s=rec['window_s'])[1] == 'pass'


base = {'bed': [10 ** (-45 / 20)] * 100, 'voice': [10 ** (-40 / 20)] * 100,
        'sr': 100, 'join_s': 0.5, 'window_s': 0.5}
# One sample made louder (+0.5) cannot create the near-silence this floor check
# judges; clicks are the clicks check's scope. Every other mutant must fail.
allow_surviving = {('proof_not_content_bound', '%s.%d data mutated, proof untouched' % (k, i)):
                   'one louder sample cannot create near-silence; floor check, clicks out of scope'
                   for k in ('bed', 'voice') for i in range(100)}
allow_surviving.update({('tolerance_perturbation', '%s value x(1+%s)' % (k, f)):
                        'join/window perturbed inside a constant bed: same levels judged'
                        for k in ('join_s', 'window_s') for f in ('0.0005', '0.004')})
allow_surviving.update({('wrong_container', '<root> entry 0 duplicated %r -> %r' % (a, b)):
                        'constant loud bed/voice swapped: caller mislabelling is not detectable from levels'
                        for a, b in (('bed', 'voice'), ('voice', 'bed'))})
allow_surviving.update({('tolerance_perturbation', '%s.%d value x(1+%s)' % (k, i, f)):
                        'one sample perturbed louder cannot create near-silence; floor check'
                        for k in ('bed', 'voice') for i in range(100) for f in ('0.0005', '0.004')})
try:
    rep = assert_all_fail(check_record, base, allow_surviving=allow_surviving,
                          # no declared-evidence field, no name-keyed entries, and bed+voice
                          # are both judged with no paired declaration to fall back on
                          # also: no named identities to swap, no span/timestamp/matrix
                          # fields in the input record
                          allow_not_applicable=('declared_evidence_skipped', 'duplicate_keep_last',
                                                'one_side_only', 'identity_swap_count_preserving',
                                                'boundary_and_span', 'timestamp_value',
                                                'matrix_improper', 'extent_vs_origin'))
    ok(True, 'known-bad catalogue: every mutant fails', str(rep)[:200])
except AssertionError as e:
    ok(False, 'known-bad catalogue: every mutant fails', str(e)[:1500])

print('%d checks, %d failed' % (N[0], len(FAILS)))
sys.exit(1 if FAILS else 0)
