# U4-C2-PREP-RERUN — C2 merge prepared on a copy of spec (live spec/ untouched)

Copy: `work/u4-c2-merge-prep/spec-c2/` (rebuilt from `unit4-build/spec/` every prep run,
never moved). Live `unit4-build/spec/` was read only; prep hashes it before/after (prep.log:
23 files, unchanged). Pre-rerun copy kept at `work/u4-c2-merge-prep/spec-c2.before-rerun/`
with `work/u4-c2-merge-prep/spec-c2.before-rerun.SHA256SUMS`.

## Reapply in one command

From PROJ `render-slot/cpulock --job U4-C2-PREP-RERUN -- nice -n 15 python3 work/u4-c2-merge-prep/prep_c2.py`
then the two dry runs below. Do NOT rerun prep after promoting: NE-1 `was` asserts then fail
by name (live spec already carries the fill), which is the guard working.

## What was applied to the copy, in order

Apply order (prep.log): NE-1 (24 entries) -> NE4 pulse (9 entries) -> NE4 speed declaration
(0 entries) -> redone C2 (97 entries).

- NE-1: `unit4-build/spec-rows-NE1-fill.json`, 24 entries, via
  `work/u4-kit-grid-axes/ne1_lib.apply_fill`. Axes object kept f1-1312, SIZE pulse peak f490,
  EARLIER/RECENT pulse peak f503, shrink exit f1299-1313. The 10 B023 EARLIER/RECENT rod
  objects are in `u4-hide-render.json` always_hidden and the `axes-kept-past-f93`
  intended-difference text is exact (exit f1299-1313, register f1324, gone from f1313).
- NE4 pulse: `unit4-build/spec-rows-NE4-pulse-fill.json`, 9 entries, via the same applier,
  after NE-1. B043 SIZE peak f1104, EARLIER/RECENT peak f1118; each NE4 tag channel carries
  every NE-1 key (census checks this; the NE4 value supersedes the NE-1 channel).
- NE4 speed: `unit4-build/spec-rows-NE4-speed-fill.json`, declaration only, entries 0.
  Prep refuses a non-empty entries list or a missing declaration by name, and census
  validates the declared existing glow in the copy: peak plateau f1139-1141 on the speed
  word, drawn member present at that frame. No spec write, no second pulse.
- Redone C2 rows: `unit4-build/spec-c2-fill.json`, 97 entries, via
  `work/u4-c2-rows/c2lib.apply`. 91 entries applied; 6 requirement entries are not spec
  writes (IMG, NE-4, NE-6, U4-G11-PATROL, PA-3, ROUNDTRIP; owners in prep.log, mostly
  U4-GEN-C2). The NE-4 requirement is now fulfilled by the NE4 pulse fill plus the speed
  declaration above. NE-4 in the redone fill: 49 entries (48 splice_keys, 1 requirement),
  glow pulse restored, cutter hold at f1298/f1299.
- INDEX counts recomputed by the merge_spec_u4.py formula: anim_channels 554 -> 550
  (live INDEX was stale against live anim.json), static 513, look 553.

## Census (prep.log)

Structural: every NE-1 (24) + NE4 pulse (9) + speed declaration (0 entries) + C2
(91 applied) fill entry present in the copy with the same value; 104 declared changed
paths vs live spec, no undeclared change.

Per-frame numpy census f1-1962 vs live spec (anim channels+static, look params, hide
objects): judged 2016 identities, unjudged 0, diff identities 89, diff identity-frames
36035, cutter C3 diff frames 0.

- C1 (f1-680): diff identities 20, sources NE-1 only.
- C2 (f681-1298): diff identities 89, sources C2, NE-1, NE-4.
- C3 (f1299-1962): diff identities 20, sources NE-1 only, all f1299-f1312 (shrink tail);
  no cutter leak.
- Glow C6 Bounce peaks f1059-1073 in copy: 3.000768 / 1.600148 / 0.356943 on both boat
  lines (houseboat and cutter), matching live peaks; deleting the pulse is a probe.

Known-bad probes 11/11 caught: dropped NE-1 channel, reverted runs, changed C2 value,
undeclared key, dropped always_hidden rod, NE4 pulse dropped, cutter leak into C3,
glow pulse deleted, C2 change in C1, speed declaration missing, speed fill with an entry.

## Diff vs spec-c2.before-rerun (prep.log)

Files differing: INDEX.json, anim.json, layout.json; changed paths 17. That is the
9 NE4 tag scale channels, plus live-spec drift since the first prep that the rebuild
inherits: 4 hide_viewport channels no longer in live anim.json, 3 layout parents, and
the INDEX anim_channels count. look.json is unchanged vs the pre-rerun copy: that copy
already carried the redone splice values, so the rerun's look result is identical; the
census above proves the current copy against live spec and the fills either way.

## Dry runs (builder's own, on the copy via dry/ mirror)

