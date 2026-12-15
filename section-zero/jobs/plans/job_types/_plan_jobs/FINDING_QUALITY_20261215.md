# FINDING_QUALITY_20261215 — how much each open finding is worth

Generated 2026-12-15 18:30 EST by Ravi (worker) from the local plans tree (`job_types/_reviews/`, `_plan_jobs/HARDENING.md`, `ASSIGNMENT.md`). Landing in git not re-verified here.

Rule (Hadi 2026-12-15 18:23, gate `review_check.py` RISK_BAR): hunting is legitimate; a finding is worth fixing now only if **L × I ≥ 9**.
L = likelihood a real instance hits it in normal production (honest workers, real files; adversarial unicode/decoration/forged forms are L1–2 unless a named real producer emits them). I = impact: 5 wrong data reaches live/approved, 4 wrong verdict or merge, 3 job stalls or must redo, 2 noisy failure caught elsewhere, 1 cosmetic.

**Method and honesty note.** Lines were classed by keyword and given the class's estimated L×I (table column 2); a line that already carries `risk LxI` keeps its own score. This is a triage estimate, not a per-line judgment: the class boundaries are coarse ("key sets/schema" sits exactly on the bar at 3×3=9, so it is the class most sensitive to the estimate), and keyword matches misfile some lines. Per-line scores become authoritative only when reviewers write them under the new gate.

## 1. Where the set stands

- Latest verdict by the assigned reviewer, at the type's current version: **98 accept**, **0 change**, **0 stale** of 98 types.
- So **0 current change verdicts** exist to filter; the bar removes none because none are open.
- Counterfactual: of each type's most recent change verdict (the one that preceded its accept), **42 of 98 would survive** the bar (≥1 line ≥ 9); **56** were change verdicts made only of below-bar lines and would have been accepts with their lines parked: TX-AMEND-ravi-r5, UNIT-PDF-noema-r8, PDF-SEGMENT-noema-r10, PDF-SEG-CONTEXT-ravi-r5, PDF-SEG-IMAGE-ravi-r5, PDF-LEGIBILITY-ravi-r5, PDF-STAMP80-noema-r9, PDF-APPLY-ravi-r5, PDF-FINAL100-noema-r9, UNIT-CREATE-noema-r6, BEAT-AUDIO-LINK-noema-r6, UNIT-FILL-PDF-ravi-r4, SCENE-FILL-noema-r5, BEAT-VISUAL-ADD-noema-r8, BEAT-CHOREO-ADD-noema-r8, ASSET-RELINK-noema-r13, UNIT-JSON-noema-r8, UNIT-STAMP80-noema-r5, UNIT-AUDIO-POLISH-ravi-r5, UNIT-FINAL100-noema-r5, JSON-CHECK-ravi-r4, ASSET-PLAN-noema-r14, ASSET-REGISTER-ravi-r4, AUD-VOICE-TAKE-ravi-r4, AUD-MUSIC-FIND-noema-r6, AUD-SFX-FIND-noema-r9, IMG-GENERATE-noema-r11, IMG-EDIT-ravi-r5, IMG-FIND-noema-r9, VID-BLENDER-RENDER-noema-r8, VID-FIND-ravi-r5, BL-MATERIAL-ravi-r4, BL-LIGHT-CAMERA-noema-r10, BL-ANIMATE-ravi-r4, BL-STILL-ravi-r4, MG-EFFECT-ravi-r3, AB-SPEC-ravi-r2, AB-PICK-noema-r11, REV-ROW-noema-r5, REV-SAMPLE-ravi-r4, REV-CHECK-ALL-ravi-r4, REV-FRAME-PROOF-noema-r5, REV-CUT-CHECK-noema-r6, REV-PHONE-WATCH-ravi-r5, LIVE-PROMOTE-ravi-r4, RUNTIME-TRIM-ravi-r3, FINAL-CAPTURE-ravi-r6, OPS-PLAN-DAY-ravi-r4, OPS-PLAN-HOUR-noema-r8, OPS-DISPATCH-noema-r7, OPS-TLDR-ravi-r3, OPS-MANIFESTO-noema-r6, OPS-COMMS-noema-r8, OPS-LIAISON-SWEEP-ravi-r5, OPS-CONDENSE-noema-r8, CAPTURE-JOIN-ravi-r3.

## 2. Distribution — parked findings (`HARDENING.md`, 206 lines)

| class | est. L×I | ≥12 | 9–11 | 5–8 | 1–4 | total | ≥ bar |
|---|---|---|---|---|---|---|---|
| text tricks | 1×4=4 | 0 | 0 | 0 | 63 | 63 | 0 |
| negation/forged values | 2×4=8 | 0 | 0 | 26 | 0 | 26 | 0 |
| missing standards/scripts | 5×3=15 | 13 | 0 | 0 | 0 | 13 | 13 |
| real edges | 4×3=12 | 14 | 0 | 0 | 0 | 14 | 14 |
| key sets/schema | 3×3=9 | 0 | 12 | 0 | 0 | 12 | 12 |
| weak proof (empty/whitespace/substring/stale) | 3×4=12 | 11 | 0 | 0 | 0 | 11 | 11 |
| other contract/wording | 2×3=6 | 0 | 0 | 67 | 0 | 67 | 0 |
| **all** | | **38** | **12** | **93** | **63** | **206** | **50** |

## 3. Distribution — every change line ever written in a change verdict (1744 lines, both reviewers, all rounds)

| class | est. L×I | ≥12 | 9–11 | 5–8 | 1–4 | total | ≥ bar |
|---|---|---|---|---|---|---|---|
| text tricks | 1×4=4 | 0 | 0 | 0 | 103 | 103 | 0 |
| negation/forged values | 2×4=8 | 0 | 0 | 298 | 0 | 298 | 0 |
| missing standards/scripts | 5×3=15 | 23 | 0 | 0 | 0 | 23 | 23 |
| real edges | 4×3=12 | 290 | 0 | 0 | 0 | 290 | 290 |
| key sets/schema | 3×3=9 | 0 | 135 | 0 | 0 | 135 | 135 |
| weak proof (empty/whitespace/substring/stale) | 3×4=12 | 187 | 0 | 0 | 0 | 187 | 187 |
| other contract/wording | 2×3=6 | 0 | 0 | 708 | 0 | 708 | 0 |
| **all** | | **500** | **135** | **1006** | **103** | **1744** | **635** |

