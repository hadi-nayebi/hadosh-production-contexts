# REV-U4-PHOTO-C2 — verdict: shortcut

Rerun (cpulock --job REV-U4-PHOTO-C2): proof.py rc0, log identical to
proof.log; pixel_check --selftest rc0. No Blender, live spec untouched
(spec sha in proof.log matches rerun).

## Covered, right
- Capture f697 derived on GEN C2 dump (blade coverage 0.0 f696-697,
  0.0556 f698, 1.0 f701), identical on v3; print f708-791, Flash
  f696-707, B040 f692-701. Retime -9 at f697 verified independently
  from Picture-04-GEN-c02-retimed.retime.json pauses [[119,-9],
  [1290,-3]] (proof.py itself only prints 697-9 arithmetic).
- Stale U5 exposure refused by name for current C1/C2/retimed blends;
  manifest mutants (capture 698/bool, final res in draft) refused.
- Re-expose script is a faithful port of the U5 script (diff: dump
  prefix + spec capture refusal + manifest.json name + job field);
  dump-sha binding and derived-capture refusal present.
- Draft order expose/apply on 1962 basis before retime is correct:
  manifest binds blend sha + capture 697.
- Known-bads in proof.py all refused by name. Census
  (rev-census.log): 1 live photo-apply record, 0 keys outside
  RECORD_KEYS; unseen plants kind 'Draft' and capture '697' refused.

## MUST-FIX (c: feeds the whole-unit build wrong/unproven steps)
1. Step 7 final apply cannot work as written. kit/photo_apply.py
   validate_manifest binds manifest blend_sha256 to the blend being
   applied to (blend_before). After draft apply the blend sha is
   blend_sha256_after, and a retimed/final/rebuilt blend differs
   again, so "repeat apply --kind final on the final blend (same
   manifest)" refuses stale. Prep must specify keeping a pristine
   pre-apply copy for the final apply, or re-exposing from the final
   blend. Same chain gap for draft: check_record on the retimed
   draft blend fails (after-sha mismatch); step 6's retime-src-sha
   chain and the retimed pixel repeat are prose/optional ("if"),
   not a recorded mandatory check.
2. Pixel proof is uncalibrated. pixel_check.py passes only if
   mad_vs_exposure*2 < mad_vs_old. Reviewer probe: a correct print
   (exposure blurred + darkened 0.75, as print shading/DOF/draft
   noise do) vs a similar old picture (same scene shifted 12px,
   0.92 brightness — the packed v3 picture is the same workshop)
   gives mad 37.119 vs 43.895 = FAIL. The selftest known-bad is
   degenerate (old = exposure itself, equal MADs 57.802). No
   calibration on a real applied-print still (Unit 3 C5), no
   brightness-invariant measure, and no script deriving the quad
   corners/orientation from the dump (step 5 prose). As written the
   whole-unit builder can get FAIL on a correct print or invent the
   quad. Calibrate on a real print still or use a shading-invariant
   comparison, with quad derivation scripted and orientation proven.
3. Steps 3 and 5 are not exact: old-packed extraction and the
   hash-existence check (the named hole's closure) have no script
   or command. "Exact application steps" was the deliverable; the
   builder must not invent the hole-closing check. Provide both as
   runnable commands/scripts with known-bads (absent manifest/image
   refused).

## Archive
- kit photo_apply check_record passes absent manifest/image files
  (builder-named hole), and also garbage blend_sha256_before /
  already_applied 'yes' / any job value (reviewer plants,
  rev-census.log). Severity: moderate, not must-fix for this prep —
  a real apply requires the files and binds blend_sha256_after, so
  the hole bites only if exposure files are deleted after apply or
  a record is forged; step 5 hash check (made executable per
  must-fix 3) closes it procedurally. Kit fix between units needs
  a named owner job (Ravi). Disposition: lesson in worker_build.
- proof.py retime numbers are arithmetic prints, not derived from
  the retime record; values verified correct by reviewer. Archive.