`kit/dryrun_build.py` needs dump/ beside the spec, so prep builds `dry/` mirroring
unit4-build (symlinks; `dry/spec` -> `spec-c2/`; spec-chunk-* not symlinked, dryrun
recreates them).
From PROJ `render-slot/cpulock --job U4-C2-PREP-RERUN -- nice -n 15 python3 kit/dryrun_build.py work/u4-c2-merge-prep/dry/spec --range 681-1298`
: PASS, no gaps (dryrun-681-1298.log; 3 rows skipped as not drawn in range).
From PROJ `render-slot/cpulock --job U4-C2-PREP-RERUN -- nice -n 15 python3 kit/dryrun_build.py work/u4-c2-merge-prep/dry/spec --range 1-680`
: PASS, no gaps (dryrun-1-680.log; 0 rows skipped), so the C1 re-draft can build from
the promoted spec.

Note: dryrun on `spec-c2/` directly refuses (no dump/ beside it); use `dry/spec` as above.

## Promote the copy to live spec/ (only after C1 delivery; coordinator/U4-GEN-C2)

Rewritten by U4-C2-PROMOTE-REDO (REV-U4-C2-MERGE-PREP must-fix, worker_build
rule 14): the old plain-cp step had no live backup, conditional
rerun-if-changed drift handling and dryrun-only verify. It was executed at
17:50 EST Dec 26 2026 by U4-GEN-C2; reviewer verified no wrong data (live
vs spec-c2 frame diff 0, identity diff only the 4 DECISIONS-APPLIED
bookkeeping paths in `promote-backup-2026-12-26-1750/identity-verify.log`,
unallowed 0). Do NOT re-promote and do not rerun prep on the promoted live
spec (NE-1 `was` asserts fail by name; that guard is working). The steps
below are the only promote route for a future prep of this copy.

1. Rerun prep UNCONDITIONALLY (never "if anything changed"), then both dry
   runs above; census and both dry runs must PASS. On census PASS prep
   writes `work/u4-c2-merge-prep/spec-c2.prep-state.json` with the prep-time
   SHA-256 of every live and copy file; a stale prep-state is deleted at
   prep start, so only a fresh PASS can authorise a promote.
2. Promote with the dated backup named for that promote's date-time (the
   1750 dir below now exists as the retroactive backup, so that exact
   command refuses today; a future promote uses its own date-time). From PROJ `render-slot/cpulock --job U4-GEN-C2 -- nice -n 15 python3 work/u4-c2-merge-prep/prep_c2.py --promote --backup work/u4-c2-merge-prep/promote-backup-2026-12-26-1750`
   `--promote` refuses by name, live untouched, when: `--backup` is missing
   or already exists or cannot be created; prep-state is missing/malformed;
   live spec or spec-c2 hashes drift from prep-time (rerun prep, step 1);
   non-JSON layers differ. It then creates the backup FIRST
   (`live-spec-before-promote/` + `spec-c2-promoted/` + `SHA256SUMS`,
   hash-verified against live/copy) before copying only the JSON layers
   into live (check_skeleton.py/consumers.py/TODO-FILL.tsv stay live-owned),
   and identity-verifies after: live JSON vs spec-c2 diff 0 paths, or it
   fails naming the paths and the backup to restore from. Plants (temp
   copies only): from PROJ `python3 work/u4-c2-merge-prep/promote_plants.py`
   prints promote plants 10/10 caught (promote-plants.log), including
   drifted live refused and missing backup refused.
3. Identity verify again explicitly (0 paths expected right after promote;
   named `--allow file:path` only for bookkeeping edited after promote):
   from PROJ `python3 work/u4-c2-merge-prep/prep_c2.py --verify-only`
4. Dry runs on live spec, from PROJ `render-slot/cpulock --job U4-GEN-C2 -- nice -n 15 python3 kit/dryrun_build.py unit4-build/spec --range 681-1298`
   and the same with `--range 1-680`; both PASS before the C2 Blender build
   / C1 re-draft. Dry runs never replace the identity verify: a
   stale-but-buildable spec passes a dry run.
5. Disposition bookkeeping prep does not do (merge owner): DECISIONS-APPLIED
   NE-1 and TODO-FILL.tsv updates at promote time (photo capture rows are
   filled by this merge; roundtrip rows stay for U4-GEN-C2). Any such edit
   after promote makes `--verify-only` name those paths; allow each by its
   exact `file:path` name, never a blanket allowance.

Retroactive artifacts for the 17:50 promote (created after it, so
`live-spec/` there is post-promote and the pre-promote live spec is not
recoverable from it): `work/u4-c2-merge-prep/promote-backup-2026-12-26-1750/`
with `live-spec/`, `spec-c2/`, `SHA256SUMS`, `identity-verify.log`, `NOTE.md`.

## Named limits

- No Blender run: dry run is plain-Python builder layers only; picture/compare proof is
  U4-GEN-C2. Per-frame census judges spec values, not rendered pixels; structural files
  outside anim/look/hide are judged by the declared-path census, not per frame.
- Requirement entries (6) are obligations for their owners, not applied here; the NE-4
  requirement's axis pulses are applied/declared above, the rest stay with U4-GEN-C2.
- Speed acknowledgment strength/timing is Hadi's call in the C2 chunk watch (existing
  glow, no added pulse), per the speed fill declaration.