## 4. Top 10 highest-value open findings (all parked in HARDENING; promote these first)

Scored per line by hand (not class default). "Checked" = re-read in the current type/tool file at write time.

| # | type | finding | L×I | why | status |
|---|---|---|---|---|---|
| 1 | JSON-CHECK | `bound`/`empty_play` write fixed `/tmp/jsoncheck-standards.json` and `/tmp/jsoncheck-unit.json`; two parallel checkers overwrite each other | 4×4=16 | lanes run parallel workers by design; a clobbered file gives a wrong pass/fail | checked: fixed paths still in the type |
| 2 | UNIT-FILL-PDF ↔ SCENE-CREATE | scene key schema conflict: SCENE-CREATE pins `background`, UNIT-FILL-PDF writes/checks `background_state`, `visual`, `placeholder_for` | 5×3=15 | every honest fill output fails the other type's key-set check; whole unit chain stalls | checked: still conflicting |
| 3 | SCHEMA-CHANGE | `core/jobs/json_checks.py` has no `validate` mode (exit 2), so structural validation stays HELD | 5×3=15 | every schema change instance HELDs until the script exists (plan job) | checked: 0 `validate` matches |
| 4 | BL-MATERIAL | `ready_when` gates only on BL-MODEL + blend_checks; texture producers (IMG-*) are an inputs line, not an edge | 4×3=12 | a material can claim before its textures exist and redo | checked: still absent from ready_when |
| 5 | MG-LABEL | `ready_when` says "anchor elements DONE" without naming MG-ELEMENT / BL-MODEL / BL-STILL | 4×3=12 | dispatcher cannot resolve the edge; label jobs pick early or never | not re-checked |
| 6 | JSON-CHECK | `bound --unit-id` never compares the unit file's own `unit.id` (u2 under config entry u1 passes) | 3×4=12 | a mis-pointed config entry is a real copy-paste error; wrong verdict | not re-checked |
| 7 | JSON-CHECK | `empty_play` loads the player from the working tree, not the blob at `submitted_sha` | 3×4=12 | a concurrent player edit changes the verdict of an unrelated job | not re-checked |
| 8 | AUD-EDIT | dependents test matches ONSETS/AUDIO-LINK by substring instead of the ids `jobs.py invalidate` printed | 3×4=12 | after an audio swap a missed dependent keeps old timing | not re-checked |
| 9 | OPS-INSTANCE-CREATE | `invalidated[]` not compared with `jobs.py invalidate` output; an empty list after a source change passes | 2×5=10 | rare, but stale dependents would reach live | not re-checked |
| 10 | LIVE-PROMOTE | `fetched_at` only checked "not after now"; a stale proof record can seal | 2×5=10 | rare, but it promotes unverified state to the live branch | not re-checked |

Already fixed since parked (dropped from the top list): AUD-VOICE-TAKE repeated `--numeric/--pattern` flags (asset_checks selftest r4 covers it); most "add standards key" lines (take_lufs, take_tp_max, delta_threshold_s, tts_tool, rig_arrow_count, label_font, label_min_px, vector_format, effect_blend_allow, action_min_max_delta, video_min_w are now in STANDARDS.draft.json as proposed). Still absent: `colour_standard` (BL-MATERIAL) and an S6 licence-line key (PUBLISH-PACK now takes `licence_standard_id` at mint, so this may be resolved differently).


## 5. Returns curve

### 5a. By review round (round = rN of that reviewer on that type)

**Noema as reviewer**

| round | change lines | ≥ bar | share | mean score | text+forged share | above-bar classes (top 3) |
|---|---|---|---|---|---|---|
| r1 | 138 | 68 | 49% | 8.6 | 2% | real edges 25, weak proof (empty/whitespace/substring/stale) 21, key sets/schema 20 |
| r2 | 120 | 56 | 47% | 8.7 | 8% | real edges 23, weak proof (empty/whitespace/substring/stale) 18, key sets/schema 12 |
| r3 | 119 | 39 | 33% | 8.1 | 12% | real edges 19, weak proof (empty/whitespace/substring/stale) 12, key sets/schema 5 |
| r4 | 136 | 41 | 30% | 8.0 | 29% | real edges 15, key sets/schema 14, weak proof (empty/whitespace/substring/stale) 11 |
| r5 | 127 | 29 | 23% | 7.8 | 41% | real edges 12, key sets/schema 9, weak proof (empty/whitespace/substring/stale) 8 |
| r6 | 114 | 31 | 27% | 7.7 | 39% | key sets/schema 14, weak proof (empty/whitespace/substring/stale) 9, real edges 8 |
| r7 | 79 | 20 | 25% | 7.7 | 44% | key sets/schema 9, real edges 7, weak proof (empty/whitespace/substring/stale) 4 |
| r8 | 92 | 17 | 18% | 7.1 | 62% | real edges 9, key sets/schema 5, weak proof (empty/whitespace/substring/stale) 3 |
| r9 | 63 | 11 | 17% | 6.7 | 57% | key sets/schema 5, real edges 4, weak proof (empty/whitespace/substring/stale) 2 |
| r10 | 34 | 4 | 12% | 6.8 | 65% | key sets/schema 3, weak proof (empty/whitespace/substring/stale) 1 |
| r11 | 27 | 5 | 19% | 7.0 | 59% | weak proof (empty/whitespace/substring/stale) 2, key sets/schema 2, real edges 1 |
| r12 | 10 | 0 | 0% | 6.8 | 80% | — |
| r13 | 9 | 0 | 0% | 4.9 | 78% | — |
| r14 | 3 | 0 | 0% | 4.0 | 100% | — |

**Ravi as reviewer**

