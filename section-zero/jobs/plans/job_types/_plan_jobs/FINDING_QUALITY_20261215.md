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

