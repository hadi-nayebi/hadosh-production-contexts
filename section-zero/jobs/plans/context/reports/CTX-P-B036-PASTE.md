# CTX-P-B036-PASTE — paste verified P rows into B036.md (attempt 3)

**Start:** 17:22 EST · **End:** 17:24 EST · **~2 min** · **json_writes=0** · **plan_ready=no**

## What was done
- Attempt 2 (2f58552, 17:19:28) verified sources but pasted nothing; jobgrowth at 17:22 showed 5 commits, 28 added, beat_growth 0 — confirmed no paste existed.
- Re-verified all 5 R3 claims against cited sources, 0 wrong: ffprobe b036_ours.mp4 (7.500000 s, 15 frames, 640×360, 2 fps) + render.log ("15 frames in 5.8s", scene loaded 26.5 s); 15 ours_001..015.jpg + sheet-ours-cut.jpg + pair_0..3.jpg all present; CLOCK.md B036 film−cut 12.25 by voice; pair_0.jpg looked at (cut@238.0 flat map full with 12 chips + era labels vs ours@250.635 ghost labels over tilting tray); pair_3.jpg looked at (cut@245.0 floating boats + tags + [6,2,0] vs ours@257.135 boats on tray); chip timing cross-checked against B036.md EVENTS chip rows (+0.13 / ~0).
- Pasted 5 rows into context/B036.md ## EVENTS (P1 hand-off wrong picture, P2 camera end pose ~2 s early, P3 cut 245.0 jump, P4 Size/History missing in all 15 ours frames, P5 chip timing in parity), each with src + pass: CTX-P-B036-PASTE + maturity: raw; added PASSES line; closed the "live screen positions" GAPS line.
- Note: B036.md already had a ## EVENTS table (26 rows incl. R3 cut rows) — the missing piece was only the P (our-player-frame) rows, now added.

## STATS
`STATS new_items=5 sourced_items=5 events_added=5 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no`

## CLAIMS
1. R2 mp4 reused, 7.5 s / 15 frames / 2 fps / 640×360, covers live 250.635–258.135 — src: ffprobe plans/jobs/CTX-P-B036-R2/b036_ours.mp4 (duration 7.500000, nb_frames 15); render.log "15 frames in 5.8s".
2. 15 ours frames every 0.5 s + sheet + 4 pairs exist; voice-aligned film−cut 12.25 — src: plans/jobs/CTX-P-B036-R3/ (ours_001..015.jpg, sheet-ours-cut.jpg, pair_0..3.jpg); plans/context/CLOCK.md row B036.
3. Hand-off wrong at the same story moment: cut@238.0 flat map full with 12 chips + era labels; ours@250.635 ghost labels over tilting tray, no map/chips — src: plans/jobs/CTX-P-B036-R3/pair_0.jpg (looked at full size).
4. Cut@245.0 jumps to floating boats + tags + [6,2,0] while ours@257.135 still has boats on tray — src: plans/jobs/CTX-P-B036-R3/pair_3.jpg (looked at full size).
5. No Size/History text in any of the 15 ours frames; chip timing in parity (delta +0.13 on the […] flip, ~0 on [6,2,0]) — src: plans/jobs/CTX-P-B036-R3/ours_001..015.jpg; plans/context/B036.md EVENTS chip rows.

## Playbook defects
None.