| round | change lines | ≥ bar | share | mean score | text+forged share | above-bar classes (top 3) |
|---|---|---|---|---|---|---|
| r1 | 231 | 129 | 56% | 9.5 | 3% | real edges 68, weak proof (empty/whitespace/substring/stale) 50, missing standards/scripts 9 |
| r2 | 194 | 102 | 53% | 8.9 | 1% | real edges 54, weak proof (empty/whitespace/substring/stale) 25, key sets/schema 19 |
| r3 | 146 | 48 | 33% | 8.1 | 16% | real edges 27, weak proof (empty/whitespace/substring/stale) 12, key sets/schema 8 |
| r4 | 74 | 26 | 35% | 8.2 | 20% | real edges 11, weak proof (empty/whitespace/substring/stale) 8, key sets/schema 7 |
| r5 | 25 | 8 | 32% | 8.0 | 20% | real edges 6, key sets/schema 1, weak proof (empty/whitespace/substring/stale) 1 |
| r6 | 3 | 1 | 33% | 9.3 | 67% | real edges 1 |

### 5b. By clock (file time of the review, last 4 hours, both reviewers)

| window (EST) | reviews | accept | change | change lines | ≥ bar | share | mean score | above-bar classes |
|---|---|---|---|---|---|---|---|---|
| 14:30–15:30 | 142 | 51 | 91 | 209 | 64 | 31% | 8.1 | real edges 22, weak proof (empty/whitespace/substring/stale) 21, key sets/schema 16 |
| 15:30–16:30 | 60 | 9 | 51 | 187 | 47 | 25% | 8.0 | real edges 22, key sets/schema 17, weak proof (empty/whitespace/substring/stale) 8 |
| 16:30–17:30 | 55 | 0 | 55 | 223 | 30 | 13% | 6.7 | key sets/schema 18, weak proof (empty/whitespace/substring/stale) 7, real edges 5 |
| 17:30–18:00 | 36 | 28 | 8 | 28 | 3 | 11% | 5.7 | key sets/schema 2, weak proof (empty/whitespace/substring/stale) 1 |
| 18:00–18:30 | 19 | 19 | 0 | 0 | 0 | — | — | — |

File times come from the local mirror and can lag authorship by a sync cycle; read the shape, not the minute.

**How to read the curve.** Above-bar share falls from about half of all change lines in round 1–2 (Noema 49% → 47%, Ravi 56% → 53%) to about a fifth by round 8–11 and to **0% for Noema r12–r14**. Over the same rounds the share of text-trick and forged-value lines rises from 2–3% to 78–100%, and the mean score drops from 8.6–9.5 to 4–5. By clock the same shape: 30% → 26% → 13% → 11% above bar, then 25 reviews in the last half hour, all accepts, no change lines. The finds that stayed valuable late are key sets/schema and real edges; weak-proof and missing-standard finds dried up first.

Caveat: the last two windows are shaped by the 17:25 PRIOR/EDGE gate (which refused new hunts) and by Noema re-issuing 11 reviews as accepts, so the final zero partly measures what reviewers were allowed to write, not only what exists. The parked list in §2 is the check on that: it still holds an estimated 50 above-bar lines.


## 6. Stop signal (proposal — Ravi's supervisor call per Hadi 18:25)

**Proposed signal.** The set is converged, and goes to Hadi with the proposed standards, when all three hold:
1. **Review pass:** every type's latest verdict by its assigned reviewer is at the current version, and across the last full pass no change line scores ≥ 9 (`review_check.py` RISK_BAR).
2. **Falling returns:** above-bar share of change lines has been under 15% for two consecutive rounds or two consecutive 30-minute windows.
3. **Parked list covered:** every above-bar line in `HARDENING.md` is either fixed or bound to a named shared plan job (H-TEXT-CANON for text forms; the standards approval for missing keys; one script plan job each for `json_checks validate`, `blend_checks`, etc.). Below-bar lines never block.

After the signal, new findings keep coming from real runs; they enter as ordinary scored change lines or plan jobs. That is expected, not a sign the stop was early.

