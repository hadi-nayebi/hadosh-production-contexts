# Review: CTX-C-B038 + CLK-R-B044 (REVIEW-C-B038-CLK-B044)
Reviewer start 12:50:07 EST, end 12:53:55 EST (~3.8 min). OBSERVE only, json_writes=0.
NOTE ON DUPLICATES: CLK-R-B044 was ALREADY reviewed (STATS row 34, 12:45:46–12:47:42, effective=yes, job-list row 1493 done 12:48). I re-verified its 5 claims independently below and AGREE 5/5 — NO second STATS row added for it. CTX-C-B038 had no row; one row added (I won the race vs job-list row 1499's reviewer — that reviewer must NOT add a second row for CTX-C-B038).

## CTX-C-B038 — verdicts (checked against re-extracted ffmpeg frames, /tmp/rv-b038, 640 px)
1. WRONG — "speed" triplet 251.83/251.93/252.03 "identical": frames differ substantially (max pixel delta 194/184, mean ~1.0). And 251.93 is NOT the "speed" word onset: CLK-ALL words.json has "rise," 251.66–251.92, "speed" 254.24–254.46.
2. WRONG as labeled — "axis" triplet 253.79/253.89/253.99 near-identical (max delta 16, mean 0.015), so no pulse at 253.89 is true, but 253.89 is NOT the "axis" onset (cut "axis" = 256.14; 253.89 is the pause after "put,").
3. WRONG as labeled — "directions" triplet 255.69/255.79/255.89 near-identical (max delta 14), no pulse at 255.79 true, but 255.79 is NOT "directions" onset (cut "directions" = 257.9; 255.79 is "because").
4. OK — speedboat already floating at cut@250.5; cut-keys.json i23 "cut speedboat already floating since before i23".
5. WRONG src — timing plausible, but cited `glaze/spatial.py` does not exist (actual file `glaze/scene/scene.py:81,180` — foot param + ring draw exist). Dotted-line presence not confirmed by pixel diff (252.5 vs 255.0 mean delta 0.088); re-check visually before PLAN uses it.
File checks: 10 new event rows present in B038.md (rows 44–53); 3 gaps ticked closed; total event rows 24, not 23 as reported (worker undercount by 1). Reviewer-counted sourced bullets with pass CTX-C-B038 = 8 (9 pass-tagged lines, 1 src: none). Promoted only cut-boat-state raw→checked; cut-no-pulse + cut-foot-line + 3 pulse event rows marked — WRONG.
STATS row: CTX-C-B038,B038,C,12:30:06,12:32:31,2.4,15,8,1,4,0,0,no,rv-1498,0,10,3,no,y — effective=no (wrong 4/5 > 1).

## CLK-R-B044 — re-verification (no new row; agrees with existing row 34)
1. OK — "but" 280.64 in CLK-ALL words.json +0.10 = 280.74; CLOCK.md B044 row 280.74–284.02; final_clock 280.933.
2. OK — "up?" ends 283.92 +0.10 = 284.02.
3. OK — CLOCK.md B044 row stands, no edit needed.
4. OK — CLOCK.md records spec 277.567 (−3.17); spec ends mid-line before "up?" 283.92.
5. OK — CLOCK.md B044 280.74–284.02, B045 284.94; 281.5 in-beat, 3.44 s before B045.
Existing row stands: effective=yes, authority_read=na (clock job, per v13).

## Playbook fix
- CTX.md needs a rule: pulse/word-onset checks must sample at the CUT's own word onsets from CLK-ALL words.json, not at live-relative times — live and cut voice takes place the same words at different relative times. The worker used live-relative +1.29/+3.25/+5.15 and mislabeled all three words.
- CTX.md needs a rule: cite the actual intake file path (glaze/scene/scene.py, not glaze/spatial.py) — verify the file exists before citing it.
