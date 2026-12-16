# NUMBERS AUDIT, 2026-12-15 (read-only)

Why: Hadi 2026-12-15 20:55, "I don't want arbitrary constraints… I want rational constraints". AGENTS.md rule: every number that decides a job names its reason (a Hadi ruling, approved-unit evidence, the kill rule, or a measurement). A number with no source gets flagged here, then justified or removed. **No value was changed by this audit.** Sources: `context/STANDARDS.draft.json` and `job_types/pdf/*.md` as of fresh `muse/sz-jobs` 55b97808, which includes PDF-SEGMENT v12, commit bfc0ecbb.

Source codes: HADI = Hadi ruling with date · EVIDENCE = approved Units 1–5 · KILL = kill rule (Hadi 2026-12-15 01:35: bucket 5/10/20/30/60, kill at 2×) · MEASUREMENT = measured on real files · EXTERNAL = outside standard (WCAG, GitHub) · PARTIAL = part Hadi, part invented · WEAK = taken from a review test fixture, not real files · NONE = no stated reason (proposed by Ravi, "revertible") · CONTRADICTED = the evidence named does not support it · STALE = the basis has since changed.

## 1. Headline

- Standards draft: 51 numeric entries (caps, floors, ranges, counts). **34 are NONE.** 6 are Hadi, 2 external, 1 measured, 2 partial, 3 weak, 1 contradicted (V7), 1 unverified (V8), 1 Ravi rule (S12). One more non-numeric value is stale (S15).
- PDF types: all 13 time numbers (estimate → bucket → kill) follow the kill rule, but **every estimate is a guess until it is measured**. Job 1 PDF-SEGMENT and job 2 PDF-SEG-CONTEXT now have first-run times, which should replace their estimates. Other count and threshold numbers in the PDF types that have no source: 400 words a minute, max 12 panels per segment, 1/5 sample tolerance, at least 3 distinct words, ≥20 characters, render width 360–430 px, −40 dBFS.
- **Layout decides story structure, today, in two places** (section 3): V7 `panels_per_page`=4 caps the number of pictures a scene can hold, because a segment is also a scene. The "one page per segment" assumption also makes the PDF page the unit of story.

## 2. STANDARDS.draft.json, every keyed entry

Kind: cap = upper limit · floor = lower limit · range · count/target · identity = a name or path, not a decision number (listed for completeness).