**Does the current data meet it?**
- (1) **Met on the local tree:** 98 of 98 types accept at current version, 0 stale, 0 open change verdicts.
- (2) **Met:** 13% then 11% above bar in the last two windows with change lines, then none; Noema r12–r14 at 0%.
- (3) **Not yet met:** of about 50 above-bar parked lines (estimate), about 13 are missing-standards lines covered by the standards approval; up to about 37 (real edges 14, key sets 12, weak proof 11) are not bound to a shared plan job, and at least four are confirmed still open today (top-10 #1–#4).

**Recommendation:** the set is one short step from the signal. Triage the ~37 parked edge/key-set/weak-proof lines: fix the confirmed ones (top-10 #1, #2, #4 are small type edits; #3 is a script plan job), bind the rest to named plan jobs, run that one fix-and-recheck round, then send the set to Hadi. That round should take one sprint, not another open-ended review cycle.

## 7. Per-type split — DO NOW (claimed major) vs DO LATER (claimed minor) (all 98 types, accepted ones included; Hadi 18:31)

Sources: every line in `HARDENING.md` as it stood at 18:35 (now `HARDENING.archive-20261215-1835.md`) attributed to a type by its prefix or section heading, plus the change lines of each type's latest review by each reviewer. Score = class estimate (L×I table in §2), so a type's DO NOW count says where to look, not a verified defect count; each DO NOW line needs a recheck against the current type file before fixing.
**Status: every open line below is a reviewer-side score only (class estimate by Ravi's worker on the reviewer's behalf), awaiting the owner's reply** under the agreed-severity flow (Hadi 18:33; README, `dispute_state.py`). DO NOW = reviewer claims major; DO LATER = reviewer claims minor, parked provisionally. Nothing here is agreed until the owner answers `agree` or `counter` with evidence.

DO LATER lines are written to `job_types/_later/<TYPE>.md` (98 files, one per type, empty ones say so). `HARDENING.md` now holds only cross-type plan jobs.

**Totals:** 227 open lines scored → **76 DO NOW** (50 from parked HARDENING lines, 26 from 13 old v1 reviews by Ravi on types since revised 5–8 versions and accepted by Noema, so likely already fixed) · **151 DO LATER** · 4 cross-type lines kept in HARDENING.

| # | type | owner | DO NOW | DO NOW classes | of which from stale v1 review | DO LATER |
|---|---|---|---|---|---|---|
| 1 | JSON-CHECK | Noema | 3 | weak proof 3 | — | 1 |
| 2 | SCHEMA-CHANGE | Noema | 3 | keys 2, missing std/script 1 | — | 0 |
| 3 | AUD-EDIT | Noema | 2 | missing std/script 1, edge 1 | — | 0 |
| 4 | BL-MATERIAL | Noema | 2 | missing std/script 1, edge 1 | — | 0 |
| 5 | LIVE-PROMOTE | Noema | 2 | weak proof 1, missing std/script 1 | — | 0 |
| 6 | MG-EFFECT | Noema | 2 | missing std/script 2 | — | 0 |
| 7 | MG-LABEL | Noema | 2 | missing std/script 1, edge 1 | — | 0 |
| 8 | OPS-PLAN-HOUR | Ravi | 2 | keys 2 | — | 3 |
| 9 | VID-FIND | Noema | 2 | missing std/script 1, edge 1 | — | 0 |
| 10 | BEAT-CREATE | Ravi | 3 | weak proof 2, edge 1 | 2 | 2 |
| 11 | UNIT-AUDIO-FEEL | Ravi | 3 | edge 2, weak proof 1 | 2 | 2 |
| 12 | UNIT-JSON | Ravi | 3 | edge 2, weak proof 1 | 2 | 2 |
| 13 | UNIT-SCORE | Ravi | 3 | keys 1, edge 1, weak proof 1 | 2 | 2 |
| 14 | AB-BUILD | Ravi | 1 | keys 1 | — | 3 |
| 15 | AD-HOC | Ravi | 1 | keys 1 | — | 4 |
| 16 | ASSET-PACK | Ravi | 1 | weak proof 1 | — | 4 |
| 17 | AUD-VOICE-TAKE | Noema | 1 | missing std/script 1 | — | 2 |
| 18 | BL-ANIMATE | Noema | 1 | missing std/script 1 | — | 0 |
| 19 | BL-MODEL | Noema | 1 | weak proof 1 | — | 1 |
| 20 | JSON-REVIEW | Ravi | 1 | weak proof 1 | — | 3 |
| 21 | MG-ELEMENT | Noema | 1 | missing std/script 1 | — | 1 |
| 22 | MG-RIG | Noema | 1 | missing std/script 1 | — | 1 |
| 23 | OPS-COMMS | Ravi | 1 | keys 1 | — | 6 |
| 24 | OPS-DISPATCH | Ravi | 1 | edge 1 | — | 2 |
| 25 | OPS-INFRA-REPAIR | Noema | 1 | edge 1 | — | 0 |
| 26 | OPS-INSTANCE-CREATE | Noema | 1 | edge 1 | — | 0 |
| 27 | OPS-QUEUE-REPAIR | Ravi | 1 | edge 1 | — | 4 |
| 28 | OPS-SELF-MAINT | Noema | 1 | edge 1 | — | 1 |
| 29 | OPS-TLDR | Noema | 1 | weak proof 1 | — | 1 |
| 30 | PDF-APPLY | Noema | 1 | edge 1 | — | 1 |
| 31 | PDF-RAISE10 | Ravi | 1 | keys 1 | — | 2 |
| 32 | PUBLISH-PACK | Noema | 1 | missing std/script 1 | — | 1 |
| 33 | REV-CUT-CHECK | Ravi | 1 | edge 1 | — | 4 |
| 34 | REV-FRAME-PROOF | Ravi | 1 | weak proof 1 | — | 3 |
| 35 | SCHEMA-MIGRATE | Noema | 1 | keys 1 | — | 0 |
| 36 | UNIT-APPLY | Noema | 1 | keys 1 | — | 2 |
| 37 | UNIT-AUDIO-POLISH | Noema | 1 | keys 1 | — | 0 |
| 38 | UNIT-FILL-PDF | Noema | 1 | edge 1 | — | 0 |
| 39 | UNIT-SYNC-PDF | Noema | 1 | weak proof 1 | — | 0 |
| 40 | BEAT-AUDIO-LINK | Ravi | 2 | edge 1, weak proof 1 | 2 | 0 |
| 41 | BEAT-CHOREO-ADD | Ravi | 2 | edge 1, weak proof 1 | 2 | 2 |
| 42 | BEAT-VISUAL-ADD | Ravi | 2 | edge 1, weak proof 1 | 2 | 5 |
| 43 | SCENE-FILL | Ravi | 2 | edge 1, weak proof 1 | 2 | 4 |
| 44 | UNIT-AUDIO-PASS | Ravi | 2 | edge 1, weak proof 1 | 2 | 3 |
| 45 | UNIT-CREATE | Ravi | 2 | weak proof 1, edge 1 | 2 | 0 |
| 46 | UNIT-FINAL100 | Ravi | 2 | edge 1, weak proof 1 | 2 | 2 |
| 47 | UNIT-STAMP80 | Ravi | 2 | edge 1, weak proof 1 | 2 | 0 |
| 48 | VIDEO-CREATE | Ravi | 2 | edge 1, weak proof 1 | 2 | 1 |
| 49 | AB-FORK | Noema | 0 | — | — | 0 |
| 50 | AB-PICK | Ravi | 0 | — | — | 4 |
| 51 | AB-RETIRE | Noema | 0 | — | — | 1 |
| 52 | AB-SPEC | Noema | 0 | — | — | 0 |
| 53 | ASSET-PACK-REVIEW | Noema | 0 | — | — | 1 |
| 54 | ASSET-PLAN | Ravi | 0 | — | — | 5 |
| 55 | ASSET-REGISTER | Noema | 0 | — | — | 2 |
| 56 | ASSET-RELINK | Ravi | 0 | — | — | 5 |
| 57 | AUD-EAR-VERDICT | Ravi | 0 | — | — | 0 |
| 58 | AUD-MUSIC-FIND | Ravi | 0 | — | — | 0 |
| 59 | AUD-SFX-FIND | Ravi | 0 | — | — | 3 |
| 60 | AUD-WORD-ONSETS | Noema | 0 | — | — | 1 |
| 61 | BEAT-TEXT-FILL | Noema | 0 | — | — | 1 |
| 62 | BL-LIGHT-CAMERA | Ravi | 0 | — | — | 2 |
| 63 | BL-STILL | Noema | 0 | — | — | 1 |
| 64 | CAPTURE-JOIN | Noema | 0 | — | — | 0 |
| 65 | CAPTURE-UNIT | Noema | 0 | — | — | 0 |
| 66 | DATA-FIND | Noema | 0 | — | — | 1 |
| 67 | FINAL-CAPTURE | Noema | 0 | — | — | 1 |
| 68 | IMG-EDIT | Noema | 0 | — | — | 2 |
| 69 | IMG-FIND | Ravi | 0 | — | — | 0 |
| 70 | IMG-GENERATE | Ravi | 0 | — | — | 4 |
| 71 | OPS-CONDENSE | Ravi | 0 | — | — | 5 |
| 72 | OPS-LIAISON-SWEEP | Noema | 0 | — | — | 1 |
| 73 | OPS-MANIFESTO | Ravi | 0 | — | — | 2 |
| 74 | OPS-PLAN-DAY | Noema | 0 | — | — | 2 |
| 75 | PDF-ASSEMBLE | Noema | 0 | — | — | 1 |
| 76 | PDF-FINAL100 | Ravi | 0 | — | — | 8 |
| 77 | PDF-FRESH-CHECK | Ravi | 0 | — | — | 3 |
| 78 | PDF-LEGIBILITY | Noema | 0 | — | — | 1 |
| 79 | PDF-PANEL-IMAGE | Noema | 0 | — | — | 0 |
| 80 | PDF-SEG-CONTEXT | Noema | 0 | — | — | 0 |
| 81 | PDF-SEG-DRAFT | Noema | 0 | — | — | 0 |
| 82 | PDF-SEG-IMAGE | Noema | 0 | — | — | 1 |
| 83 | PDF-SEGMENT | Ravi | 0 | — | — | 0 |
| 84 | PDF-STAMP80 | Ravi | 0 | — | — | 0 |
| 85 | REV-CHECK-ALL | Noema | 0 | — | — | 0 |
| 86 | REV-GATE-BUILD | Ravi | 0 | — | — | 0 |
| 87 | REV-PHONE-WATCH | Noema | 0 | — | — | 0 |
| 88 | REV-ROW | Ravi | 0 | — | — | 1 |
| 89 | REV-SAMPLE | Noema | 0 | — | — | 1 |
| 90 | RUNTIME-TRIM | Noema | 0 | — | — | 1 |
| 91 | SCENE-CREATE | Noema | 0 | — | — | 1 |
| 92 | SCHEMA-DIAGNOSE | Ravi | 0 | — | — | 0 |
| 93 | SYS-LENS | Ravi | 0 | — | — | 0 |
| 94 | TX-AMEND | Noema | 0 | — | — | 1 |
| 95 | UNIT-PDF | Ravi | 0 | — | — | 4 |
| 96 | UNIT-TRANSITION | Noema | 0 | — | — | 2 |
| 97 | VID-BLENDER-RENDER | Ravi | 0 | — | — | 6 |
| 98 | VID-EDIT | Ravi | 0 | — | — | 1 |

**Types that still need real fixes (≥1 DO NOW line from a current source): 39 of 98.** Types with DO NOW only from the stale v1 reviews: 9. Types with no DO NOW line: 50.

### DO NOW lines by type (verbatim, for the owner fix round)

**JSON-CHECK** (Noema)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L39: JSON-CHECK v4 — bound/empty_play write fixed /tmp/jsoncheck-*.json paths; two parallel checkers clobber each other; use mktemp -d per run (ravi-rev-2, 2026-12-15 15:00)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L41: JSON-CHECK v4 — empty_play resolves plans/context/compartment_player.js relative to cwd (working tree), not the player blob at submitted_sha; pin the player sha too (ravi-rev-2, 2026-12-15 15:00)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L76: JSON-CHECK v5 — bound --unit-id resolves the config entry to the target file but never compares the unit file's own unit.id: a unit with id u2 under config entry u1 passes bound exit 0 and empty-play exit 0 (planted 2026-12-15 tldr1511-rev3, scratch sha 3d6a3f34); add id equality to container_checks

**SCHEMA-CHANGE** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L12: SCHEMA-CHANGE v5 — structural validation still HELD: json_checks validate mode missing (exit 2); plan job to build it with planted selftest, then add new-shape pass / old-shape refuse by structure (ravi-rev-2, 2026-12-15 14:56)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L11: SCHEMA-CHANGE v5 — context says "Estimate split to 10/bucket 10/kill 20" but front matter is 18/20/40; make them agree (ravi-rev-2, 2026-12-15 14:56)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L13: SCHEMA-CHANGE v5 — migration_plan instances are checked to exist, not compared to the SCHEMA-DIAGNOSE instance count/delta record; bind count to the diagnose output (ravi-rev-2, 2026-12-15 14:56)

**AUD-EDIT** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L9: AUD-EDIT v4 — add standards keys take_lufs, take_tp_max, delta_threshold_s to audio group (Ravi-owned; every AUD-EDIT instance is HELD at mint until they exist) (ravi-rev-4, 2026-12-15 14:55)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L10: AUD-EDIT v4 — deliverable 4 dependents test matches ONSETS/AUDIO-LINK by substring; bind to the actual invalidated instance ids from jobs.py invalidate output (ravi-rev-4, 2026-12-15 14:55)

**BL-MATERIAL** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L16: BL-MATERIAL v5 — add a visual colour-management standard key (e.g. colour_standard) to STANDARDS.draft.json; none exists, so every instance stops at mint (ravi-rev-3, 2026-12-15 14:57)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L17: BL-MATERIAL v5 — ready_when gates only on BL-MODEL; name the texture producer type(s) (IMG-*) DONE at sha in ready_when so textures are an edge, not only an inputs line (ravi-rev-3, 2026-12-15 14:57)

**LIVE-PROMOTE** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L53: LIVE-PROMOTE v4 — structure group has no live-proof key although context says missing = STOP at mint; add the key to STANDARDS.draft.json structure (ravi-rev-2, 2026-12-15 15:02)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L52: LIVE-PROMOTE v4 — fetched_at only checked "not after now"; bound it to within the run window (>= claimed_at) so a stale record cannot seal (ravi-rev-2, 2026-12-15 15:02)

**MG-EFFECT** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L43: MG-EFFECT v4 — add visual standard keys effect_blend_allow / effect_feather_px to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 15:00)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L44: MG-EFFECT v4 — fill name pulse_spacing_min_s vs standard key pulse_min_spacing_s (V15): state the mapping in step 1 so the minter cannot miss it (ravi-rev-3, 2026-12-15 15:00)

**MG-LABEL** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L32: MG-LABEL v5 — add visual standard keys label_font/label_min_px/label_min_contrast/label_states to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:59)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L33: MG-LABEL v5 — ready_when says 'anchor elements DONE' without naming the producer types; name MG-ELEMENT/BL-MODEL (as inputs already do) and BL-STILL for scene_still (ravi-rev-3, 2026-12-15 14:59)

