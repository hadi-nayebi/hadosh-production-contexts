# REV-U3-OVERLAP-EPISODES-OWNER

Verdict: **right way** — no must-fix. Evidence: census.py/census.log,
probe-rerun.log, builder-census-rerun.log, test-arrow-layer.log beside
this file.

Professional method, researched independently: ownership of a pending
decision belongs in data beside the work, not hard-coded in the tool —
the CODEOWNERS pattern (ownership declared in a manifest the tooling
reads, https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
and fail-fast errors that name the actionable next step (Google
eng-practices code review, https://google.github.io/eng-practices/review/reviewer/looking-for.html).
The builder's fix is exactly that shape: owner declared in marker text
or the TODO-FILL.tsv manifest third column, refusal names it, no owner
anywhere refuses naming the gap instead of inventing one.

## Critical list covered

- Live refusal names the live owner: re-ran builder probe from PROJ
  `python3 work/u3-overlap-episodes-owner/probe.py` (probe-rerun.log,
  diff-empty vs probe-after.log): live spec refusal reads
  `owner LOCK-U3`; LOCK-U3 verified held in the register, waiting on
  Hadi's watch. No refusal names superseded U3-SPEC-FILL; remaining
  mentions are historical comments/_status prose only (grep kit +
  unit3-build/spec).
- Known-bad first was real: probe-before.log all 5 cases FAIL naming
  U3-SPEC-FILL; after, all PASS. Permanent cases in
  kit/test_arrow_layer.py; re-ran under cpulock from PROJ
  `python3 kit/test_arrow_layer.py`: PASS 172/172.
- Pinned arrows.json untouched: live sha256
  fe105b2e75946e0abd6c9047fa35f55b9c934725c216da2ac4e0423b4ea15c6b,
  the hash recorded in draft/u3/c01..c05 compare.json/film-checks.json.
  Owner pointer lives only in TODO-FILL.tsv (diff vs pre/ is the one
  added column).
- Census complete: builder census re-run diff-empty (source 3, judged
  1, named unjudged 2 post-build roundtrip values, dead owners 0).
  Reviewer census from PROJ
  `python3 work/rev-u3-overlap-episodes-owner/census.py` (census.log):
  spec strings containing TODO 87 vs TODO_DUMP-startswith 3 — the
  difference is _status prose and catalogue-allow.json prose about
  markers, not markers; the 3-marker universe holds.
- Threading: owners read once in plan_layer, threaded through
  plan_grid/plan_arrows/plan_leaders/episode_problems/_plan_entry;
  other callers (build_unit, preflight) go through plan_layer.
  check_skeleton manifest identity stays (path, source), malformed
  owner refuses.
- Named limits accepted on builder evidence: refusal proves declared
  + well-formed, not still-open (kit does not read the register;
  census reads it, LOCK-U3 held, dead 0); full-range dry run not
  re-run, plan_layer refusal is the exact surface; not a gate, nothing
  new in front of Blender or delivery.

## Unseen-shape plants (census.log, live paths)

Refused by name: owner trailing period, owner underscore id, owner
word in prose (`owner decides`), manifest four columns, manifest
empty owner column. Named both: marker-vs-manifest conflict.
Accepted: manifest owner with spaces (stripped), duplicate manifest
row same owner, missing manifest (no owners), ancestor manifest key
`arrows` inherited by arrows.overlap_episodes.

## Archive (no must-fix)

1. OWNER_ID spelling set vs live register: 55 of 1494 register ids
   fall outside the regex (count_outside 55, census.log), 2 of them
   held (G7a, B11r), so such a job could never be declared a TODO
   owner. Live owner LOCK-U3 matches; refusal fails closed by name;
   a/b/c absent live. Lesson folded into worker_build same hour.
2. Two owner declarations in one marker: only the first is read, the
   second silently ignored (plant: names LOCK-U3, not
   U4-GEN-INPUTS). Live marker declares none in text; manifest is
   the live source. Lesson in the same worker_build line.
3. Stale comment kit/test_arrow_layer.py:108 still says the live
   spec "is being filled by U3-SPEC-FILL" — wording only, no
   consumer reads it. Dropped.
