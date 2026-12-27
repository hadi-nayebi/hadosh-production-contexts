# U3-OVERLAP-EPISODES-OWNER

The full-range Unit 3 dry run refuses at `arrows.overlap_episodes`, and the
refusal named `U3-SPEC-FILL`, a superseded job, hard-coded in
`kit/arrow_layer.py`. The overlap decision is Hadi's taste call on the
delivered Unit 3 draft (static even shrink built on the
canoe,kayak,houseboat,speedboat arrows, census.log
`static_overlap_arrows 4`); its live owner is `LOCK-U3`, status held waiting
on his watch (census.log `live_owner LOCK-U3 status held`).

## Known-bad first

from PROJ `python3 work/u3-overlap-episodes-owner/probe.py`
(probe-before.log): every case failed, each refusal reading
`U3-SPEC-FILL owns it` — live spec, marker-declared owner, no owner,
malformed manifest owner, conflicting manifest owners.

## Fix

- Owner is data, never a job id hard-coded in the kit: a marker may declare
  `owner <JOB-ID>` in its text, or the spec dir's `TODO-FILL.tsv` manifest
  row carries the owner in its third column (`kit/arrow_layer.py`
  `todo_owners`, threaded through `plan_layer`/`plan_arrows`/`plan_grid`/
  `plan_leaders`/`episode_problems`). No owner anywhere refuses naming that
  gap; malformed or conflicting owners refuse by name.
- `unit3-build/spec/TODO-FILL.tsv`: the `arrows.json.overlap_episodes` row
  now names owner `LOCK-U3`. The pinned `arrows.json` itself is untouched
  (census.log `arrows_json_sha256
  fe105b2e75946e0abd6c9047fa35f55b9c934725c216da2ac4e0423b4ea15c6b`, the hash
  the compare pins record), so no pin goes stale; the owner pointer lives in
  the marker's manifest row, which the refusal now reads.
- `unit3-build/spec/check_skeleton.py` `manifest_paths` parses the optional
  owner column and refuses a malformed owner; marker identity stays
  (path, fill source).
- Permanent cases in `kit/test_arrow_layer.py`: marker-declared owner,
  no-owner gap, malformed marker owner, manifest owner, malformed manifest
  owner, conflicting manifest owners.

## Census

from PROJ `python3 work/u3-overlap-episodes-owner/census.py` (census.log):
`source_count 3`, `judged_count 1`, `named_unjudged_count 2`,
`difference 0`, `dead_owner_count 0`. The judged marker is
`arrows.json.overlap_episodes` owner `LOCK-U3` status held. The named
unjudged pair, `camera.json.proof.worst_px` and
`u3-hide-render.json.intended_diff_frames`, are post-build roundtrip values
(`kit/chunk_scope.py` POST_BUILD), not decisions awaiting a job; they carry
no owner column and are out of this job's boundary.

## Proof

- from PROJ `python3 work/u3-overlap-episodes-owner/probe.py`
  (probe-after.log, probe-rerun.log diff-empty): live refusal now reads
  `arrows.overlap_episodes not filled (arrows.overlap_episodes still TODO;
  owner LOCK-U3)`; `FAILURES none`.
- from PROJ `python3 kit/test_arrow_layer.py` (test-arrow-layer.log):
  `ARROW LAYER TESTS PASS 172/172`, live spec refusal naming `LOCK-U3`.
- from PROJ `python3 kit/test_chunk_scope.py` (test-chunk-scope.log):
  `TEST chunk_scope PASS (0 failed)`.
- check_skeleton `--todo` still lists the markers (check-skeleton-todo.log).

## Named limits

- The refusal proves an owner is declared and well-formed; it does not prove
  the owner job is still open (the kit does not read the register). Census
  above reads the register: `LOCK-U3` held, `dead_owner_count 0`. When Hadi
  decides and the lock closes, filling or retiring the marker is that
  verdict's follow-up, out of this boundary (filling the episodes was
  excluded).
- known_bad_shapes catalogue not run: the changed check is refusal-text
  owner resolution, not a record classifier; its hostile shapes (malformed,
  conflicting, absent owner) are probed directly in probe.py and the
  permanent test. No consumer reads a verdict from this text.
- Full-range dry run not re-run: `plan_layer` on the live spec is the exact
  refusal the dry run surfaces, probed directly; the dry run remains a
  refusal until Hadi's verdict, by design. Not a gate.