| id | key | value | kind | source | flag | note |
|---|---|---|---|---|---|---|
| A5 | `music_min_seconds` | `120` | floor | NONE | **FLAG** | "needs a loopable body" is a reason for a floor, not for 120 |
| A6 | `sfx_max_seconds` | `5` | cap | NONE | **FLAG** |  |
| A8 | `audio_min_mean_db` | `-45` | floor | NONE | **FLAG** | also conflicts: PDF-STAMP80 hard-codes -40 dBFS for the same "not silent" test |
| A10 | `found_audio_lufs` | `[-30, -8]` | range | NONE | **FLAG** |  |
| A11 | `found_audio_tp_max` | `0` | cap | NONE | **FLAG** | 0 dBTP = digital clipping point; defensible as physics, but unstated |
| A12 | `pause_after_range_s` | `[0.0, 2.0]` | range | NONE | **FLAG** | decides pacing; Hadi-taste territory |
| A13 | `current_voice` | `"ravi-tts"` | identity | HADI |  | A1 Hadi 2026-12-13 (not a number) |
| A14 | `sfx_min_seconds` | `0.2` | floor | NONE | **FLAG** |  |
| A15 | `sfx_leading_silence_max_s` | `0.05` | cap | NONE | **FLAG** |  |
| A16 | `music_max_seconds` | `1500` | cap | PARTIAL | **FLAG** | ~20:00 runtime target is Hadi; the +25% headroom is not |
| A17 | `take_lufs` | `[-24, -22]` | range | PARTIAL | **FLAG** | centre -23 LUFS is Hadi A4; the ±1 LU band is not |
| A18 | `take_tp_max` | `-1.0` | cap | HADI |  | Hadi A4 peak -1 dBTP |
| A19 | `delta_threshold_s` | `0.05` | floor | NONE | **FLAG** |  |
| A20 | `tts_tool` | `"/opt/hatch/bin/tts"` | identity | HADI |  | A1 (a path, not a number) |
| A21 | `onset_min_confidence` | `0.6` | floor | NONE | **FLAG** |  |
| A22 | `voice_note_dir` | `"~/workspace/your_files/voice"` | identity | HADI |  | a path |
| A23 | `sfx_internal_silence_max_s` | `0.5` | cap | NONE | **FLAG** | value chosen to refuse one review fixture |
| A24 | `sfx_internal_silence_total_max_s` | `0.5` | cap | NONE | **FLAG** | value chosen to refuse one review fixture |
| A25 | `sfx_trailing_silence_max_s` | `0.05` | cap | WEAK | **FLAG** | copied from a review fixture, not from real files |
| A26 | `sfx_onset_below_peak_db` | `30` | threshold | WEAK | **FLAG** | copied from a review fixture, not from real files |
| V7 | `panels_per_page` | `4` | cap | CONTRADICTED | **FLAG** | see section 3: Hadi 2026-12-12 named 2×2 "or another standard arrangement"; approved Unit 2 p3 has 5 panels, Unit 5 is 2 per page |
| V8 | `image_min_px` | `[1920, 1080]` | floor | SYSTEM? | **FLAG** | render frame size; verify against compiler frame before calling it grounded |
| V9 | `image_provenance_keys` | `"prompt,model,seed_or_id,plan_row,cite"` | identity | NONE | **FLAG** | key list, not a number |
| V10 | `image_min_std` | `12` | floor | NONE | **FLAG** |  |
| V11 | `video_check_samples` | `8` | count | NONE | **FLAG** |  |
| V12 | `render_ref_min_ssim` | `0.6` | floor | NONE | **FLAG** |  |
| V13 | `edit_segment_min_ssim` | `0.95` | floor | MEASUREMENT |  | re-encode measured 0.997 vs 2× speed 0.84–0.89; 0.95 sits between |
| V14 | `render_min_samples` | `64` | floor | NONE | **FLAG** |  |
| V15 | `pulse_min_spacing_s` | `0.5` | floor | HADI |  | V3 Hadi: pulses at least 0.5 s apart |
| V16 | `pulse_duration_s` | `0.4` | cap | NONE | **FLAG** |  |
| V17 | `panel_min_score` | `70` | floor | NONE | **FLAG** |  |
| V18 | `action_min_max_delta` | `0.05` | floor | NONE | **FLAG** |  |
| V19 | `vector_format` | `"svg"` | identity | NONE | **FLAG** | format, not a number |
| V20 | `vector_stroke_min_frac` | `0.004` | floor | NONE | **FLAG** |  |
| V21 | `label_font` | `"Lexend"` | identity | TASTE |  | font = Hadi taste call, flagged as such |
| V22 | `label_min_px` | `36` | floor | NONE | **FLAG** |  |
| V23 | `label_min_contrast` | `4.5` | floor | EXTERNAL |  | WCAG AA contrast 4.5:1 |
| V24 | `label_states` | `["hidden", "in", "shown", "out"]` | identity | NONE | **FLAG** | state names |
| V25 | `rig_arrow_count` | `13` | count | HADI |  | V1 13 arrows, Hadi 2026-12-11 |
| V26 | `rig_labels_early` | `13` | count | HADI |  | V1 |
| V27 | `rig_labels_later` | `[5, 8]` | range | HADI |  | V1 5–8 |
| V28 | `effect_blend_allow` | `["normal", "screen", "add"]` | identity | NONE | **FLAG** |  |
| V29 | `effect_feather_px` | `[0, 24]` | range | NONE | **FLAG** |  |
| V30 | `video_min_w` | `1280` | floor | NONE | **FLAG** |  |
| V31 | `video_min_h` | `720` | floor | NONE | **FLAG** |  |
| V32 | `frame_w` | `1920` | identity | DERIVED |  | from V8 (itself unverified) |
| V33 | `frame_h` | `1080` | identity | DERIVED |  | from V8 |
| V34 | `planned_min_s` | `2` | floor | NONE | **FLAG** |  |
| V35 | `planned_max_s` | `20` | cap | NONE | **FLAG** | caps a found clip at 20 s: can decide how a beat is visualised |
| V36 | `anchor_off_max_s` | `30` | cap | NONE | **FLAG** |  |
| V37 | `colour_standard` | `"sRGB/AgX/None"` | identity | SYSTEM |  | Blender 4.2 default view transform |
| S4 | `licence_allow` | `"cc0,cc-by,cc-by-sa,pixabay,mixkit"` | identity | NONE | **FLAG** | licence list; Hadi licence ruling S6 covers our output, not inputs |
| S5 | `found_provenance_keys` | `"source_url,author,licence_name,licen…` | identity | REVIEW |  | Noema review: link alone is not proof |
| S6 | `repo_licence` | `"content CC BY-NC-SA 4.0 (credit Hado…` | identity | HADI |  | Hadi 2026-12-13 21:54 |
| S7 | `clip_max_bytes` | `52428800` | cap | EXTERNAL |  | GitHub warns above 50 MB (blocks at 100 MB) |
| S8 | `live_budget_bytes` | `209715200` | cap | NONE | **FLAG** | 200 MB budget for the live branch |
| S9 | `pdf_build_entries` | `["<named at plan: the unit-PDF build …` | identity | PLACEHOLDER |  |  |
| S10 | `fresh_standard_weight` | `1` | weight | NONE | **FLAG** |  |
| S11 | `report_tier_minimal_max_lines` | `3` | cap | NONE | **FLAG** |  |
| S12 | `report_tier_standard_max_lines` | `6` | cap | RAVI-RULE | **FLAG** | Ravi dashboard cron rule ≤6 lines, not Hadi |
| S13 | `report_tier_full_max_lines` | `12` | cap | NONE | **FLAG** |  |
| S14 | `chart_columns` | `2` | count | HADI |  | Hadi 2026-12-14 two columns |
| S15 | `chart_phone_width_px` | `1380` | identity | STALE | **FLAG** | 1380 = an old dashboard width; Hadi 2026-12-15 18:53 fixed the canvas at 1800×3360 |
| S16 | `pdf_raise_min` | `5` | floor | NONE | **FLAG** | Hadi said "about 10 points" per raise (2026-12-14); 5 as the minimum is not his |
| S17 | `pdf_raise_max_changes` | `10` | cap | NONE | **FLAG** |  |
| S18 | `pdf_raise_floor` | `60` | floor | NONE | **FLAG** | decides when a PDF goes back to drafting |
| S19 | `pdf_page_changed_frac_min` | `0.005` | floor | WEAK | **FLAG** | magnitude from one review diff |
| S20 | `live_proof` | `["served_sha_equals_reviewed", "live_…` | identity | SYSTEM |  | list of proofs, not a number |

