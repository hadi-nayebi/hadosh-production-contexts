# REVIEW-AUD-HAND-B037 — review of CTX-AUD-B037 + CTX-HAND-B036-B037

Reviewer: REVIEW-AUD-HAND-B037, row 2010. Start 13:35:33, end 13:37 EST. OBSERVE only. json_writes=0. Neither job wrote scene JSON/fragments/branches (reports + beat-file tables only).

## CTX-AUD-B037 (B037 AUD) — 5/5 claims OK, effective NO
1. OK — live onsets match jobs/AUD-B037/words_live.json + words2_live.json means exactly (Let 258.42 → below. 263.44, 17 words).
2. OK — cut onsets match words_cut.json + words2_cut.json means exactly (Let 243.55 → below. 249.35).
3. OK — pace arithmetic checks from the word files: span 258.37–263.75 = 5.38 s, pauses 0.44 + 0.28 = 0.72 s, speech-only 4.66 s, 24/4.66 = 5.15 syll/s in band; "the" 260.64–260.70 = 0.06 s confirmed.
4. OK — B037.md STABLE (line 40): "PULSES/SIGNALS: none in B037. All three cues are B038 (265.7419, 267.7019, 269.6019)".
5. OK — B037.md STABLE (line 39): voice-b037 ravi-b037, film 258.372425–264.005175, gain 0.891; score continuous per MEMORY.md.
BUT: the worker added NO CTX-AUD-B037 rows to B037.md — the ## AUDIO table follow-up ("if time remains") never landed, and grep finds zero pass-id bullets in the beat file. Reviewer-counted sourced_items = 0, table rows added = 0, gaps closed in file = 0. The 17 onsets live only in the report + jobs/AUD-B037/*.json, invisible to PLAN. authority_read = n (word files reused from the killed 13:23 attempt; live fragment via B037.md STABLE only, no fresh authority-package read this pass). Effective = no (no rows + authority n).

## CTX-HAND-B036-B037 (B036>B037 HAND) — 5/5 claims OK, effective YES
1. OK — f244.0.jpg shows chip "[6, 2, 0]" (read directly); B036.md EVENTS (prior C pass) still […] at 243.6/243.5, so flip window 243.6–244.0 stands.
2. OK — f244.5.jpg shows only faint tray lines, grid gone; f244.0.jpg shows full grid.
3. OK — f244.0.jpg shows the vertical green Speed arrow at the origin; B037.md EVENTS line 52 confirms axis "already up" at cut 244.04. (Growth with dotted drop lines by 245.0 taken from EVENTS, f245.0.jpg not re-viewed.)
4. OK — B036.md STABLE line 85: prim 67 [6,2,0] in 255.733–255.933; film edge 258.122 − 255.933 = 2.19 s early; cut chip at 244.0 vs cut edge 244.04 = 0.04 s before.
5. OK — B037.md STABLE line 33: grid prims 28–48 opacity 1, no end key; line 37: prim 61 fades in film 258.600–258.900.
Rows added: 6 per file (B036.md lines 181–186, B037.md lines 158–163), not 8 as the report claimed — the "Room/book/key/tray static" and "History/Size labels" rows were never added. Reviewer-counted new_items = 6, sourced_items = 6, duplicates = 0 (same 6 rows in both beat files by design — one edge, two sides). Gaps closed in file = 2 (chip-flip timing, grid fade-out end). authority_read = y (fresh cut frames f243.6–f245.0 this pass; live side via STABLE b036-040.json blob d36ccde9). Effective = yes.
Note: HANDOFF table rows carry no maturity field, so there is no raw→checked flip to apply; rows stand as verified by this review.

## STATS.csv rows
- CTX-AUD-B037,B037,AUD,13:29:57,13:31,1,0,0,5,0,0,0,no,REVIEW-AUD-HAND-B037,0,0,0,no,n
- CTX-HAND-B036-B037,B036-B037,HAND,13:29:54,13:32,2,6,6,5,0,0,0,yes,REVIEW-AUD-HAND-B037,0,0,2,no,y

## Playbook fix
None from these two jobs. Recurring note (already in CTX.md 13:02 lesson): both workers left beat-file follow-ups ("if time remains") undone — AUD's whole table, HAND's 2 of 8 rows. The report + STATS-first rule saved the bookkeeping; the beat-file gap remains for a re-dispatch, not a fix to the playbook.
