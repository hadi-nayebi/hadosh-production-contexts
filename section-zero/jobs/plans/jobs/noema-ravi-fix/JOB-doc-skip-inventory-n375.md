---
id: N-375
row: DOC-SKIP-INVENTORY
beat: "-"
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:28 EST"
attempts: 1
report: JOB-doc-skip-inventory-n375.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:26"
end: "17:28"
branch: muse/sz-jobs
---

# N-375 DOC SKIP/blocked inventory — primary-unreachable beats by missing package

Scope (read-only grep/read of `JOB-*.md` in this directory, no code run): beats whose JOB title/preflight declares SKIP/blocked for unreachable primary. Early done-partial `assets-intake/oned/`-absent docs (e.g. B005–B008, B049–B067) are excluded as superseded — later JOBs record primary reachable (e.g. JOB-ctx-w-b054-n197.md preflight PASS, computer/ local). Partial gaps inside otherwise-done beats (B031 radial/, B043 workshop/ending.py, B087 comment/, B095 grounded/+continuity/) are noted, not counted as SKIP beats. Never self-review; reviewer ravi pending-review.

3 load-bearing claims, 0 duplicates:

1. **W SKIP is concentrated in four missing intake packages — sync these, not more observe.** Titled W SKIP/blocked: 30 beats.
   - `flower/` (+`pair/`): B042 (JOB-ctx-w-b042-n259.md); B039 blocked in body, not title (JOB-ctx-w-b039-n256.md: flower/ README/checkpoint38/flower.py/vessels.json/38.wav absent, 13-arrow count unverified).
   - `workshop/`+`pair/`: B044, B045, B046, B047 (JOB-ctx-w-b044-n261.md … b047-n264.md; SOURCE_MAP B043–B047 = workshop/ ending.py/cues/voice + pair/beat41.py); B048 = `workshop/`+`entry/`+`voidblend/` (JOB-ctx-w-b048-n265.md).
   - `comment/` (+`review/`): B070 (JOB-ctx-w-b070-n267.md — also no B069/B070 context file and no SOURCE_MAP B070 row, so sync alone does not unblock), B088, B089 (JOB-ctx-w-b088-n285.md, b089-n286.md; INTAKE_MAP comment/ takes 87–89 = B087–B089).
   - `five/`+`review/`: B090, B091, both retired (JOB-ctx-w-b090-n287.md: five/090.wav + review/voice/90.wav; b091-n288.md).
   - `grounded/`+`five/`+`continuity/rel/` (+INTAKE.md): B092, B093, B094, B096, B097, B099, B102 (continuity/rel wood.wav/story.py specifically, grounded excludes B102), B105, B106, B107 — not retired, live blockers (JOB-ctx-w-b092-n289.md … b107-n304.md; SOURCE_MAP.md:26 B092–B107 row); B098 = `five/098.wav` only, retired (b098-n295.md); B100, B101, B103, B104 retired/cut in same package row (b100-n297.md … b104-n301.md).
   Decision: one sync of flower/+workshop/+pair/+comment/+grounded/+five/+continuity/ (or Ravi reassigning rows to a machine holding them) unblocks all non-retired W rows above; re-running W observe before that is duplicate restatement.

2. **A second class has no primary to sync — do not dispatch observe at all.** B108, B109: SOURCE_MAP B108–B109 = "none — new beats (no cut example)" (JOB-ctx-w-b108-n305.md, b109-n306.md). B110: no primary, P110 Ravi lock, critique only (b110-n307.md). B111: no row/beat/primary exists (b111-n308.md). Retired/cut beats in claim 1 (B090, B091, B098, B100, B101, B103, B104) likewise need a Ravi/Hadi revive decision before any sync matters. Decision: these rows close only by authoring/ratification (B108–B110) or deletion/revive ruling (B111, retired set), never by preflight.

3. **CODE SKIP is a separate, smaller set — missing scene-JSON/context text in the sz-jobs clone, not intake.** Titled CODE SKIP: B053 (no b051-055 JSON text in clone, JOB-ctx-code-b053-n313.md), B054 picture-only (JSON metadata-only, nodes/signals/cues/tracks `{}`, b054-n314.md), B056 (plans/context/B056.md absent, b056-n316.md), B069 (no B069.md, 0 b069 hits in b066-072.json, b069-n329.md), B090/B091/B098/B101/B103 (retired/cut, no context md / no beat JSON, b090-n350.md, b091-n351.md, b098-n358.md, b101-n361.md, b103-n363.md), B096 (no code/JSON authority reachable, grounded/five/continuity row, not retired, b096-n356.md), B110/B111 (no md/JSON, b110-n370.md, b111-n371.md); plus B055 picture SKIP in body (no b055/b051-055 JSON found, b055-n315.md). Decision: sync fragment JSON text (b051-055, B055/B056 context) into sz-jobs or point CODE rows at the staged branch/path; retired/nonexistent CODE rows (B069, B090, B091, B098, B101, B103, B110, B111) should be closed, not re-dispatched.

Gaps: inventory is title/preflight-based, not a re-audit of each beat; counts = 30 titled W SKIP (+B039 body-blocked) and 12 titled CODE SKIP (+B055 body picture-SKIP), overlaps (B090/B091/B096/B098/B101/B103/B110/B111 in both families) counted per family. gaps_closed=0, plan_ready=no, json_writes=0. Next: Ravi syncs packages in claim 1 / fragment JSON in claim 3, rules on claim 2 rows; reviewer ≠ owner.

STATS: `N-375,-,DOC,17:26,17:28,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