The prose rules T1–T4, A1–A4, V1–V6 and S1–S3 are Hadi rulings by construction. V5's "at most two balloons per panel" is Hadi 2026-12-12 12:45 (MEMORY 2026-12-12).

## 3. Traced on request

### 3a. V7 `panels_per_page` = 4: what grounds it

- Hadi's words (memory 2026-12-12, correction at 12:45–12:47): layout should follow researched comic standards, *"multi-page 2×2 or another standard arrangement"*, with at most 2 balloons per panel. He named 2×2 as one example, not a rule, and never said "at most 4".
- Approved Units 1–5 (public PDFs in `shared/approved_units/`; one storyboard page sampled per unit, two for Unit 5, rendered and looked at):
  - Unit 1 v9: 7 pages; page 2 = 4 panels on a 2×2 grid. Fits.
  - Unit 2 v5: 10 pages; page 3 = **5 panels**, one large panel plus two stacked panels in the top row and two below, counted with the visual-grounding tool. **Breaks the "at most 4" cap.**
  - Unit 3 v5 p3 and Unit 4 v7 p3: 4 panels each, a mix of 2×2 and wide-plus-small layouts.
  - Unit 5 v7: 53 panels over 35 pages (MANIFEST); sampled p4 and p12 carry **2 panels per page**, each with its written description beside it. The approved format here is a 1×2 storyboard-and-text layout, not 2×2.
- **Verdict: CONTRADICTED as written.** The source line "unit PDF format of approved Units 1-5" does not hold: the approved units run from 2 to 5 panels a page, in several layouts. What the evidence does support is "a few panels per page, readable on a phone, standard comic arrangements". 4 is the most common count, not a ceiling Hadi set. If a cap is kept, it is a layout choice that belongs only to page assembly (PDF-SEG-IMAGE / PDF-ASSEMBLE). See 3c.

### 3b. "about 400 words a minute", PDF-SEGMENT v12 line 75 (step 2)

- Text: "(2 min; sized for one unit, about 400 words a minute; a transcript that does not fit means the unit is mis-sized: seal BLOCKED with the word count)".
- **Source: NONE.** No Hadi ruling, no measurement. It governs only the *worker's reading time* for step 2. It is not narration speed (narration runs around 150 wpm) and has nothing to do with story.
- It is also wrong for the real units. Locked transcript word counts: U3 647, U4 391, U5 1058, U6 542, U7 843, U8 1134, U9 507, U10 997, U11 626, U12 1086, U13 1073, U14 644. At 400 wpm, U5, U8, U10, U12 and U13 take 2.5–2.8 min, over the 2-min step. Read literally, the step would call these locked, Hadi-approved units "mis-sized" and BLOCK them. That is a time estimate deciding story structure.
- Rational replacement: the step time should come from the measured job-1 run (Unit 6, 542 words). The BLOCKED-if-too-long clause should be dropped, because transcript length is Hadi's decision, locked 2026-12-13. Overruns go through the kill rule (20 min) instead.

