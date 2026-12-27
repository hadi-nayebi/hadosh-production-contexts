# REV-U4-COMPARE-FIX — verdict: shortcut

Must-fix (consequence c: crash = no compare verdict/pin, the original failure
mode; claim_proof known_bad says "never IndexError/KeyError" and README says
missing boat/rod declaration inputs refuse by name):

1. Rod placement malformed crashes: `history_axis_placement` entry
   `{"start":[0,0]}` (no `end`) → `KeyError: 'end'` traceback, no proof
   verdict (probes.log rod-placement-malformed). head_geometry_fail validates
   shaft_d/length/surface_z but dereferences place['start']/place['end']
   unchecked.
2. Boat overlap malformed crashes: map_arrows entry
   `overlap: {"timing":"static"}` (no factor) → `KeyError: 'factor'`
   traceback (probes.log boat-overlap-no-factor). boat_plan_refusal validates
   shaft_d/length/surface_z/angle_deg but not overlap.

Redo scope exactly: validate nested declaration inputs the two judges
dereference (placement start/end finite pairs; overlap dict + finite factor
when timing static; wrong-type shapes too) as head-geometry-refused by name,
with plants. Live census clean today (both rods start+end; five overlap
factors finite), so no live verdict changes. Birthplace: validation added
field-by-field for scalar fields, nested dicts not enumerated from the
judges' read sites (worker_build rule 3, lesson folded in).

Everything else verified right way:

- Diff vs backup (hashes match backup.sha256): dispatch by name shape only;
  boat/rod judged, every other shape one named refusal per object with drawn
  count; refusals lead capped proof list; fails_by_kind sums to n_fails.
- Own census (census.log): 21 declared heads, 13 judged (all boat), 8
  refused-shape named. Matches claim.
- Own plants (probes.log, 18 cases): unseen shapes double-pipe, no-space
  pipe, lowercase prefix, underscore suffix, boat case variant all refused
  by name; rod/boat spec missing fields refused; NaN overlap factor fails
  geometry (not silent); honest boat and rod judged 13/13 frames, displaced
  heads fail head-geometry 13/13, no refusal masking; coexistence
  (coexist-c1.log): refusal leads proof, boat head-geometry 13 counted,
  fails_by_kind sums. Honest PASS anchor: existing-selftest.log honest
  slices PASS (29 probes); not re-run (21 min under contention, builder log
  + head counts reproduced instead).
- C1 verdict reproduced on full 1-680 (coexist-c1.log): FAIL, refusal
  Arrowhead f58 drawn 457, head-geometry 5185, boat-shaft-geometry 8275,
  judged head_geometry 8732 — all identical to builder. Total n_fails
  55222 vs builder 49311 because intended-differences.json was edited
  18:40 EST by another job after builder code-done 18:28 (presence/matrix
  drift only; head counts unchanged).
- 352 shared non-look channels, 0 differing: re-derived independently from
  unit4-build/dump-gen-c01/gen vs unit4-build/dump/v3 frames 1-680. Matches.

Archive: summarize.py derived command needs work/u4-compare-fix/gen-c01-680,
deleted after the run (slice_gen.py beside it recreates; numbers verified
independently). Refused/missing head never drawn in range gets no refusal
(presence judged, nothing drawn). Trailing-space built name fails by
built-name-shape/missing/undeclared, no head refusal, never silent.