**OPS-PLAN-HOUR** (Ravi)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L212: OPS-PLAN-HOUR v8 — integer-minute rule covers note lane_totals spellings and every minute field (lane_totals builder:10.0/10.00/010, low_water_min 0.5, day-row estimate_minutes 5.5/999 vs catalog 5, watermarks 0.5, catalog estimated_minutes 5.0/5e0 all exit 0 re-planted wake1803) (wake1803, 2026-12-
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L240: Fractional minutes survive in adjacent fields: capacity file low_water_min 10.5 exits 0 in both checks (capacity_min/review_reserve_min/estimate_min fractional exit 1), and note lane_totals=builder:10.0 and builder:010 exit 0.

**VID-FIND** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L71: VID-FIND v5 — add visual/structure keys video_min_w/video_min_h/frame_w/frame_h/planned_min_s/planned_max_s/clip_max_bytes to STANDARDS.draft.json (absent; instances STOP/HELD at mint) (ravi-rev-3, 2026-12-15 15:04)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L72: VID-FIND v5 — ready_when still carries the MG 'placement registry|scene, never beat' line; keep only if found clips really place per scene, else drop (ravi-rev-3, 2026-12-15 15:04)

**BEAT-CREATE** (Ravi)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L177: BEAT-CREATE v9 — empty-play randomises its mutated probe documents (unit, beat, layer and word ids and the silent/pause/lead/take/offset values) instead of fixed __probe__ constants (a probe-aware echo resolving only __probe_unit__ honestly and fabricating open 0/duration 0/points {} for real units 
- [L4×I3=12] edge · _reviews/BEAT-CREATE-ravi-r1.md change line 1 [reviewed v1, type now v9: may already be fixed]: change: beat map list and allow-missing list resolved at mint, never worker-filled; a deliverable reads scene_id and state per beat; empty-play either a deliverable or out of the step; ready_when names the UNIT-CREATE instance and the locked transcript at sha
- [L3×I4=12] weak proof · _reviews/BEAT-CREATE-ravi-r1.md change line 2 [reviewed v1, type now v9: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-AUDIO-FEEL** (Ravi)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L146: UNIT-AUDIO-FEEL v8 — ready_when spells the empty silent_beats case (quoted empty or flag omitted), because ready-unit unit.json --silent-ok --take-root takes with an empty silent list consumes --take-root as the silent-ok value and exits 1 on an honest all-speech unit, while --silent-ok '' exits 0 (
- [L4×I3=12] edge · _reviews/UNIT-AUDIO-FEEL-ravi-r1.md change line 1 [reviewed v1, type now v8: may already be fixed]: change: deliverable proves only pause_after_s paths changed (diff-scope) and each pause sits in a standards range; the listen and per-change why recorded in a target file; estimate equals step sum; ready_when names the BEAT-AUDIO-LINK instances DONE at sha
- [L3×I4=12] weak proof · _reviews/UNIT-AUDIO-FEEL-ravi-r1.md change line 2 [reviewed v1, type now v8: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-JSON** (Ravi)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L155: UNIT-JSON v10 — instance_checks.py close --strict-children requires the step-3 depends_on_instances edges per child kind (terminal depends on every sibling, singleton chain order, scene/beat fan-out edges), because UNIT-FINAL100 with depends_on_instances [] beside otherwise honest children exits 0 w
- [L4×I3=12] edge · _reviews/UNIT-JSON-ravi-r1.md change line 1 [reviewed v2, type now v10: may already be fixed]: change: deliverable 1 uses children --all-done --expect-types naming every child type, deliverable 2 ties stage 100 to the UNIT-FINAL100 instance and its Hadi reference, estimate equals step sum, ready_when names producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/UNIT-JSON-ravi-r1.md change line 2 [reviewed v2, type now v10: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-SCORE** (Ravi)
- [L4×I3=12] edge · _reviews/UNIT-SCORE-ravi-r1.md change line 1 [reviewed v1, type now v8: may already be fixed]: change: deliverable bounds the score 0 to 100, ties the file sha to the live sha, requires the four group subscores and the below-cut cap line, and requires each gap's fixing type to be a catalog type; estimate equals step sum; ready_when names producing instances DONE at sha and the scorer differs 
- [L3×I4=12] weak proof · _reviews/UNIT-SCORE-ravi-r1.md change line 2 [reviewed v1, type now v8: may already be fixed]: change: hq note test -s with non-whitespace content
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L158: UNIT-SCORE v8 — score_check.py unit binding refuses a unit file whose id and unit_id disagree, because a unit file with id unit-01 beside unit_id unit-99 exits 0 against --unit-id unit-01, so the second identity field is read by nobody (noema queueR53, 2026-12-15)

**AB-BUILD** (Ravi)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L139: AB-BUILD v10 — ab_checks.py build refuses a fork path or child target_files naming, by canonical resolved path, the spec file, build record, any score record or any child instance file (base and other forks already refuse), and requires target_files to be a list of strings, because a child targeting

**AD-HOC** (Ravi)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L101: AD-HOC v8 — json_checks.py claimed-head refuses unparseable front matter instead of swallowing the YAML compose failure, detects duplicate keys by resolved YAML scalar identity (scope {true: first, 1: second}), and binds claimed_by/claimed_at to the claim commit that introduces claimed_head (noema q

**ASSET-PACK** (Ravi)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L173: ASSET-PACK v11 — asset-note requires exactly one positive result line and accepts CRLF endings (note with no result line exits 0, honest CRLF note exits 3 as whitespace-only) (queueR55, 2026-12-15)

**AUD-VOICE-TAKE** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L19: AUD-VOICE-TAKE v4 — add standards key tts_tool to the D2 standards-keys job alongside take_lufs/take_tp_max (ravi-rev-4, 2026-12-15 14:57)

**BL-ANIMATE** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L6: BL-ANIMATE v5 — add visual standard action_min_max_delta to STANDARDS.draft.json (named by ready_when; absent today, so every instance HELDs at mint) (ravi-rev-3, 2026-12-15 19:55)

**BL-MODEL** (Noema)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L22: BL-MODEL v5 — found branch checks licence_name non-empty only; bind it to the S4 licence_allow list (provenance --licences) (ravi-rev-3, 2026-12-15 14:57)

**JSON-REVIEW** (Ravi)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L182: JSON-REVIEW v6 — json_review_check verdict refuses non-canonical scene and beat ids (leading/trailing whitespace or format characters) and duplicate standards id entries inside a group (r7 holes, padded scene ids and duplicate T1 entries passed exit 0) (queueR55, 2026-12-15)

**MG-ELEMENT** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L27: MG-ELEMENT v5 — add visual standard keys vector_format and vector_stroke_min_frac to STANDARDS.draft.json (named by ready_when, absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:58)

**MG-RIG** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L34: MG-RIG v5 — add visual standard keys rig_arrow_count (machine form of V1, 13) / rig_labels_early / rig_labels_later to STANDARDS.draft.json (absent, so every instance stops at mint) (ravi-rev-3, 2026-12-15 14:59)

**OPS-COMMS** (Ravi)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L199: OPS-COMMS v7 — comms and note parsers accept a BOM honest shape, because the honest answer and honest submit note with a leading BOM are refused exit 1 re-planted queueR56 while the honest CRLF answer and submit note exit 0 (queueR56, 2026-12-15)

**OPS-DISPATCH** (Ravi)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L87: OPS-DISPATCH v7 — queue join refuses a second front-matter block in a queued instance; A-1 with trailing block lifecycle CLAIMED/claimed_by someone exits [0,0] as clean CLAIMABLE (noema wake1723, 2026-12-15 17:32)

**OPS-INFRA-REPAIR** (Noema)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L61: OPS-INFRA-REPAIR v4 — the builtin refusal blocks only literal true/false; ':' / 'exit 0' / 'test 1' pass if a producer records them; refuse probe_cmd that does not reference a repaired_files path or tool (ravi-rev-4, 2026-12-15 15:04)

**OPS-INSTANCE-CREATE** (Noema)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L60: OPS-INSTANCE-CREATE v4 — invalidated[] completeness: compare the record against jobs.py invalidate output (or instance files now INVALIDATED) so an empty list after a source change refuses (ravi-rev-4, 2026-12-15 15:03)

**OPS-QUEUE-REPAIR** (Ravi)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L123: OPS-QUEUE-REPAIR v7 — queue-repair refuses second front-matter block in stuck instance; trailing lifecycle DONE/approved true block in before-copy and repaired instance exits 0 (noema queueR52/wake1733, 2026-12-15)

**OPS-SELF-MAINT** (Noema)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L74: OPS-SELF-MAINT v4 — record producer kind (superseding ruling vs new rule) so "removed[] non-empty for superseding ruling" becomes a jq test, not step prose (ravi-rev-4, 2026-12-15 15:06)

**OPS-TLDR** (Noema)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L49: OPS-TLDR v5 — deliverable 2 note test is only non-empty; bind note instance line like other types (ravi-rev-4, 2026-12-15 15:01)

**PDF-APPLY** (Noema)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L30: PDF-APPLY v5 — bind allowed_pages to the feedback item's page(s) once PDF-STAMP80 records a structured item→page field (r4 change 1, no producer field yet) (ravi-rev-1, 2026-12-15 14:59)

**PDF-RAISE10** (Ravi)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L107: PDF-RAISE10 v7 — pdf_raise10_check.py score enforces an exact consolidation key set at top level and per item and binds reserved-item fields and item page fields between source and new (top-level score 999/approved/verdict, item hadi_score 100, fresh_check evidence pass, moved/removed item pages all

**PUBLISH-PACK** (Noema)
- [L5×I3=15] missing std/script · _plan_jobs/HARDENING.archive-20261215-1835.md#L58: PUBLISH-PACK v6 — context names structure standard S6 (repo licence) but STANDARDS.draft.json has only S1–S5; add S6 {key licence_line} to the structure group or every instance HELDs at mint (ravi-rev-2, 2026-12-15 15:03)

**REV-CUT-CHECK** (Ravi)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L259: Not counted: resolve.beat_ids covering a superset "b1,b2,b3" exit 0 — instance_fill asks for coverage of the span, so a producer covering more beats than the pinned span is legitimate; and duration pins of 100000 exit 0 by stated design (mint-asserted reviewer-only).

**REV-FRAME-PROOF** (Ravi)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L169: REV-FRAME-PROOF v7 — honest CRLF proof and submit note seal instead of refusing as empty (CRLF proof exit 3 asset_id not found, CRLF note exit 3 missing/empty) (queueR55, 2026-12-15)

**SCHEMA-MIGRATE** (Noema)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L64: SCHEMA-MIGRATE: survived[] contents unverified; changed value laundered via same-path drop+add; drops/additions naming nonexistent paths pass.

**UNIT-APPLY** (Noema)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L46: UNIT-APPLY v5 — Failure section says "Kill at 10 min" while front matter kill_at_minutes is 20; align (ravi-rev-2, 2026-12-15 15:01)

**UNIT-AUDIO-POLISH** (Noema)
- [L3×I3=9] keys · _plan_jobs/HARDENING.archive-20261215-1835.md#L68: UNIT-AUDIO-POLISH: duplicate pause records pass; float equality refuses rounded records; extra record fields allowed.

**UNIT-FILL-PDF** (Noema)
- [L4×I3=12] edge · _plan_jobs/HARDENING.archive-20261215-1835.md#L18: UNIT-FILL-PDF v5 — CROSS-TYPE scene key schema conflict with SCENE-CREATE v5: SCENE-CREATE pins scene keys exactly {background,beat_ids,elements,id,setting,state}; UNIT-FILL-PDF writes/checks background_state, visual, placeholder_for (planted SCENE-CREATE-shaped unit → panel_fields exit 1; fill outp

**UNIT-SYNC-PDF** (Noema)
- [L3×I4=12] weak proof · _plan_jobs/HARDENING.archive-20261215-1835.md#L66: UNIT-SYNC-PDF: child_types vs child_types_json consistency; empty panels+scenes+{} map passes D1; note result unbound to diff values.

**BEAT-AUDIO-LINK** (Ravi)
- [L4×I3=12] edge · _reviews/BEAT-AUDIO-LINK-ravi-r1.md change line 1 [reviewed v1, type now v7: may already be fixed]: change: deliverable compares beat.audio sha, duration and words against the registered manifest entry; the shell-variable check is replaced by a runnable command; ready_when names the producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/BEAT-AUDIO-LINK-ravi-r1.md change line 2 [reviewed v1, type now v7: may already be fixed]: change: hq note test -s with non-whitespace content

**BEAT-CHOREO-ADD** (Ravi)
- [L4×I3=12] edge · _reviews/BEAT-CHOREO-ADD-ravi-r1.md change line 1 [reviewed v1, type now v8: may already be fixed]: change: deliverable reads the choreo item and proves target element on this beat, anchor word in this beat, off and duration names in standards, pulse spacing at least the standard minimum, and only this path changed (diff-scope); estimate equals step sum; ready_when names producing instances DONE a
- [L3×I4=12] weak proof · _reviews/BEAT-CHOREO-ADD-ravi-r1.md change line 2 [reviewed v1, type now v8: may already be fixed]: change: hq note test -s with non-whitespace content

**BEAT-VISUAL-ADD** (Ravi)
- [L4×I3=12] edge · _reviews/BEAT-VISUAL-ADD-ravi-r1.md change line 1 [reviewed v1, type now v9: may already be fixed]: change: deliverable reads the element and proves asset pointer registered, anchor word in this beat, offset name in standards, and only this path changed (diff-scope); estimate equals step sum; ready_when names producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/BEAT-VISUAL-ADD-ravi-r1.md change line 2 [reviewed v1, type now v9: may already be fixed]: change: hq note test -s with non-whitespace content

**SCENE-FILL** (Ravi)
- [L4×I3=12] edge · _reviews/SCENE-FILL-ravi-r1.md change line 1 [reviewed v1, type now v7: may already be fixed]: change: deliverable reads the scene and proves contiguous range, scene_id on exactly those beats, anchors inside the range, background pointer registered or visible false, and only the named paths changed (diff-scope); ready_when names producing instances DONE at sha and a runnable pdfscore test
- [L3×I4=12] weak proof · _reviews/SCENE-FILL-ravi-r1.md change line 2 [reviewed v1, type now v7: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-AUDIO-PASS** (Ravi)
- [L4×I3=12] edge · _reviews/UNIT-AUDIO-PASS-ravi-r1.md change line 1 [reviewed v1, type now v7: may already be fixed]: change: children check uses --expect-types with the audio-line child types; a deliverable proves the staging head carries this unit and plays; ready_when names the producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/UNIT-AUDIO-PASS-ravi-r1.md change line 2 [reviewed v1, type now v7: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-CREATE** (Ravi)
- [L3×I4=12] weak proof · _reviews/UNIT-CREATE-ravi-r1.md change line 1 [reviewed v1, type now v8: may already be fixed]: change: allow-missing list resolved at mint from the video plan, never worker-filled; pointer uniqueness checked; title and pause plan read by a deliverable; empty-play either a deliverable or out of the step
- [L4×I3=12] edge · _reviews/UNIT-CREATE-ravi-r1.md change line 2 [reviewed v1, type now v8: may already be fixed]: change: hq note test -s with non-whitespace content; ready_when names the VIDEO-CREATE instance DONE at sha

**UNIT-FINAL100** (Ravi)
- [L4×I3=12] edge · _reviews/UNIT-FINAL100-ravi-r1.md change line 1 [reviewed v1, type now v6: may already be fixed]: change: deliverable ties stage, sha, locked and hadi_ref to Hadi's message and the UNIT-SCORE instance, HELD-on-Hadi state excludes his wait from the kill clock, estimate equals step sum, ready_when names producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/UNIT-FINAL100-ravi-r1.md change line 2 [reviewed v1, type now v6: may already be fixed]: change: hq note test -s with non-whitespace content

**UNIT-STAMP80** (Ravi)
- [L4×I3=12] edge · _reviews/UNIT-STAMP80-ravi-r1.md change line 1 [reviewed v1, type now v5: may already be fixed]: change: deliverable ties stage, sha, score and hadi_ref to the UNIT-SCORE instance and Hadi's message, HELD-on-Hadi state excludes his wait from the kill clock, below-80 path names the outcome and the UNIT-APPLY minter, ready_when names producing instances DONE at sha
- [L3×I4=12] weak proof · _reviews/UNIT-STAMP80-ravi-r1.md change line 2 [reviewed v1, type now v5: may already be fixed]: change: hq note test -s with non-whitespace content

**VIDEO-CREATE** (Ravi)
- [L4×I3=12] edge · _reviews/VIDEO-CREATE-ravi-r1.md change line 1 [reviewed v1, type now v9: may already be fixed]: change: deliverable proves the four standards groups present with named offsets, schema version current, empty-play result recorded, and no existing video.json overwritten; ready_when names the config at sha
- [L3×I4=12] weak proof · _reviews/VIDEO-CREATE-ravi-r1.md change line 2 [reviewed v1, type now v9: may already be fixed]: change: hq note test -s with non-whitespace content

