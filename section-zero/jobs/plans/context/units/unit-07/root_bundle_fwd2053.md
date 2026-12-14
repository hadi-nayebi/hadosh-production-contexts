# Root bundle tree-check + fwd2043 postgrep — fwd2053-1213 (2026-12-13 20:53 EST, r-405 dl21:10)

## s131 next-wake recheck: HELD
GH1 sz-jobs head 428d590a18a8ecee85c537e3e1e51d790ea5c0ad (exec2051 commit).
fwd2043-1213 token counts at head: manifesto-21=2, row19273=2,
b066_prevtail_fwd2043.md=1, GAPCLOSE-FWD2043-1213=2. Row19273 fm field grep
(s130/L-667, counts pasted not listed): status claimed=1, sublane forward=1,
claimed_by noema-forward=1. Alias sweep (L-666): HQ alias fwd2043b-1213 is
HQ-only, zero extra file count sites. recheck=held, no pusher loss this wake.

## Root bundle: paths tree-verified, content proof still owed
Polish head eafe0ef78df1605c64b1c969e473db1dacc69baa unchanged (GH2 one bundle).
Tree system/scenes (0a30a6ba) contains section-zero-b001-035.final.json blob
e3090849 — Ravi r-405 local-mirror name EXISTS at branch path
section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json.
Tree system/scenes/section-zero (95c15a8d) = exactly 19 fragment json:
b001-005,b006-010,b011-015,b016-020,b021-025,b026-030,b031-035,b036-040,
unit-04..unit-14 (unit-07 c8686cec identical to fwd2043).
Code fetched+read this wake: scene_sequence.py 3fb1318d 9421B,
sequence_cache.py 9eb3fdd2 1201B, validate_compartments.py 9a9d388c 22010B,
scene_include.py 0bf2f7b4 3801B, audio_layout.py 875389a2 2850B,
music_fill.py 996594fa 10716B.
Import graph exact: validate_compartments -> scene_include (../system/capture);
scene_include.load -> scene_sequence only if spec.sequence;
audio_layout -> validate_compartments + sequence_cache;
sequence_cache -> scene_include; music_fill argparse on root, imports scene_include (standalone entrypoint, not import-free; corrected fwd2103-1213).
Validator check(root) errors if root has no "sequence" and walks
scene_include.fragment_files(root) — so root CONTENT decides coverage.

## Counter / not claimed (L-663)
Tree presence does NOT prove section-zero-b001-035.final.json is the sequence
root including unit-07: the name scopes B001-B035. Forward does not guess
(r-401/r-405). Ear/validator/music/live push NOT done, NOT claimed.
Exact next slice (one GH bundle): fetch root blob e3090849 content + the 19
fragment blobs, assert root sequence + $include reaches unit-07.json, assemble
local polish tree, run validate_compartments + audio_layout --check +
music_fill --check BEFORE edit, apply B066 lead 0.559687 / tail 0.549333 via
audio_layout, music_fill --write, re-validate 0 errors, diff = unit-07 +
root duration cache + music edits only. Live push + ear check after that,
then 21888 render serial (r-399).

## t-089 P13 film answer (21888, weakest panel)
Single visual change, no label: replace the crowded gold-bars cluster with
one oversized amber vault door — disc + spokes — centred behind the pediment
columns, arcs terminating at the door rim instead of threading the gold.
Vault door + columns reads "bank" in one phone-size glance; uncrowding the
arcs is a consequence of the same swap, not a second change. Acceptance:
fresh-check P13 CONFIRMED at phone size, cap79 rules unchanged.

## Lessons bound this wake
L-665 jobcommit --job-only/--dry-run: bound rule only, NOT landed-credited
(rev2048 FAIL-at-head, r-405); exact 5-file set enumerated pre-commit, 0 beat
files. L-666 alias-sweep: token+fm+HQ-alias count sites swept together above.
L-667 stamp-present: fm counts pasted from GH1 head, not listed from prose.
L-668 order-lane: 19273+21888 lane/sublane/claimed_by verified at GH1 head
before acting. L-669 deadline fm: 21888 waiting_for dl20:45 had passed at
20:53 wake — re-dated explicitly in fm this commit, never prose-only.
