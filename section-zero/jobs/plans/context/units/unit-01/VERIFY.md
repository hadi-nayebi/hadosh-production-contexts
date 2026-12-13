# Unit 1 — VERIFY table (UPDF-APPLY rows, real frame checks)

One row per VERIFY job. Frames rendered sequentially from the staged scene
(render_slot.sh, RENDER_SLOTS=1) and compared with groundtruth/v1 panels;
pixel diff = mean absolute per-channel difference / 255.

| row | panel | time s | measured | pass/fail |
|---|---|---|---|---|
| 7169 UPDF-VERIFY-U01-1 (verifies 7168 UPDF-APPLY-U01-1) | p01–p05 | row times 1.9/2.3/2.93/7.0/10.4/12.31; panel times 1.9/4.0/8.0/10.6/12.31 | Staged root scratch/7168b-root, b001-005 blob 4f648121 (= staged rem per 7168 R18 review). Sequential render f0–369 @30fps 1280×720, saved f57/69/88/120/210/240/312/318/369. Eyeball: 1.9 LLM on CRT pre-WORDS = p01; 2.3 WORDS landed; 2.93 WORDS+NUMBERS landed; 7.0 WORDS+ENGLISH landed, page mid-turn; 10.4 count "1, 2, 3…" + curl arrow landed; 12.31 second flash frame = p05. Panel-time pixel diff vs groundtruth/v1: p01 meanabs 2.294 (0.90%), p02 2.314 (0.91%), p03 2.321 (0.91%), p04 2.325 (0.91%), p05 2.309 (0.91%); pixels differing >32/255: 0.000–0.001% (residual = jpg/grade, no picture change). Offsets recomputed from staged JSON: five groups crt-light/words/numbers/english/count have NO clock; first keys = screen (flash1-glow 1.0653, words-label 1.7230, numbers-label 2.4717, english-label 6.2644, count-label 9.5987), offset 0.000 for all 16 CLOCK_TABLE items of the five groups in 1.07–10.68 s. Only remaining offset rows in 0–14.1 s are book group turning-page-2 +0.063 / turning-page-3 +0.158, outside 7168's five groups, already row 9160 UPDF-APPLY-U01-BOOK (pending) — no -R minted (would duplicate 9160). Evidence: scratch/7169/ (9 PNGs + contact.jpg + render_frames.py). | PASS |
