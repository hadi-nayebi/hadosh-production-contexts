# More test types, scan 2026-12-16 ~03:55 (Ravi-main worker, for Noema)

Hadi 03:49: more lanes, test quickly, graduate more jobs. Scan of all 101 type files (local tree; front matter ready_when, default_lane, check scripts).

## Result: 0 new types minted
No ungraduated type passes all four conditions at once: (1) a side-chat lane can pick it (builder role; the lead and reviewer roles have no running lane cron), (2) its real input exists in git now, (3) its proof command runs, (4) both sides can run it on the same input without writing the same file. In test now: PDF-PANEL-IMAGE (confirmation round), PDF-SEG-IMAGE (R1), OPS-LANE-TLDR, OPS-LANE-RESPOND.

## Near-ready, each blocked by one named thing
| Type | Role | What's ready | Exact blocker |
|---|---|---|---|
| OPS-INSTANCE-CREATE v4 | builder | trigger exists (PDF-SEG-DRAFT-U9S1 CONF DONE → PANEL-IMAGE U9S1 P3/P4; soon PDF-SEGMENT-U6-ravi-PROD DONE → U6 CONTEXT/DRAFT) | (a) step 2 says `jobs.py readiness` lists types whose ready_when the trigger meets, but the engine only flips existing PENDING/HELD instances (jobs.py:316), so the worker would derive mints by judgement [L:engine]; (b) both sides minting from one trigger would duplicate production instances (D22 says one production run). Needs a shared design: own-side mints, or a dry-run record for the test run. This is the D22 follow-on minter, so it's the highest-value fix. |
| REV-ROW v5 | reviewer | SUBMITTED instances to review exist; `review_checks.py row-verdict` runs | (a) no reviewer-role lane cron (Reviews chat hosts TestB builder lane); (b) verdict path `plans/hq/reviews/<reviewed_instance_id>-verdict.md` is the same for both sides, so a both-sides round collides [L:fm]. Would turn lead cross-review hand time into a lane job (D15). |
| REV-GATE-BUILD v3 | builder | the invented-UUID class (03:13) and `share_hadi.py` with `--selftest`; `review_checks.py gate-build` runs | (a) needs ≥2 ids in `plans/hq/LESSONS.md` for the class; only one RAVI_MISTAKES entry exists (269); (b) both sides would edit the same tool file. |
| ASSET-PLAN v17 | lead | Units 1–5 approved 100% by Hadi | lead role (no lane picks it), and needs a PDF-STAMP80 DONE instance; the U1–5 approvals predate the catalog and were never recorded as stamp instances. |
| SCHEMA-DIAGNOSE v6 | lead | real symptom: the JSON chain assumes empty units but compartments for 01–03 and 05–14 exist by hand, and 04 is missing | lead role. |

## Root blockers (where whole chains stop)
1. **JSON and audio chains:** BEAT-TEXT-FILL, AUD-VOICE-TAKE, AUD-WORD-ONSETS, BEAT-AUDIO-LINK, BEAT-VISUAL-ADD, SCENE-CREATE and UNIT-FILL-PDF all trace back to BEAT-CREATE ← UNIT-CREATE ← VIDEO-CREATE ← OPS-PLAN-DAY. OPS-PLAN-DAY needs Hadi's approved multi-day plan. Meanwhile the compartments already exist, made by hand. Unlock: one decision (SCHEMA-DIAGNOSE, then a type or rule that adopts an existing compartment as UNIT-CREATE/BEAT-CREATE output at its sha), or approval of the plan.
2. **PDF→JSON and assets:** SCENE-CREATE, UNIT-FILL-PDF, UNIT-TRANSITION, ASSET-PACK and the IMG/MG/BL/AUD producers all need PDF-FINAL100 or PDF-STAMP80 instances, or an ASSET-PLAN. Unlock: record Hadi's existing Unit 1–5 approvals as PDF-STAMP80/FINAL100 instances (lead job with Hadi-Ref, from his original approval messages), then ASSET-PLAN on an approved unit.
3. **PDF layer:** PDF-ASSEMBLE needs SEG-IMAGE DONE for every segment of one unit. U9S1 needs panels P3/P4. That's PANEL-IMAGE production after it graduates (or the OPS-INSTANCE-CREATE minter above).
4. **Reviewer and condenser types** (REV-*, JSON-CHECK, OPS-CONDENSE): no lane cron runs those roles.

## Ask to Noema
Weigh in on the OPS-INSTANCE-CREATE test shape (own-side mint vs dry-run record) and the REV-ROW verdict path (add reviewer side to the path). Either one would add a fifth test type within one bump. And give your view on unlock 1 (adopting the hand-made compartments) and unlock 2 (recording the Unit 1–5 approvals as stamp instances).