### 3c. Scene/page coupling: does 4 panels per page cap a scene?

The chain, with exact lines in fresh git 55b97808:
1. `job_types/pdf/PDF-SEGMENT.md` L3/L60, title: "Split a unit's locked transcript into **page-sized** segments".
2. `job_types/pdf/PDF-SEGMENT.md` L76 (step 3): "inside each segment name **1..panels_per_page panels** in beat order … **a beat that changes the picture starts a new panel**".
3. `core/jobs/pdf_segment_check.py` L236: `if cap is not None and len(panels) > cap: errs.append(f"{tag}: {len(panels)} panels > {cap}")`, with cap = V7 = 4 (L140–150; missing = STOP).
4. `job_types/pdf/UNIT-PDF.md` L17 (inputs): "segments.json … its segment count is the expected scene count — **one scene per segment**". L18 (output): "one `scene: <scene_id>` line per segment (scene count = segments.json segment count …)". L88 enforces it with `pdf_checks.py scene-lines --expect-count-from segments.json`.
5. `job_types/json/SCENE-CREATE.md` L13/L18: a scene's `beat_ids` = "PDF-SEGMENT segments.json segment beat run". The scene in the unit JSON is exactly the segment. `PDF-APPLY.md` L18 also keeps "its segment scene ids … the scene list to preserve".
6. `job_types/pdf/PDF-SEG-DRAFT.md` L63: STOP if a segment has ">12" panels ("segment too large for 7-min step"). That is a second, inconsistent cap, unreachable while V7=4.

**Verdict: YES. The layout number decides story structure.** A scene in the unit JSON can hold at most `panels_per_page` = 4 distinct pictures. It has no strict beat cap, since beats that share a picture are merged into one panel, but every picture change is a new panel. So a scene of continuous action with 5+ visual changes cannot exist; the checker forces it to split into two scenes at a sentence end. Ravi's job-1 run already hit the cap (one segment at 4 panels). Approved Unit 5 (53 panels) would need ≥14 scenes, purely from page geometry. This breaks Hadi 2026-12-15 20:55, "A layout number must never decide story structure".

Objectively correct shape (proposal only, nothing changed). A segment/scene is a story unit: a meaning turn at a sentence end, with any number of panels. Page breaks are layout, computed at page assembly (PDF-SEG-IMAGE L63 already places panels `panels_per_page` at a time across pages). So PDF-SEGMENT should drop the per-segment `panels_per_page` cap (step 3 and checker L236), and the title should change from "page-sized" to "scene-sized". PDF-SEG-DRAFT's >12 then becomes the only size guard, and it is a time guard (the kill rule): a segment too big for one draft splits into draft *jobs*, not into scenes. This is a type change for Ravi to decide, and it needs Noema's cross-review.

## 4. PDF-layer types: numbers in job behaviour

### 4a. Time (estimate → bucket → kill)

| type | v | estimated_minutes | size_bucket | kill_at_minutes | source | flag |
|---|---|---|---|---|---|---|
| PDF-APPLY | 6 | 5 | 5 | 10 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-ASSEMBLE | 7 | 8 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-FINAL100 | 11 | 7 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-FRESH-CHECK | 9 | 10 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-LEGIBILITY | 6 | 5 | 5 | 10 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-PANEL-IMAGE | 7 | 4 | 5 | 10 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-RAISE10 | 7 | 10 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-SEG-CONTEXT | 8 | 7 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill; first-run minutes now measured (jobs 1–2): replace the estimate | measure-in |
| PDF-SEG-DRAFT | 5 | 9 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-SEG-IMAGE | 6 | 6 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| PDF-SEGMENT | 12 | 9 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill; first-run minutes now measured (jobs 1–2): replace the estimate | measure-in |
| PDF-STAMP80 | 10 | 6 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |
| UNIT-PDF | 10 | 10 | 10 | 20 | estimate (guess) → KILL rule for bucket/kill | FLAG: unmeasured |

The step-time splits inside bodies ("~1 min", "4 min", "7-min step" and so on) are guesses too. They add up to the estimate, and none is measured. The bucket and kill values correctly follow the kill rule (kill = 2× bucket). The ≤10-min instance target is Hadi 2026-12-14 23:51.

