# Missing checker specs — plan-job drafts (Queue O7, n-1782)

Status: DRAFT specs for the multi-day plan. None of these checkers exists
today (core inventory at head de5bc999: ab/asset/audio/commit/composite/
container/instance/json/ops/pdf/pdf_fresh/pdf_raise10/pdf_segment/plan/
review/score/stamp checks + jobs/lane_wake/orch_wake/types_lint — no
blend/svg/labels/rig/pack/day-plan module). The types that need them stay
HELD on the named plan job; no type may name these commands as runnable
until the plan job is DONE and reviewed. Each spec is one plan job:
build module + `--selftest` with the planted cases below + wire the
waiting type's deliverable check in the same commit + non-maker review.

Common contract (all six): exit 0 = pass, exit 3 = refusal with one
`FAIL <rule>: <detail>` line per broken rule, exit 2 = usage/missing
input. Never pass on grep/test -f alone; every value compared against a
pinned instance/standards value, never against the file's own claim.
Selftest must include the good case (exit 0) — a checker that refuses
good input is the UNIT-PDF inverted-gate defect.

Planted decision logic for all six was prototyped and run in Queue O7
scratch (not landed code): 25/25 cases as specified below. One prototype
bug found and fixed while planting: SVG viewBox must parse as exactly 4
numbers, and the record's asset_id must be compared, not assumed.

## 1. blend_checks.py — unblocks BL-MODEL, BL-MATERIAL, BL-ANIMATE
Interface:
- `blend_checks.py probe <blend> <record.json> --object <name>`
- `blend_checks.py material <blend> <record.json> --model-sha <sha>`
- `blend_checks.py states <blend> <record.json> --states <name,...>`
Rules: file starts with BLENDER magic (renamed text refused); record
blend_sha == sha256(file) full length; named object exists in the blend
(headless Blender probe, not record claim); dims measured from geometry,
all > 0, match record dims within tolerance (flat/coplanar refused);
origin at base centre, +Z up; material probe: no default material slot,
model_sha == registered model; states probe: every named state exists,
fake-user set, max vertex delta across its frames > 0 (static refused),
no state bound to scene timeline.
Planted (run, record-side logic): good record+magic exit 0; renamed text
exit 3; flat dims [1,2,0] exit 3; static state max_delta 0 exit 3.
Still to plant at build time (needs Blender): object absent from blend,
record dims lying vs geometry, default material, fake-user unset.
Estimate: bucket 30 (headless probe is the risk). Owner: builder.

## 2. svg check — unblocks MG-ELEMENT (held_on svg-check, n-1752)
Interface: `asset_checks.py svg <file.svg> <record.json> --asset-id <id>
--stroke-min-frac <frac>` (mode in existing module preferred).
Rules: parses as XML with root svg; viewBox exactly 4 numbers, w/h > 0;
no `<image>` element (raster embedded refused) and record raster==false;
element ids in file == record ids exactly (set equality), each prefixed
`<asset_id>-`; every stroke-width / max(viewBox w,h) >= stroke-min-frac
from visual standards; record asset_id == pinned id.
Planted (run): good exit 0; embedded `<image>` exit 3; stroke 0.1/100
under 0.01 floor exit 3; record ids missing one element exit 3.
Estimate: bucket 10. Owner: builder.

## 3. labels check — unblocks MG-LABEL (held_on labels-check, n-1753)
Interface: `asset_checks.py labels <label_file.json> --transcript <locked
file at sha> --anchors <plan row json> --max-labels <n> --min-px <n>
--min-contrast <x> --states <csv>`
Rules: 0 < count <= max; ids unique; every label text is a word/phrase
present in the locked transcript (invented word refused); anchor_id in
plan row anchors (ghost anchor refused); size_px >= floor; contrast >=
floor (computed, not claimed, once proof still exists); states non-empty
and subset of label_states standard; transcript_sha in file == pinned.
Planted (run): good exit 0; invented word "banana" exit 3; contrast 1.2
under 4.5 exit 3; ghost anchor exit 3.
Estimate: bucket 10 (contrast-from-still may split to bucket 20).
Owner: builder.

## 4. rig check — MG-RIG (record jq runs today; geometry unproven)
Interface: `asset_checks.py rig <rig_file.json> --arrow-count <n>
--labels-max <n>` — replaces/augments the current jq deliverable check.
Rules: kind in {arrows, fan, sphere}; arrow_count == rig_arrow_count
standard (never hard-coded in type); labels <= cap for stage; no stored
times (`times`/`time` keys refused — timing anchors in unit JSON);
fan: tips span 3 axes, tetra volume > epsilon (coplanar fan refused);
proof still dims/content via existing asset_checks modes.
Planted (run): good fan exit 0; arrow_count 12 vs 13 exit 3; stored
times exit 3; coplanar fan tips exit 3.
Estimate: bucket 10. Owner: builder. Note Queue M disagreement kept:
MG-RIG type currently names no held checker; this spec is the plan job
that makes its geometry claims provable — lead decision whether the
type goes HELD on it or keeps the jq check until it lands.

## 5. publish-pack check — PUBLISH-PACK v4 (manifest jq runs today)
Interface: `asset_checks.py pack <manifest.json> --dir <pack dir>
--registry <registry at sha> --capture-sha256 <sha>`
Rules: manifest file set == directory file set exactly (missing AND
extra refused — today's jq cannot see extra files); each sha256
recomputed from disk; capture_sha256 == FINAL-CAPTURE pinned value;
exactly 4 licence files, each non-empty on disk; credits asset_id set ==
registry found-asset set exactly (missing credit and invented credit
both refused); DESCRIPTION contains live link + licence line + capture
sha (string compare against pinned values, not grep presence).
Planted (run): good exit 0; extra unlisted file exit 3; sha mismatch
exit 3; registry asset missing from credits exit 3.
Estimate: bucket 10. Owner: builder.

## 6. day-plan check — OPS-PLAN-DAY v3 (jq runs today)
Interface: `plan_check.py day <day_file.json> --catalog <catalog at sha>
--capacity-minutes <n> --hadi-ref <msg id>` (extend existing plan_check).
Rules: hadi_ref present and == approved multi-day plan ref (absent or
invented refused — lane restart before Hadi yes stays refused); blocks
non-empty; every type_id exists in catalog at sha (invented type
refused); sum estimate_minutes <= capacity; per owner, blocks do not
overlap in time; start < end, estimate > 0; watermarks present per role;
story-order: unit-scoped blocks non-decreasing unit order unless block
names a depends_on that justifies it.
Planted (run): good exit 0; over capacity exit 3; invented type_id
exit 3; missing hadi_ref exit 3; same-owner overlap exit 3.
Estimate: bucket 10. Owner: builder (lead reviews; OPS-PLAN-DAY is lead).

## Wiring rule for all six
The plan job that builds a checker also edits the waiting type(s) in the
same commit: ready_when drops the HELD clause, deliverable check names
the new command with pinned placeholders, version bumps, and the type
goes back for a fresh review round. Checker DONE without the type edit
(or type edit before checker selftest passes) is a defect.
