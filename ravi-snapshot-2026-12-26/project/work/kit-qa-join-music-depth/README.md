# KIT-QA-JOIN-MUSIC-DEPTH

`kit/qa.join_music` judged a join only by duration: bed below -55 dB for more
than 1.0 s under voice. The published faded Units 1-2 join passed it exactly
like the locked Cut 16 join, so a music fade to near-silence at a join was
invisible to the check.

## Known-bad first

From PROJ `bash work/kit-qa-join-music-depth/run-probe.sh`
before the change (`probe-before.log`): cases 8, ok 7, wrong 1. The wrong case
is `published_faded_2_3`: verdict pass, evidence min bed -70.4 dB and 1.0 s
below -55 dB under voice, while its longest run below -65 dB at 100 ms
resolution is 0.5 s. The locked join never reaches -65 dB (longest run 0.0 s,
min -60.4 dB at 100 ms).

## Fix

`kit/qa.py` `join_music` gains a depth criterion, not voice-gated: FAIL when
the bed stays below -65 dB for more than 0.4 s contiguous at 100 ms
resolution. The bound is measured, not the example in the task: Cut 16 4->5,
which must pass, has a natural score gap of 0.4 s below -65 dB, and the faded
join that must fail sits at 0.5 s. A relative drop below the window median was
measured and rejected: the must-pass 4->5 gap drops further below its median
than the faded join drops below its own, so only depth plus duration separates
them. Malformed input now fails by name (non-finite samples, empty or
non-float bed/voice, non-integral sample rate, window outside the arrays)
instead of passing vacuously or wrapping negative slices. The duration rule
and its voice gate are unchanged. No delivery refusal wiring was added; this
is a QA check beside the draft, as the job boundary states.

## Proof

Same probe after the change (`probe-after.log`, re-run diff-empty in
`probe-rerun.log`): cases 8, ok 8, wrong 0. Pass: locked Cut 16 1->2,
delivered 2->3, Cut 16 2->3, 3->4 and 4->5. Fail: published faded 2->3,
Cut 15 1->2 and the Cut 16 5->6 dip.

From PROJ `python3 kit/selftest_qa_join_music.py` (`test.log`): 32 checks,
0 failed. It pins the depth boundary (0.4 s passes, 0.5 s fails with voice
silent, exactly -65 dB is not below), the unchanged duration boundary, hostile
shapes failing by name, and the known-bad catalogue over the input record.
Catalogue triage: one louder sample cannot create near-silence (floor check;
clicks are another check's scope); no declared-evidence, name-keyed, paired,
identity, span, timestamp, matrix or extent field exists in the input record.

From PROJ `bash work/kit-qa-join-music-depth/run-census.sh`
(`census.log`): sites 13, definition 1, test 1, caller 11 in the targeted
roots named in the script; the clean-music rollout joins 3-4, 4-5 and 5-6 all
pass with 0.0 s near-silence. The new test is registered in `kit/ci.py` and
`kit/CI-TIERS.md`; `kit/test_ci_tiers.py` passes (`test-ci-tiers.log`).

## Named limits

- The depth bound separates the measured must-pass gap (0.4 s) from the
  measured faded join (0.5 s) by one 100 ms block. A future natural score gap
  longer than that inside a join window would fail this check; that is the
  intended alarm (music absent at a join), and the evidence line names the
  depth run so a reviewer can tell a score gap from a fade by its position.
- Depth blocks align to the join window start, so a fade straddling block
  boundaries can read one block shorter than its true length. The measured
  faded join still reads 0.5 s under this alignment.
- The call-site census covers the targeted roots in `census.py`, not a
  whole-tree walk (snapshots and backups excluded by design).
- Non-finite samples are judged inside the join window only; samples outside
  the window are another check's scope.
