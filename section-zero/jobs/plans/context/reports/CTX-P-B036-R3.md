# CTX-P-B036-R3 — OUR player frames, B036 (P family, v14)

**Start:** 13:17:38 EST · **End:** 13:20:04 EST · **~2.5 min** · **json_writes=0** · **plan_ready=no**

## What was done
- R2's `plans/jobs/CTX-P-B036-R2/b036_ours.mp4` REUSED — no fresh render. It is 7.5 s, 2 fps, 15 frames, 640×360, covering live film 250.635–258.135 (render.log: 15 frames in 5.8 s, scene loaded 26.5 s). Covers the whole B036 live range 250.635–258.122.
- Extracted 15 ours frames every 0.5 s → `plans/jobs/CTX-P-B036-R3/ours_001..015.jpg` (live 250.635, 251.135, …, 257.635).
- Cut side: 12 frames reused from CTX-C-B036-R2 (cut 238.0–243.5) + 3 fresh ffmpeg frames cut 244.0/244.5/245.0 (`cut_244x_001..003.jpg`, from review-cut-2e35928.mp4) so the sheet covers the full voice-aligned range.
- Contact sheet `plans/jobs/CTX-P-B036-R3/sheet-ours-cut.jpg` (2400×204): ours on top (yellow live-t labels), cut below (cyan cut-t labels), pairs voice-aligned on film−cut = 12.25 s (CLOCK.md B036). 4 full-size pairs also in the dir (`pair_0..3.jpg`).
- Looked at the sheet + all 4 pairs at full size. No B036.md EVENTS edit (report is the deliverable per brief; EVENTS live column already carries the node-key times — see claim 5).

## Findings (voice-aligned pairs)
- **P1 — hand-off is still wrong, and worse than the cut table says:** cut@238.0 shows the flat map FULL with all 12 name chips + "Longer history"/"More recent designs" labels; ours@250.635 (same story moment) still shows ghost name labels over the tilting tray, no map, no chips. The map/chips appear in ours only ~251.1–251.6, i.e. the hand-off is not just late, it is a different picture at the same moment.
- **P2 — camera end pose arrives ~2 s early in ours:** ours@255.635 already sits in the settled low-angle end pose (window full behind, tray flat, both boats on tray); cut@243.0 is still mid-drop (frame blurred, camera moving, tray edge-on). Cut settles ~243.0–244.0 only in the sense the drop ends; ours holds the end pose from ~255.5, a full ~2 s before the beat's voice end (257.922). EVENTS "Camera settled +0.25 ✓" understates this: the settle *time* is close but ours then sits static while the cut is still moving.
- **P3 — cut 245.0 is a jump, not a dissolve:** cut@245.0 (voice-aligned to ours@257.135) shows boats FLOATING above the tray with "speedboat"/"houseboat" tags and chip [6,2,0]; ours@257.135 still has both boats ON the tray, chip [6,2,0] only. The lift is a cut in the cut (B037 territory), not a continuation — the P frames prove the B036→B037 boundary is a hard picture change, and live has no lift at all in B036.
- **P4 — SPEED label + axis labels missing in ours at every pair:** cut@240.5 shows "Size" axis label + green axis lines; ours@253.135 shows no Size/History text at any of the 15 ours frames (only the chip). Confirms the EVENTS "missing" rows from the live side.
- **P5 — chip timing now matches:** ours chip [6,2]→[6,2,…] at live 252.0–252.5 vs cut 239.5–240.0 (rel +1.27 vs +1.40, delta +0.13) and [6,2,0] at live 255.7–256.1 vs cut 244.1 (rel +5.0 vs +5.6, delta ~0). The chip is the one element in parity; everything else (camera, hand-off, labels, lift) is not.

## STATS
`STATS new_items=15 sourced_items=15 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no`
(15 = 15 ours frames; gap closed = "live screen positions" — the P frames now exist for B036. No EVENTS rows added: the live column already had node-key times; the P frames add screen-position evidence, not new rows.)

## CLAIMS
1. R2 mp4 reused, 7.5 s / 15 frames / 2 fps / 640×360, covers live 250.635–258.135 — src: plans/jobs/CTX-P-B036-R2/b036_ours.mp4 (ffprobe duration 7.500000, nb_frames 15); plans/jobs/CTX-P-B036-R2/render.log ("15 frames in 5.8s").
2. 15 ours frames extracted every 0.5 s + sheet-ours-cut.jpg built with 15 cut frames (12 reused + 3 fresh 244.0/244.5/245.0), voice-aligned film−cut 12.25 — src: plans/jobs/CTX-P-B036-R3/ours_001..015.jpg, sheet-ours-cut.jpg; plans/context/CLOCK.md row B036.
3. Hand-off wrong at the same story moment: cut@238.0 flat map full with 12 chips + era labels; ours@250.635 ghost labels over tilting tray, no map/chips — src: plans/jobs/CTX-P-B036-R3/pair_0.jpg (looked at full size).
4. Ours sits in the settled end pose from ~255.5 while cut@243.0 is still mid-drop (blurred, moving); cut@245.0 jumps to floating boats + tags + [6,2,0] while ours@257.135 still has boats on tray — src: plans/jobs/CTX-P-B036-R3/pair_2.jpg, pair_3.jpg (looked at full size).
5. No Size/History text in any of the 15 ours frames; chip timing in parity (delta +0.13 on the […] flip, ~0 on [6,2,0]) — src: plans/jobs/CTX-P-B036-R3/ours_001..015.jpg; plans/context/B036.md EVENTS rows (chip [6,2]→[6,2,…] +0.13, [6,2,0] ~0).

## Playbook defects
None. Note for the next P job: cut frames past the beat's voice end (here 243.5–245.0) are NOT in the C job's 0.5 s set — extract them in the P job (done here) or the sheet stops at voice end.
