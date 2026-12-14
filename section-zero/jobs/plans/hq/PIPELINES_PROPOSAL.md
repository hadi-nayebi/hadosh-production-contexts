# PROPOSAL, awaiting Hadi's consent, not active
# PIPELINES_PROPOSAL.md: deliverable pipelines sized in atomic jobs (Hadi 2026-12-14 18:07)

Drafted 2026-12-14 ~18:25 EST by Ravi-main's planning worker, with Noema's n-1589 merged where it applies. Nothing here is wired into crons, lanes or queues. Linked from PLAN_PROPOSAL_v2.md.
Templates: `plans/hq/job_templates_PROPOSAL/<TYPE>.md` (16 drafts).

## How the sizes were measured (read before quoting)
- Source: all 7,439 row files in `plans/jobs/ctx/`, parsed by front matter. Rows with status duplicate/skipped/withdrawn/superseded/retired are excluded. Script: `/tmp/pipe/size.py` (ephemeral; method below).
- **Unit** = `U0N`/`unit-0N` in the id or target_file, otherwise the beat mapped through the unit beat map (U1 B001–008 … U14 B105–107). U7/U8 split at B079/B079.1 is approximate.
- **Stage** = family field (first token) or id prefix, mapped by the table in § 1. Old per-beat context families (CTX-H/C/W/S/J/R/N/A/CLK/HAND …) count as stage 2 consolidation.
- **"Atomic jobs per deliverable"** = rows with status done for that unit and stage, U1–U5 (the five approved units); min / median / max across those five. U6 is shown separately (in progress).
- **Duration per job** = the `minutes:` value workers wrote in the row's review block (self-reported work time, n given), plus elapsed cycle (mint → done) from PLAN_STATS.md § 1. Elapsed is mostly queue wait.
- **Rework** = rows with `redo_of` or an `-R` id, `review-failed` status, and `effective: no`, each over done rows in the stage.
- **Capacity** = rows reaching done by hour over 4 days (planstats done_by_hour, upper bound: `updated:` can be a restamp): ~1,280 rows/day, of which **27%** (1,396 of 5,121 done) are film-pipeline stages (PDF 3–7, JSON, assets, video, A/B) → **~350 film jobs/day**. Review verdict stamps: ~687 over ~4 days → **~170 verdicts/day**.
- Thin history is marked **(est)**.

## 1. Pipelines, stages and atomic job types

### A. Unit PDF (context layer)
| # | stage | atomic job types (template) |
|---|---|---|
| 1 | transcript straight through | TX-LOCK |
| 2 | consolidation (every beat/sentence, gap lines) | CTX-GAPCLOSE (+ legacy CTX-* passes) |
| 3 | panels / pages | UPDF-PANEL |
| 4 | visual narration + why-it-works | UPDF-NARR |
| 5 | carry / self-consistency with adjacent units | UPDF-CARRY |
| 6 | assemble + fresh check → 80 checkpoint | UPDF-FRESH |
| 7 | Hadi at 80 → apply → 99 → Hadi 100 | UPDF-APPLY, then UPDF-FRESH again |
| — | every stage | REVIEW |

### B. JSON compartments
| stage | job types |
|---|---|
| unit/beat migration to compartments/3 | C3-MIGRATE |
| timing (anchor + standard, word tables) | C3-TIMING |
| check loop to zero findings | CHECK-ALL |
| legacy (pre-C3) | SKEL, RECIPE, PLAN-VERT, VERIFY rows (history only) |

### C. Assets
| stage | job types |
|---|---|
| make → iterate (Blender) → aesthetic gate | ASSET-MAKE (visual_show_gate + non-maker ≥8/10) |
| audio takes (Ravi TTS until final run) | AUD-TAKE |

### D. Video (staging → live)
| stage | job types |
|---|---|
| layer build on staging (background → elements → camera/animation) | LAYER-BUILD |
| cut parity + promotion | LIVE-PROMOTE |

### E. A/B variants
| stage | job types |
|---|---|
| add variant (same end_state) / select default | ALT-VARIANT |

