# Unit 3 — VERIFY table (UNIT03-APPROVED-1213, real checks only)

Reference: plans/context/units/unit-03-APPROVED-v5.pdf sha256 550d38bdc501…. One row per panel (frames) or per beat (anchors), written by a different fresh worker than the APPLY. Frames rendered sequentially from staging (render_slot.sh, RENDER_SLOTS=1); pixel diff = mean absolute per-channel difference / 255; PASS ≤1% or explained residual. Machine pass alone never counts: frame + eyeball + ASR where speech is involved.

Rows: 27897 anchors (B021–B036), 27937 frames P1–P9a, 27977 P10a–P19, 28017 P20–P29, 28057 P30–P31.

| row | panel/beat | time s | measured | pass/fail |
|---|---|---|---|---|
| 27937 | P1 B021 | staging 132.235 (f3967, beat-local mapped) | meanabs 5.746% px>32 22.685%; eyeball: top-down tray + readout [8] present but canoe/yacht/galleon + labels MISSING vs panel; ASR 4/4 t0/t1 132.056/133.056, frame inside | FAIL |
| 27937 | P2 B021 | staging 134.605 (f4038) | meanabs 5.423% px>32 22.218%; eyeball: readout [8, −5] correct, boats + labels still MISSING vs panel; ASR 9/9 133.556/135.416 | FAIL |
| 27937 | P3 B021 | staging 138.285 (f4149) | meanabs 0.982% px>32 1.098%; eyeball identical (tilt done, 3 boats on line, [8, −5]); ASR 15/15 135.716/139.096 | PASS |
| 27937 | P4 B022 | staging 143.425 (f4303) | meanabs 1.020% px>32 1.148%; eyeball identical (galleon + brown loop, Size); residual = panel JPEG + ~+1 level uniform (median abs diff 1); ASR 17/17 139.761/144.181 | PASS (explained) |
| 27937 | P5 B022 | staging 145.645 (f4369) | meanabs 0.951% px>32 0.990%; eyeball identical (dashed vertical guide through galleon); ASR 9/9 144.641/146.301 | PASS |
| 27937 | P6 B023 | staging 153.585 (f4608) | meanabs 1.083% px>32 1.271%; eyeball identical (galleon top, Longer history/More recent designs/Size); JPEG/+1-level residual; ASR 24/24 147.461/154.161 | PASS (explained) |
| 27937 | P7 B024 | staging 158.565 (f4757) | meanabs 1.038% px>32 0.841%; eyeball identical (yacht below galleon, dashed guide); JPEG/+1-level residual; ASR 16/16 155.111/159.371 | PASS (explained) |
| 27937 | P8 B024 | staging 159.545 (f4786) | meanabs 1.037% px>32 0.828%; eyeball identical hold (= P7 picture, as moves string says); ASR 4/4 159.371/160.151 | PASS (explained) |
| 27937 | P9a B025 | staging 162.245 (f4867) | meanabs 1.180% px>32 1.511%; eyeball identical (runabout gliding in centre, galleon/yacht hold); JPEG/+1-level residual; ASR 6/7 161.021/162.601 — live clone drops locked "and" (known B025 defect, APPROVED.md; FINAL-RUN) | PASS (explained; ASR defect already owned) |
| 27937 | P9 B025 | staging 167.665 (f5030) | meanabs 1.163% px>32 1.464%; eyeball identical (runabout landed lower-left, dashed guide to yacht); JPEG/+1-level residual; ASR 19/19 163.461/168.501 | PASS (explained) |

Method (27937, 2026-12-13 ~21:50 EST): rendered from local compartment-form staging tree work/jsonc-staging/wt2 (migrated from muse/sz-next head 0c361a45 fetched 18:42 EST; no pull, no GitHub calls — staging changes after ~19:20 EST not covered) via render_slot.sh RENDER_SLOTS=1 + tools/warm_png.py, frames sequential in one call, diffed vs panels_v5/p01.jpg…p09a.jpg (1280×720). Times mapped beat-local: staging beat start (B021 131.39415, B022 139.32815, B023 147.06115, B024 154.56115, B025 160.46115) + (frame_live − live beat_start); staging = live − 0.465 s on all five beats. CLOCK DEFECT in desc_v5: frame_t_staging = frame_live − 2.7425 s (pre-gap-cut v4 clock), i.e. 2.28 s earlier than the beat-local moment; rendering at frame_t_staging gives meanabs P1 5.835 / P2 5.571 / P3 15.270 / P4 1.641 / P5 1.745 / P6 2.444 / P7 1.259 / P8 1.260 / P9a 1.446 / P9 1.238% — do not use frame_t_staging for P10+ rows (27977/28017/28057) without the +2.2775 s correction. P1/P2 missing boats are NOT a compartment-migration break: pre-migration pristine staging (same sz-next head) renders pixel-identical frames (diff vs wt2 = 0.000%). Frames + contact sheets: work/review-27937/.
