# REVIEW-CTX-P-B036 — review of CTX-P-B036-PASTE (attempt 3)

**Reviewer:** REVIEW-P-B036-RW · **Start:** 17:32 EST · **End:** 17:34 EST · **~2 min** · **json_writes=0**

## Verdicts (5/5 ok, 0 wrong)
1. R2 mp4 reused, 7.5 s / 15 frames / 2 fps / 640×360 — **ok**: ffprobe confirms duration 7.500000, nb_frames 15, 640×360, 2/1 fps; render.log "15 frames in 5.8s".
2. 15 ours frames + sheet + 4 pairs exist; voice-aligned film−cut 12.25 — **ok**: ours_001..015.jpg, sheet-ours-cut.jpg, pair_0..3.jpg all present in jobs/CTX-P-B036-R3/; CLOCK.md B036 row shows film−cut 12.25 by voice (12.16/12.25).
3. Hand-off wrong at same story moment (cut@238.0 flat map, 12 chips + era labels; ours@250.635 ghost labels over tilting tray) — **ok**: pair_0.jpg looked at full size; left panel is the flat labelled map, right panel ghost labels over a tilting tray.
4. Cut@245.0 jumps to floating boats + tags + [6,2,0]; ours@257.135 boats still on tray — **ok**: pair_3.jpg looked at full size; left boats float with tags + [6,2,0], right boats sit on the tray.
5. No Size/History text in any of the 15 ours frames; chip timing in parity (+0.13 / ~0) — **ok**: sampled ours_005.jpg and ours_011.jpg show only the chip, no axis labels; chip deltas match the EVENTS chip rows already in B036.md (+0.13 / ~0).

## Git check
- jobgrowth CTX-P-B036-PASTE: 7 commits, 64 added, beat_growth 4691 (B036.md 56173→58267).
- Paste commit 17b9d47 (22:23:46Z, ravi): +5 P rows in B036.md ## EVENTS, each with src + pass: CTX-P-B036-PASTE + maturity: raw — real work, not front-matter growth. End commit ae30578 carries the report. No 0-commit "done".

## Result
- effective: yes (5 sourced, 5 events, 1 gap closed, 0 wrong, json_writes 0). Worker file 2212.md set status done, review block written first and committed bbe9324.
- Maturity: the 5 pasted rows flipped raw→checked in B036.md.
- plan_ready: no — P rows now present, but B036 still needs its remaining passes (AUD/ASSET/HAND etc.) before plan-ready.

## Playbook fix
None — paste-before-report order held; attempt 3 landed in 2 min after attempt 2 verified without pasting.