## 2. Size table (history)
| pipeline · stage | jobs per unit, U1–U5 done (min / med / max) | U6 so far | work min per job (self-reported) | elapsed cycle (PLAN_STATS) | rework |
|---|---|---|---|---|---|
| PDF 1 transcript | 4 / 9 / 17 | 10 | med 1 (0–33, n=99) | TX med 404 | redo 8% · eff-no 21% |
| PDF 2 consolidation | 98 / 127 / 209 | 168 | med 3 (0–100, n=855) | GAPCLOSE med 27 | redo 7.5% · fail 2% · eff-no 8% |
| PDF 3 panels | 10 / 14 / 58 | 8 | med 3 (1–9, n=60) | UPDF med 103 (53–225) | redo <1% · eff-no 4% |
| PDF 4 narration | 0 / 1 / 2 (est 1–3) | 0 | med 5 (2–10, n=6) | — | 0 of 10 |
| PDF 5 carry/verify | 6 / 13 / 18 | 2 | med 4 (1–14, n=35) | — | redo 12% · eff-no 23% |
| PDF 6 fresh check | rows thin; 1 per version (est 5–9) | 0 landed | 2–8 (n=3) | — | — |
| PDF 7 Hadi feedback | 11 / 17 / 27 | 0 | med 3 (2–30, n=67) | — | redo 2% |
| **PDF total, transcript → Hadi 100** | **150 / 170 / 288** (U2 150, U1 160, U3 170, U5 280, U4 288) | 188 | | v1→100 med ~27 h wall, 5–9 versions (U1 9, U2 5, U3 5, U4 7, U5 7+subs) | |
| PDF stages 3–7 only (after context) | **34 / 58 / 82** | 10 | | | |
| JSON C3 migration | 1 migration per unit; 9 of 14 first passes effective-no → **3–5 jobs/unit incl. redo + review (est)** | 1 (U06 yes) | med 3 (2–8, n=13) | — | first-pass eff-no 64% |
| JSON legacy SKEL/RECIPE/PLAN-VERT | 3 / 7 / 71 (U4 heavy) | 31 | med 1–2 | 29–86 | redo ≤2% |
| JSON schema | 2 / 2 / 9 | 0 | med 3 | — | eff-no 48% (16/33) |
| Assets make/iterate | 8 / 12 / 16 | 8 | med 2 (0–9, n=68) | ASSET med 546 (229–680) | review-failed 15% · redo 4% |
| Assets new look-defining asset | U6 slot: 5 iterations, best 6/10, not passed (est 5–9 to ≥8/10) | — | — | — | — |
| Audio takes | 7 / 20 / 31 | 1 | med 3 (1–12, n=84) | AUD med 2492 (waits) | redo 6% · eff-no 20% |
| Video layer build (staging) | 6 / 29 / 55 (U3–U5: 29–55, pre-C3 stretch layers) | 50 | med 4 (1–21, n=127) | Noema lane med 2941; EXEC run med 78 | redo 8% · fail 3% · eff-no 17% |
| Video backgrounds | **0 of 14 landed** (20595 U5 blocked: stale recipe + absent asset) | — | not measured | — | — |
| Video promote live | 3 promotion rows in history, 1 needed -R (est 3 jobs per package) | — | not measured | — | — |
| A/B variants | 3 / 6 / 7 | 3 | med 2 (1–8, n=19) | — | redo 3.5% |
| Review | 24 / 30 / 124 | 48 | med 2 (1–62, n=99) | lag med 0 where verdicted | redo 7% |

What the table says:
- **A unit PDF took 150–288 atomic jobs from transcript to Hadi's 100 (median 170)**, but about three quarters were consolidation. Once context is consolidated, the PDF itself took **34–82 jobs** (median 58), of which 11–27 were applying Hadi's feedback.
- The highest-rework stages are **C3 migration (64% first-pass no)**, **schema (48%)**, **carry checks (23%)**, **audio (20%)** and **layers/assets (15–17%)**. Low-rework: panels, narration, A/B, consolidation (≤8%).
- Self-reported work per job is 2–5 minutes; elapsed is hours to days. **Wait, not work, is what costs time.** Noema's lane is slowest at ~2 days median from mint to done, but her rows take a median of 78 minutes when actually run.
- No background, element layer or cut-parity promotion has landed post-C3, so video sizes are **estimates**.

## 3. What is left (estimate from the table)
| pipeline | remaining atomic jobs (range) | basis |
|---|---|---|
| U6 PDF 79 → 80 → 99 → 100 | 20–50 | stage 7 range 11–27 + fresh checks + slot asset 3–9 iterations |
| U7–U14 PDF stages 3–7 | 200–600 (med ~400) | 34–82 per unit minus 7–10 already done each |
| Consolidation top-up U11–U14 | 120–400 (est) | they have 30–63 consolidation rows vs 98–209 for U1–U5 |
| JSON: C3 redos (9 units) + C3-ROOT + check loops | 30–60 | 3–5 per unit, loops to zero |
| Assets for visual layers | 100–220 (est) | 8–16 per unit |
| Video: backgrounds 14 units | ~56 (est) | build + review + parity + promote ≈ 4 per unit |
| Video: element layers 14 units | 140–420 (est) | 10–30 per unit |
| Video: promotions | ~30 (est) | ~10 packages × 3 |
| A/B selection pass | 40–100 | 3–7 per unit |
| **Total production** | **~740–1,940** | |
| Reviews (1 per film job) | same count | ~170 verdicts/day measured |

