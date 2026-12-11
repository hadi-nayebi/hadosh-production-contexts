# REVIEW-C-B036-R3-R2 + REVIEW-C-B039-R2 — CTX review batch (2 jobs)

- Reviewer start: 13:35:43 EST, end: 13:38 EST (real clock, America/New_York)
- Rows: 2007 (B036) + 2009 (B039). HARD 3-min cap; report + STATS rows written first.

## CTX-C-B036-R3 (B036, pass C) — EFFECTIVE yes

Verdicts (5 claims, checked against sheet-R3.jpg = f238.0–f243.5 + B036.md):
1. OK — map full 238.0, fading 238.5, gone 239.0 (sheet frames 1–3).
2. OK — grid/axes/boats/tags/chip [6,2] absent 238.5, present 239.0 (sheet frames 2–3).
3. OK — chip [6,2] at 239.5 → [6,2,...] at 240.0 (sheet frames 4–5); live prim65→66 mid +1.40 vs cut mid +1.27 = +0.13, correcting the earlier −0.5 (live times from STABLE prims, re-read in file).
4. OK — 15 labels at 238.0 counted on frame 1 (13 boat names + Longer history + More recent designs).
5. OK — 243.0 holds same ~8 chunks / 5 labels as 239.0 (sheet frames 3 vs 11).
- Duplicates: 0. Unsourced: 1 bullet (clutter.live_uncounted, explicit src:none gap marker, not a claim).
- Sourced (reviewer count): 9 = 5 EVENTS rows + 4 PROPOSED bullets carrying pass CTX-C-B036-R3 (3 real src, 1 src:none).
- Events added: 5 (B036.md lines 56–60). Gaps closed: 1 (exact-0.5 s sample gap, line 170). json_writes: 0.
- authority_read: y (live fragment + authority scene.py re-read per SOURCES READ R3, B036.md line 16).
- Maturity: 3 verified bullets raw → checked (clutter.cut_238.0_labels, clutter.cut_239.0_chunks, clutter.cut_243.0_chunks); src:none bullet stays raw.
- CSV row: CTX-C-B036-R3,B036,C,13:10:27,13:12:00,1.6,9,9,5,0,0,2,yes,REVIEW-C-B036-R3-R2,0,5,1,no,y

## CTX-C-B039 (B039, pass C) — EFFECTIVE no

Verdicts (5 claims, checked against c_03.jpg, c_06.jpg + B039.md):
1. UNVERIFIED — Beat-38.pdf quote (frames 7298–7516, transfer vessels to tags): the claimed PROPOSED bullet `beat38-pdf` is ABSENT from B039.md (grep: 0 hits for `CTX-C-B039`, `beat38`, `7298`); PDF not opened in the review cap. Not marked wrong — not evidenced in the file.
2. UNVERIFIED — live fragment B039 273.217–278.907 + narration: times match pre-existing STABLE (B039.md lines 9, 12, from an earlier pass); no new pass-id bullet or SOURCES READ update evidences this job re-verifying it.
3. UNVERIFIED — plate spacing 61.7/59.5 px, ~1.1 cap heights, CLUTTER rule 5 passes: claimed PROPOSED bullet ABSENT from B039.md; flower.py not opened in the review cap.
4. OK — c_03 @260.6: speedboat tag doubled (ghost above new plate), both ceramic boats still visible.
5. OK — c_06 @262.1: both ceramic boats gone, 5 rays visible (speedboat, houseboat, canoe, galleon, yacht), kayak label ghost.
- Duplicates: 0. Sourced (reviewer count): 0 bullets carry pass CTX-C-B039 in B039.md; 2 EVENTS rows (lines 45–46) cite c_03/c_06 but carry no pass id — they predate or are unattributed to this job, so they do not count as this job's sourced items.
- Events present in file: 2 (lines 45–46, unattributed). Gaps closed evidenced: 0 (claimed gaps[2]/[5]/[6] closures have no matching file edits; SOURCES READ line 54 still says authority flower/ n).
- authority_read: n — not evidenced in B039.md (no R-pass SOURCES READ update; claimed flower/Beat-38.pdf citations absent from the file).
- json_writes: 0. plan_ready: no.
- Effective NO: sourced 0 < 3 and authority_read n (claims 4–5 verified OK, wrong 0, but the job's file footprint is missing — its report claims additions that are not in B039.md; likely the retry's beat-file edits never landed).
- Maturity: no bullets carry this pass id, so nothing flipped to checked.
- CSV row: CTX-C-B039,B039,C,13:23:35,13:27:00,3.4,4,0,2,0,0,0,no,REVIEW-C-B039-R2,0,2,0,no,n

## Playbook fix
- A worker job is done only when its pass-id bullets/rows exist in the beat file: the dispatcher must check `grep -c <JOB> plans/context/<BEAT>.md` before marking done — CTX-C-B039's report describes work that is not in B039.md, and the previous reviewer's kill left no trace. Re-dispatch B039 C as a fresh job (not a retry of this report) if the additions are still wanted.
