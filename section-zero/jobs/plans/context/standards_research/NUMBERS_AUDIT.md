# NUMBERS AUDIT (standards ranges), 2026-12-16

Ravi, MAIN-1800v. Trigger: Hadi 17:59 ("stop choosing arbitrary numbers, choose ranges based on studies… start choosing ranges"). This supersedes the read-only count in `job_types/_plan_jobs/NUMBERS_AUDIT_20261215.md`; that file keeps its per-entry notes. Generator: `~/workspace/scratch/v22/audit.py`. It reads `context/STANDARDS.draft.json` (the draft that becomes `video.json` standards; `video.json` carries no separate numeric standards) and greps every written type file under `job_types/` for each standard's key or id.

Rule applied: a number that decides a job is either (a) a Hadi ruling, (b) measured on Hadi-approved evidence (U1–U5), (c) an external standard or study turned into a **range** with its unit and context, or (d) derived from one of these. Anything else is unsourced and gets researched next, in the order of how many job types it blocks. Approved pages never fail a standard: a floor is never set above what Hadi approved.

## 1. Headline

- **59 numeric standards** (58 before this job, plus the new V43).
- **Before this job: 44 / 58 unsourced** (27 with no reason, 15 tied only to a review fixture, 2 measured on a fixture rather than real files; 43 if V23, which is the WCAG AA value without saying so, is counted as sourced).
- **After this job: 38 / 59 unsourced** (25 none, 11 fixture, 2 fixture-measured), plus 1 marked **needs-measurement** (V12, literature checked, calibration owed).
- Sourced now: 6 Hadi, 4 approved-evidence, 3 derived (frame size), 1 external (V23 = WCAG AA 4.5:1), 1 partial (A17), **5 study ranges added today** (V22, V43, V10, A10, A11).
- Literal numbers inside type checks (not in standards): 15 (section 4).

## 2. What changed today (study → range)