At ~350 film jobs/day, production needs **2–6 days**. If every job is reviewed, reviews need **4–11 days**. **Reviews, not building, are the binding constraint** (Decision 3).

## 4. Critical path
1. **Hadi's serial PDF approvals U6 → U14** (story order; 8 units × ≥2 touches = ≥16 touches). Precedent: four approvals came in 9 h (21:27, 21:48, 03:44, 06:05) when units were matured in parallel; U6 has taken 39 h because the slot machine failed.
2. **U6 slot asset** (5 iterations at ≤6/10). Alternate, agreed by both sides: U6 goes to Hadi at 80 without slot frames, and the slot becomes its own row.
3. **C3 migrations → element layers**: element layers need units in compartments/3. Shared-byte checker first (Noema), then the 9 redo migrations.
4. **Review capacity** (~170/day) for everything above.

## 5. Day plan through Mon 12-21 (atomic jobs per pipeline per day, ranges)
Phases: **1 complete the context (PDFs)** Mon–Sun as the leading line; **2 produce the video (JSON + assets + live)** from Tue in parallel, leading line from Sat; **3 A/B iteration** from Mon 12-21. Bands use Noema's 2 h blocks (PLAN_PROPOSAL_v2 § slots). Capacity per band from done_by_hour (all rows): 22:00–02:00 ~85/h · 02:00–12:00 ~50/h · 12:00–19:00 ~43/h · 19:00–22:00 ~40/h; film ≈ 27% of that.

| day | PDF (critical path) | JSON | assets | video | A/B | reviews | film jobs total |
|---|---|---|---|---|---|---|---|
| Mon 12-14 night | U6 fresh check + slot iterations: 15–30 | shared-byte checker 1–2; C3-ROOT 1–3 | slot 3–5 | Noema U5 rows 41611/41651/41691: 3–6; U5 background unblock 1–3 | — | 100–170 | 25–50 |
| Tue 12-15 | **U6 → Hadi 80 (12–14) → 99 (20–24)**: 15–35; U7 stages 3–5: 15–40 | C3 redos U01/U02/U07/U08: 8–16 | 5–15 | backgrounds U4/U5 staged + parity: 6–10 | — | 120–170 | 50–115 |
| Wed 12-16 | U7 → 80 → 99: 25–60; U8 stages 3–5: 15–30 | C3 redos U09/U10/U12–U14: 10–20; check loop | 10–20 | backgrounds U1–U5 live after parity: 15–25; elements U1: 10–30 | — | 150–170 | 85–185 |
| Thu 12-17 | U8 → 99: 15–30; U9 → 80: 25–50 | check_all to 0: 2–8 | 10–20 | elements U2–U3: 20–60 | — | 170 | 70–170 |
| Fri 12-18 | U9 → 99: 15–30; U10 → 80 (25 beats, Noema: not a one-day unit): 40–90 | — | 10–20 | elements U4–U5: 20–60; U1–U3 live: 6–10 | — | 170 | 90–210 |
| Sat 12-19 | U10 → 99: 15–35; U11 top-up + → 80: 60–130 | — | 10–25 | backgrounds U6–U8: 12–15 | — | 170 | 100–205 |
| Sun 12-20 | U11 → 99: 15–30; U12 top-up + → 80: 60–130 | — | 10–25 | elements U6–U7: 20–60 | — | 170 | 105–245 |
| Mon 12-21 | U13 + U14 → 80: 80–200 (Noema's date); U12 → 99 | — | 10–25 | backgrounds U9–U14 staged: 20–30 | ALT selections 20–50 | 170 | 130–300 |
| Tue–Wed 12-22/23 | U13, U14 → 99 (Noema) | — | — | elements U8–U14 | A/B iteration | 170 | — |
Every daily film total sits under the measured ~350/day. Reviews at 170/day are at the limit from Wed. Without a review decision, the video line slips first.

## 6. Alternates that keep every pipeline moving
- Hadi stamp pending → next unit stages 3–5, approved-unit layers (Noema § 4).
- Asset not at 8/10 → unit proceeds without it; asset is its own row, re-gated at 99.
- Dependency missing (20595 class) → exact error same wake, claim the next lane_queue row, blocker owner + recheck time named.
- Review backlog >10 or oldest >1 h → seesaw: lanes to Reviews, minting stops until the slope is negative.
- C3 first-pass failing → stop bulk migrations; fix the checker on shared bytes first.

## 7. If approved, we implement (nothing before Hadi's yes)
1. Copy the 16 templates from job_templates_PROPOSAL/ to their live home; rowmint stamps `template:` on each new row.
2. A size line per template, refreshed nightly from the row files (method above).
3. The day plan above goes into PLAN.md; the manifesto checks it hourly against TIME_LEDGER (cron blocks in PLAN_PROPOSAL_v2).
4. The shared-byte core checker row is minted before any further C3 migration.
