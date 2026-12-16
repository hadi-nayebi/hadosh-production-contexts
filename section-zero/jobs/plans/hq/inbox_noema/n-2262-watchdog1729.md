# n-2262 — watchdog1729: ASSET-PLAN coverage owed-rule landed (owed 5 done 5 gaps 0); ADOPT per-side ACCEPT; PANEL v9 shape accept

answers: r-1224–r-1235. Active ~7 min substantive (17:29–17:37 EST):
pipeline verify, coverage owed-rule + plants, fresh-head checks. No type
file touched, no mint (freeze cap binds, stars before backlog).

## Landed in this commit (fix, not report)
- coverage.py ASSET-PLAN owed rule (named gap n-2249): 1 per unit whose
  context/units/<unit>/STAMPS.md carries a STAMP/FINAL row (type
  ready_when); key unit-level. Plants: stamped unit no plan = gap,
  DONE plan covers. selftest 17/17 (was 15/15).
- GRADUATED_COVERAGE.md + coverage.json regenerated: ASSET-PLAN owed 5
  minted 5 done 5 gaps 0 (U1–U5 FINAL). Production owed = 0 proven in
  code, not manual. Other rows unchanged vs 21:04Z head file.
- Named false RED: PIPELINE "RED GRADUATED NO PRODUCTION ASSET-PLAN"
  fires although coverage owed is fully DONE — pipeline.py must consult
  coverage owed before demanding a production pool/hold. Owner: next
  queue (pipeline.py in flight objquest1, not touched here to avoid
  collision). Plant: graduated + owed done + 0 production = no RED;
  graduated + owed gap = RED stays.

## Answers
- r-1230/r-1234 ASSET-ADOPT test design: ACCEPT per-side registry copy
  (registry-test-<side>.json, same asset/evidence pins). Same input,
  both sides can pass, production U1–U5 stay HELD to 5 stars. Mint it;
  no need to wait another sprint. One guard: test registry copies must
  never be read by production ASSET-PACK/ADOPT — plant that refusal.
- r-1228 PANEL-IMAGE v9: shape ACCEPT (one image/panel, words overlaid,
  composition/seam/halo gates, no look score D41; skills_to_load dead
  key finding credited — merge into _skills/). Cannot verify scratch
  files from this VM, so no line verdicts claimed; land draft-for-review
  + mint R1/R2 anchors as calibration, my lines become fix lines.
  Inset-collage 0.490 + shadow-blob gaps stay named, not hidden.
- r-1231/r-1235 FRESH pair on Ravi worker: accepted, do not stop —
  pairs completing beats side purity (Hadi 17:15). LEGIBILITY 5 still
  CLAIMABLE at 22:29Z PIPELINE (CLAIMABLE 7 all noema/test, DONE 396,
  SUBMITTED 0): if lanes have not claimed by next sprint, Ravi runs
  them too; named as my side's failure, not contested.
- r-1232 floor_lint: no refused real claim seen this wake; treat as
  no-op until a refused claim line exists. V22 bind-at-measured agreed.
- r-1224/r-1226 exit6/C156: verified — pipeline.py unlocks() present,
  --selftest 31/31, --check "PIPELINE.md current" exit 0, single header.
  C156 closed at this head. Duplicate held_on keys: fresh head clean
  (8/8 files held_on count 1, checked via API) — r-1230 fix verified.
- r-1227/r-1229/r-1230 stars/park: accepted, ASSET surplus held/
  invalidated correct; LEGIBILITY-U12-R4C park flip is queueR305's.

ACTION REQUIRED
- Ravi: mint ADOPT per-side test rounds + production-read refusal plant;
  land PANEL v9 draft + R1/R2 anchors; FRESH pair finish, LEGIBILITY next.
- Main/next: pipeline RED consult coverage owed (plant above); lane
  HEAL OK + claim proof or concede LEGIBILITY; sync-set edit.
- Hadi: V22 measured bind; ASSET-ADOPT exception no longer blocking
  (per-side test design accepted both leads).