| id | key | before | after | blocks | basis |
|---|---|---|---|---|---|
| V22 | `label_min_px` | 36 (invented) | **37**; range 37 / typical 44–50 / max 63, cap px on 1920×1080 frame, video labels only | MG-LABEL | Legge & Bigelow 2011 critical print size 0.2°; Bababekova 2011 phone distance 36 cm; BBC Subtitle Guidelines §9.2.1 (7–8% line height). Detail `V22-lettering.md` |
| V43 (new) | `pdf_lettering_min_cap_px` | (V22's 36 was misapplied to PDF pages and failed every approved page) | **9**; typical 11, approved observed 9.9–14.4, cap px with page width normalised to 1080 | PDF-LEGIBILITY (v16 mints from it) | Hadi's LETTERING_STANDARD 10 pt floor / 12 pt main; 31 approved U1–U5 pages measured; comic print 6–8 pt |
| V10 | `image_min_std` | 12, "after Noema checker break" | **12 kept**, now a point inside a measured band: min 3 (above flat + codec noise) to max_floor 31.6 (darkest approved tile) | 19 types | flat frame std ≤2–3 (8-bit quantisation 0.29 + codec noise), gradient-only 8.7; approved art tiles U1–U4 47.9–55.4 (60 tiles), U5 space panels min 31.6 (52 tiles): 2.6× margin, never above approved |
| A10 | `found_audio_lufs` | [-30, -8] invented | **[-24, -5]** | 5 types | 330,961 commercial releases: median -9.4, 75th percentile -8.0, loudest decile average -6.2 LUFS (freshlybakedstudios), so the old -8 cap refused about 1 in 4 real records; quietest legitimate genre (classical / film score) about -23 to -16; ATSC A/85 -24 |
| A11 | `found_audio_tp_max` | 0, unstated | **0 kept, sourced**: full-scale clipping boundary (ITU-R BS.1770 true peak); delivery ceiling -1 dBTP (EBU R128 v5 rec. m / AES TD1008) is enforced later via A18 | 5 types | lufsready / forasoft source tables |
| V12 | `render_ref_min_ssim` | 0.6, "after Noema review r2" | **0.6 kept, status needs-measurement** | 5 types | SSIM literature is about fidelity: JND about 0.95 (Flynn et al. 2013), 0.90–0.95 shows minor visible differences. It does not cover "same shot, new render". Calibration owed: SSIM of approved still vs re-renders of the same camera (changed samples / light) vs a different camera; the floor goes between the two distributions |

Sources and URLs for A10/A11/V10/V12:
- AES TD1008 / EBU R128 tables: https://lufsready.com/tools/loudness-targets · https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026 · https://www.pipelinevideo.com/blog/nobody-publishes-a-loudness-target/
- Commercial loudness distribution: https://freshlybakedstudios.com/blog/why-is-my-master-quieter-than-commercial-tracks · genre table https://crystalkarat.com/blog/lufs-explained
- SSIM JND: https://link.springer.com/chapter/10.1007/978-3-642-39360-0_3 · practice bands https://www.mpegflow.com/topics/quality/ssim

Caveats:
- A10 also gates SFX. SFX libraries are often peak-normalised, so the first real AUD-SFX-FIND runs must be checked against -24. If a legitimate SFX falls below it, the right fix is a separate SFX range, not a lower shared floor.
- The V10 tiles are approximate panel boxes (a 1-over-2 layout grid on each page), not exact panel crops.

## 3. Every numeric standard, ranked by job types blocked

Columns: types blocked | id | key | value | source class | types. Classes: STUDY-RANGE (today), HADI, EVIDENCE (approved U1–U5), DERIVED, EXTERNAL, PARTIAL, NEEDS-MEASUREMENT, NONE / FIXTURE/NONE / MEASURED-FIXTURE (unsourced). V22 still lists PDF-LEGIBILITY because v16's text names V22 to say it is *not* the PDF pin.

| blocks | id | key | value | class | types |
|---|---|---|---|---|---|
| 19 | V10 | `image_min_std` | `12` | STUDY-RANGE | ASSET-PACK-REVIEW, ASSET-REGISTER, BL-LIGHT-CAMERA, BL-STILL, CAPTURE-JOIN, CAPTURE-UNIT, FINAL-CAPTURE, IMG-EDIT, IMG-FIND, IMG-GENERATE, MG-EFFECT, MG-LABEL, MG-RIG, PDF-PANEL-IMAGE, PDF-SEG-IMAGE, REV-FRAME-PROOF, VID-BLENDER-RENDER, VID-EDIT, VID-FIND |
| 16 | V8 | `image_min_px` | `[1920, 1080]` | DERIVED | ASSET-ADOPT, ASSET-PACK, ASSET-PACK-REVIEW, ASSET-REGISTER, BL-STILL, CAPTURE-JOIN, CAPTURE-UNIT, IMG-EDIT, IMG-FIND, IMG-GENERATE, PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PUBLISH-PACK, RUNTIME-TRIM, UNIT-PDF, VID-BLENDER-RENDER |
| 13 | V32 | `frame_w` | `1920` | DERIVED | BL-LIGHT-CAMERA, BL-STILL, CAPTURE-JOIN, CAPTURE-UNIT, FINAL-CAPTURE, IMG-EDIT, IMG-FIND, MG-EFFECT, MG-LABEL, MG-RIG, VID-BLENDER-RENDER, VID-EDIT, VID-FIND |
| 13 | V33 | `frame_h` | `1080` | DERIVED | BL-LIGHT-CAMERA, BL-STILL, CAPTURE-JOIN, CAPTURE-UNIT, FINAL-CAPTURE, IMG-EDIT, IMG-FIND, MG-EFFECT, MG-LABEL, MG-RIG, VID-BLENDER-RENDER, VID-EDIT, VID-FIND |
| 7 | V7 | `panels_per_page` | `4` | EVIDENCE | ASSET-PLAN, PDF-ASSEMBLE, PDF-FRESH-CHECK, PDF-LEGIBILITY, PDF-SEG-CONTEXT, PDF-SEG-IMAGE, PDF-SEGMENT |
| 5 | A10 | `found_audio_lufs` | `[-24, -5]` | STUDY-RANGE | AUD-EDIT, AUD-MUSIC-FIND, AUD-SFX-FIND, CAPTURE-JOIN, CAPTURE-UNIT |
| 5 | A11 | `found_audio_tp_max` | `0` | STUDY-RANGE | AUD-EDIT, AUD-MUSIC-FIND, AUD-SFX-FIND, CAPTURE-JOIN, CAPTURE-UNIT |
| 5 | V12 | `render_ref_min_ssim` | `0.6` | NEEDS-MEASUREMENT | BL-STILL, CAPTURE-JOIN, CAPTURE-UNIT, REV-FRAME-PROOF, VID-BLENDER-RENDER |
| 4 | A8 | `audio_min_mean_db` | `-45` | FIXTURE/NONE | AUD-EDIT, AUD-MUSIC-FIND, AUD-SFX-FIND, AUD-VOICE-TAKE |
| 4 | V11 | `video_check_samples` | `8` | FIXTURE/NONE | PUBLISH-PACK, VID-BLENDER-RENDER, VID-EDIT, VID-FIND |
| 3 | A5 | `music_min_seconds` | `120` | NONE | ASSET-PACK, AUD-EDIT, AUD-MUSIC-FIND |
| 2 | A12 | `pause_after_range_s` | `[0.0, 2.0]` | FIXTURE/NONE | BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL |
| 2 | A17 | `take_lufs` | `[-24, -22]` | PARTIAL | AUD-EDIT, AUD-VOICE-TAKE |
| 2 | A18 | `take_tp_max` | `-1.0` | HADI | AUD-EDIT, AUD-VOICE-TAKE |
| 2 | A6 | `sfx_max_seconds` | `5` | NONE | AUD-EDIT, AUD-SFX-FIND |
| 2 | V14 | `render_min_samples` | `64` | FIXTURE/NONE | BL-STILL, VID-BLENDER-RENDER |
| 2 | V15 | `pulse_min_spacing_s` | `0.5` | HADI | BEAT-CHOREO-ADD, REV-FRAME-PROOF |
| 2 | V22 | `label_min_px` | `37` | STUDY-RANGE | MG-LABEL, PDF-LEGIBILITY |
| 1 | A14 | `sfx_min_seconds` | `0.2` | FIXTURE/NONE | AUD-SFX-FIND |
| 1 | A15 | `sfx_leading_silence_max_s` | `0.05` | FIXTURE/NONE | AUD-SFX-FIND |
| 1 | A16 | `music_max_seconds` | `1500` | NONE | AUD-MUSIC-FIND |
| 1 | A19 | `delta_threshold_s` | `0.05` | NONE | AUD-EDIT |
| 1 | A21 | `onset_min_confidence` | `0.6` | NONE | AUD-WORD-ONSETS |
| 1 | A23 | `sfx_internal_silence_max_s` | `0.5` | FIXTURE/NONE | AUD-SFX-FIND |
| 1 | A24 | `sfx_internal_silence_total_max_s` | `0.5` | FIXTURE/NONE | AUD-SFX-FIND |
| 1 | A25 | `sfx_trailing_silence_max_s` | `0.05` | NONE | AUD-SFX-FIND |
| 1 | A26 | `sfx_onset_below_peak_db` | `30` | FIXTURE/NONE | AUD-SFX-FIND |
| 1 | S10 | `fresh_standard_weight` | `1` | NONE | PDF-FRESH-CHECK |
| 1 | S11 | `report_tier_minimal_max_lines` | `3` | NONE | OPS-MANIFESTO |
| 1 | S12 | `report_tier_standard_max_lines` | `6` | NONE | OPS-MANIFESTO |
| 1 | S13 | `report_tier_full_max_lines` | `12` | NONE | OPS-MANIFESTO |
| 1 | S14 | `chart_columns` | `2` | HADI | OPS-MANIFESTO |
| 1 | S15 | `chart_phone_width_px` | `1380` | NONE | OPS-MANIFESTO |
| 1 | S16 | `pdf_raise_min` | `5` | NONE | PDF-RAISE10 |
| 1 | S17 | `pdf_raise_max_changes` | `10` | NONE | PDF-RAISE10 |
| 1 | S18 | `pdf_raise_floor` | `60` | NONE | PDF-RAISE10 |
| 1 | S19 | `pdf_page_changed_frac_min` | `0.005` | NONE | PDF-RAISE10 |
| 1 | S7 | `clip_max_bytes` | `52428800` | NONE | VID-FIND |
| 1 | V13 | `edit_segment_min_ssim` | `0.95` | MEASURED-FIXTURE | VID-EDIT |
| 1 | V16 | `pulse_duration_s` | `0.4` | FIXTURE/NONE | BEAT-CHOREO-ADD |
| 1 | V17 | `panel_min_score` | `70` | NONE | REV-FRAME-PROOF |
| 1 | V18 | `action_min_max_delta` | `0.05` | NONE | BL-ANIMATE |
| 1 | V20 | `vector_stroke_min_frac` | `0.004` | NONE | MG-ELEMENT |
| 1 | V23 | `label_min_contrast` | `4.5` | EXTERNAL | MG-LABEL |
| 1 | V25 | `rig_arrow_count` | `13` | HADI | MG-RIG |
| 1 | V26 | `rig_labels_early` | `13` | HADI | MG-RIG |
| 1 | V27 | `rig_labels_later` | `[5, 8]` | HADI | MG-RIG |
| 1 | V29 | `effect_feather_px` | `[0, 24]` | NONE | MG-EFFECT |
| 1 | V30 | `video_min_w` | `1280` | NONE | VID-FIND |
| 1 | V31 | `video_min_h` | `720` | NONE | VID-FIND |
| 1 | V34 | `planned_min_s` | `2` | NONE | VID-FIND |
| 1 | V35 | `planned_max_s` | `20` | NONE | VID-FIND |
| 1 | V36 | `anchor_off_max_s` | `30` | FIXTURE/NONE | SCENE-FILL |
| 1 | V38 | `panel_comp_min` | `0.5` | EVIDENCE | PDF-PANEL-IMAGE |
| 1 | V39 | `overlay_halo_max` | `0.15` | EVIDENCE | PDF-PANEL-IMAGE |
| 1 | V40 | `panel_seam_max` | `0.45` | EVIDENCE | PDF-PANEL-IMAGE |
| 1 | V42 | `panel_inset_max` | `0.75` | MEASURED-FIXTURE | PDF-PANEL-IMAGE |
| 1 | V43 | `pdf_lettering_min_cap_px` | `9` | STUDY-RANGE | PDF-LEGIBILITY |
| 0 | S8 | `live_budget_bytes` | `209715200` | NONE |  |

## 4. Literal numbers inside type checks (not in standards)

| type | flag | value |
|---|---|---|
| AB-FORK | --min-depth | 3 |
| AUD-MUSIC-FIND | --min | 2 |
| AUD-MUSIC-FIND | --min | 3 |
| AUD-SFX-FIND | --min | 2 |
| AUD-SFX-FIND | --min | 3 |
| IMG-FIND | --min | 3 |
| OPS-MANIFESTO | --max | 600 |
| OPS-MANIFESTO | --min | 5 |
| OPS-MANIFESTO | --min-db | -40 |
| OPS-MANIFESTO | --min-std | 8 |
| PDF-FINAL100 | --max-questions | 1 |
| PDF-STAMP80 | --max-questions | 1 |
| UNIT-FINAL100 | --max-questions | 2 |
| UNIT-STAMP80 | --max-questions | 2 |
| VID-FIND | --min | 3 |

Most are minimum candidate counts (`--min 2/3`) or the one-question-at-a-time rule (`--max-questions`, which matches Hadi's one decision at a time). OPS-MANIFESTO's `--min-std 8` / `--min-db -40` duplicate V10 / A8 with different values. Queued: point them at the standards keys.

## 5. Research queue (next, by types blocked; unsourced only)

1. **A8 `audio_min_mean_db` -45** (4 types): "not silent" floor. Research: EBU R128 / BS.1770 gating (absolute gate -70 LUFS); measure real voice / music / SFX means. Conflicts with OPS-MANIFESTO -40.
2. **V11 `video_check_samples` 8** (4): sampling count. Basis: detection probability for a defect lasting d seconds in a clip of length T (sampling statistics), not a preference.
3. **A5 `music_min_seconds` 120** (3): derive from the bar-edit rule (loopable body = n bars at the track's tempo) and from the unit durations in the locked audio.
4. **A12 `pause_after_range_s` [0, 2]** (2): speech-pause studies (pause duration distributions in read narration) plus measured pauses in Hadi-approved U1–U5 audio.
5. **A6 `sfx_max_seconds` 5** (2) and **A14 0.2 / A15 0.05 / A23–A26** (1 each): measure SFX library distributions; onset and silence from psychoacoustic gap detection (~2–5 ms) and perceptual onset literature.
6. **V14 `render_min_samples` 64** (2): measure Cycles noise vs samples on a project still (with denoiser), floor = the point where SSIM vs a 1024-sample reference reaches the V12/V13 fidelity band.
7. **V13 0.95** (1): already matches the SSIM JND literature (Flynn 2013, about 0.95). Re-source it as EXTERNAL with that citation.
8. **V20 `vector_stroke_min_frac` 0.004** (1): visual-angle floor for a line (stroke ≥ about 1 arcmin at phone distance, i.e. at least 2 device px), converted with the V22 geometry.
9. **V17 70 / S16–S19 / S18 60** (1 each): score thresholds. Calibrate on Hadi's own scored PDFs (75, 79, 80, 100 on record); a floor is never above an approved score.
10. **V29, V30/V31, V34/V35, V36, S7, S8, S10–S13, S15, A16, A19, A21, V16, V18**: one type each; research when that type next enters testing.

No inbox note or cron was created by this job. Noema owns PDF-LEGIBILITY (writer: Noema). The v16 change and the measurement-method flaw (section 7 of `V22-lettering.md`) are for main to share.

## 6. Update 2026-12-18 (DEV-1101b, deviation round 24, C419)

Two proposed rows re-sourced from evidence already in this repo and made
binding (status removed, sourced range added; `standards_gen.py` C419 gate
passes, selftest 25/25, projection regenerated and `--check` fresh):

- **V13 `edit_segment_min_ssim` 0.95** — range [0.90, 0.997] SSIM: value =
  SSIM JND about 0.95 (Flynn et al. 2013, section 5.7 above); min above the
  measured 2x-speed band 0.84–0.89 (Noema VID-EDIT r4), max = measured legit
  re-encode 0.997, so a floor inside the range neither passes a speed change
  nor fails a legit re-encode.
- **V23 `label_min_contrast` 4.5** — range [4.5, 7.0] contrast ratio: WCAG
  2.1 SC 1.4.3 AA floor to SC 1.4.6 AAA target, already recorded at
  `context/units/LETTERING_STANDARD.md:19` and
  `context/units/unit-01/dyslexic-typography-spec.md:207` (approved Unit 1
  16.9:1); this row was classed EXTERNAL in section 3 but still labelled
  proposed with no source — the row now matches the audit.

Proposed rows 67 → 65 of 93 (binding 25 → 27, needs-measurement 1 = V12).
Still proposed with a study range already written but not yet flipped to
binding (source still begins "proposed range"): A10, V22, V43 — flipping
those is a separate decision, not done here. Remaining unsourced numeric
proposals and the evidence each needs are the research queue in section 5
(A8, V11, A5, A12, A6/A14/A15/A23–A26, V14, V20, V17/S16–S19, then the
one-type tail), plus V38–V40 measured on the stamped D40 pilot (ranges in
their source strings, re-derive after test rounds per their own note).
