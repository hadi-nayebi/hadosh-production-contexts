# KIT-TMP-HYGIENE — test-only /tmp scratch leaks (2026-12-26)

Known-bad first: from PROJ, `python3 kit/test_arrow_layer.py` under a private
TMPDIR left **71 leaked dirs** (before-arrow.log; 149/149 PASS).

## What changed (pre-edit copies in pre/, edit script edit.py)

- `kit/audio.py` selftest, `kit/film_frame.py` __main__, `kit/selftest_loudness.py`,
  `unit3-build/check_photo_reexpose.py` selftest, `draft/pin_compare.py` main:
  `mkdtemp` → `with tempfile.TemporaryDirectory(...)`. Stripped-line diff vs pre
  copies is exactly that one line per file (rest is re-indent). pin_compare's
  `die()` sys.exit inside the with still cleans.
- `kit/test_arrow_layer.py`: `write(fx, root, ...)` takes the caller's
  TemporaryDirectory; `plan_of`/`plan_fill_at`/`plan_in_unit`/`plan_written`
  own it. All write() callers enumerated (grep clean after).
- `kit/selftest_builder_verify.py`: `spec_copy` dirs (under work/ by design)
  registered in `_SCRATCH`, removed by atexit — success, FAIL exit, exception.
- `check_skeleton.py` (all 8 identical copies, md5 still one value): the three
  pins-file known-bad blocks unlink + restore PINS_FILE in `finally`.

Report-tier only; nothing in front of Blender/draft. No chunk manifest or
compare pin binds any edited file (checked draft/u3/c01–c04 manifest+compare
and unit pin: no hits), so no redraw/re-pin.

## Proof

From PROJ under cpulock: `python3 work/kit-tmp-hygiene/proof.py` →
**PROOF ALL PASS 17/17** (proof.log). Each site under a private TMPDIR leaves
it empty: success paths (arrow 149/149, film_frame, loudness, audio selftest,
photo-reexpose selftest, builder-verify) and planted-error paths (raise inside
the scratch scope for film_frame/loudness/audio/photo/check_skeleton;
pin_compare die() rc4 on wrong-job proof; builder-verify mutate raising).
builder-verify work/ leak set did not grow in either run.

## Named limits

- check_skeleton live run rc=1 is pre-existing (photo.json not in INDEX order;
  leaders more_items emptied by story-order removal breaks a mutant with
  IndexError). Pre-edit copy in an identical spec copy fails identically
  (proof cases check-skeleton-live/-preedit, both TMPDIR-empty). Owner:
  U3-CHECK-SKELETON-LIVE.
- 841 pre-existing `work/builder-verify-*` dirs from before this fix remain;
  not deleted (only own files cleaned). New runs add none.
- atexit/TemporaryDirectory cannot clean after SIGKILL; accepted for test scratch.
- Other mkdtemp sites outside the brief (selftest_checks, dryrun/preflight
  scratch, film_gate fg-pyc/fg-gate, selftest_draft, probes) untouched.