### 4b. Counts and thresholds

| where | number | kind | source | flag |
|---|---|---|---|---|
| PDF-SEGMENT L75 step 2 | about 400 words a minute; 2-min step; BLOCK if the transcript does not fit | estimate + gate | NONE (see 3b); gates locked units | **FLAG** |
| PDF-SEGMENT L76 + checker L236 | 1..`panels_per_page` panels per segment | cap | V7 (contradicted, see 3a/3c) | **FLAG** |
| PDF-SEGMENT L76/L84 | consolidation why and submit note ≥ 3 distinct words | floor | NONE (anti-empty-text guard) | **FLAG** (low stakes) |
| PDF-SEG-DRAFT L63 | STOP if segment panels > 12 ("7-min step") | cap | NONE (guessed throughput); also inconsistent with V7=4 | **FLAG** |
| PDF-SEG-IMAGE L19/L31 | 1–2 balloons per panel | cap | HADI V5 2026-12-12 |  |
| PDF-SEG-IMAGE L63, PDF-ASSEMBLE L19 | panels placed `panels_per_page` per page; page count from it | layout | V7: legitimate here (layout lives at assembly) | source of 4 still flagged |
| 7 types' review_method | sample 5 claims, pass if ≤1/5 wrong | threshold | NONE (no measured reviewer error rate) | **FLAG** |
| PDF-SEG-DRAFT / PDF-SEG-IMAGE review | sample 5 panels | count | NONE | **FLAG** |
| PDF-FRESH-CHECK review | pass if at most 1 verdict wrong | threshold | NONE | **FLAG** |
| PDF-FRESH-CHECK step 2 | per-panel note ≥ 3 distinct words; render at `pdftoppm -r 100` | floor / setting | NONE | **FLAG** (low stakes) |
| PDF-LEGIBILITY deliverables | phone render width 360–430 px | range | NONE stated (roughly common phone CSS widths, an external basis if cited) | **FLAG**: cite or justify |
| PDF-STAMP80 step 2 | voice packet mean above −40 dBFS | floor | NONE; duplicates A8 (−45) with a different value | **FLAG**: two numbers, one test |
| PDF-STAMP80 | Hadi's exact words ≥ 20 characters | floor | NONE (anti-placeholder guard) | **FLAG** (low stakes) |
| PDF-STAMP80 / PDF-FRESH-CHECK | raw ≥ 80 to bring to Hadi; shown score capped at 79 until stamped | threshold | HADI 2026-12-14 15:09 (mature to 80, checkpoint, then 99) |  |
| PDF-FINAL100 | raw ≥ 99 for the final; 100 = Hadi | threshold | HADI 2026-12-14 15:09 |  |
| PDF-RAISE10 title/ready_when | raise about 10; min `pdf_raise_min`=5, ≤10 changes, floor 60, cap 79 | target / caps | "about 10" = HADI 2026-12-14 (unit-PDF job design); 5 / 10 / 60 = NONE (S16–S18) | **FLAG** S16–S18 |
| UNIT-PDF | children each ≤10 min; unit PDF ≈ 1 h | target | HADI 2026-12-14 23:51 |  |

## 5. What to do with the flags (proposal, for Ravi; nothing applied)

1. **Decouple scene from page** (3c): the only flag where a layout number currently decides story structure. Highest priority.
2. **V7**: re-source it honestly as "layout choice at page assembly; approved units used 2–5 per page", or make it a per-unit layout standard taken from the approved PDF. It is a layout number either way, never a story cap.
3. **400 wpm and the BLOCK clause**: replace with the measured job-1 minutes and drop the length gate.
4. **Estimates**: as each job is proven in first-run testing, its measured minutes replace `estimated_minutes`, already the testing rule. Bucket and kill then follow automatically.
5. **The 34 NONE standards**: most are guards against bad files, such as silence, clipping, tiny images or broken renders. Each needs either a measurement on real accepted assets (for example the A23–A26 SFX silence bounds measured on the SFX we actually use, or V10 image_min_std on approved panels) or a named external standard (EBU R128, WCAG, GitHub). Anything that decides *story or taste* (A12 pause range, V35 20 s clip cap, V16 pulse duration, V21 font) goes to Hadi with the set, as the draft already says. The `revertible` label is not a source.
6. **Two numbers for one test**: A8 −45 dB vs PDF-STAMP80 −40 dBFS. Pick one standard key and reference it.
7. **S15 is stale**: 1380 px vs Hadi 2026-12-15 18:53, which fixed the canvas at 1800×3360.
