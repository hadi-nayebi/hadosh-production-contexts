# Unit 4 · Ravi v1 — independent review (review worker, Dec 23 2026, ~06:36–06:52 EST)

All measurements are my own, from the delivered `deliver/Unit-04-Ravi-v1.mp4` (1,928 frames confirmed by ffprobe), the scene `work/project/opening/Picture-04-Ravi-v1.blend` vs the Cut 16 scene `Picture-04.blend` (Blender `-t 1`, read-only), the WAVs and the clean recording. I changed no unit file and published nothing. Evidence in this folder: `dump_v1.json`, `dump_c16.json`, `curves.json`, `scan_v1.json`, `scan_c16.json`, `scan_u2v1.json`, `audio.json`, `pixels.json`, `sheet_grow2.png`, `sheet_glow2.png`, `hashes-before.txt`.
Frame numbers: "orig" = Cut 16 local numbering (the item reports' numbering); "out" = frames of the delivered 1,928-frame video. Word frames from `work/cut16/opening/sound/u4.json` / Guide/Words.csv (they agree), mapped through the pause list. No speech recogniser is installed, so no fresh acoustic alignment; the voice is sample-identical to the stems (§3), so word positions are Cut 16's, moved.

**Verdict: NOT ready to show Hadi. 3 fails and 3 flags.** Sound, music, scans, spelling and most timings pass.

## Fail 1 — the last 8 frames of the CRT dive are missing; 4→5 join steps (extra item, confirmed)

- Unit 4 v1's last frame (out 1928) mean brightness **27.40** vs Cut 16's last frame **31.46**; origin dot 173 px >600 vs 359 px. Unit 5 v1's first frame matches Cut 16 (mean diff 0.034, 0 px >30), so the step is Unit 4's: **join step 3.05 mean / 5,691 px >30**, vs Cut 16's own 4→5 step 1.50 / 290 px. (The Unit 5 worker measured 3.23 / 992 px with a different metric; same fault.)
- **Cause, with evidence:** v1's tail is Cut 16's dive **8 frames behind**: out 1928 best-matches Cut 16 local **1900** (mean diff 0.140; next best 1899 at 0.619), out 1924 ↔ 1896 (0.102), out 1920 ↔ 1892 (0.192). The whole tail mean curve is Cut 16's shifted by 28 output frames (= 20 hold − 8). The scene is not wrong: the pulled camera keys end at rendered 1900 with exactly Cut 16's frame-1908 values. The **backdrop** is wrong: this unit's fast renderer (`opening/film.py`) takes the workshop backdrop from `full{f}.png` for f ≥ 1788 and uses it complete (actors ignored) for f ≥ 1859, and `render.py` renders those backdrops at the **original** frame numbers. After the C8 key pull (all keys ≥1279 by −8), rendered frame f needs backdrop f+8, but it got backdrop f. So rendered 1788–1900 show the workshop/camera of orig 1788–1900 while the actors are at orig 1796–1908, and the dive never reaches orig 1901–1908. It is not exit timing and not a splice seam: segment s12 (rendered 1801–1900) is a faithful render of the wrong backdrop frames.
- **Smallest correct fix:** no intended picture change exists after orig 1796, so splice Cut 16 local **1796–1908** into out **1816–1928** (113 frames) and re-mux the existing audio. I measured the seam: v1 out 1815 → Cut 16 1796 step is 2.41 mean / 5,056 px >30, against Cut 16's own 1795→1796 step of 2.18 / 4,572 — same magnitude, i.e. the dive's own motion, no new jump. Then the last frame equals Cut 16's and the 4→5 step returns to 1.50 / 290 px. (The from-scratch alternative — fix the backdrop mapping to f+8 for the pulled scene and re-render rendered 1788–1900 — is ~113 dive frames at ~12 s/frame, ~22 min, for the same pixels.)

## Fail 2 — visible flash peak is 7 frames before "keep", not on it (C4)

- Scene keys do what the log says (flash plateau orig 706–717, snap-off 718 = "keep" orig 718 → out 701). But the **visible** flash in the delivered video brightens out 691–697, **peaks out 694** (YAVG 92.5 → 232.0 → 92.5), and is back to normal by out 698. That is the blades-close instant (orig 711 → out 694), **7 frames before "keep" (out 701)**. Cut 16 peaked at local 704, 7 frames before "Let's" (711); the +7 move preserved that relation to the new word instead of putting the peak on it. In Unit 3 v2 the brightest frame is on "keep" itself.
- The shutter sound is correctly placed against the visible flash: onset out **693.7**, 0.3 f before the peak, 5.7 f after the scene flash start (out 688). It is the picture moment that is early, not the sound.
- **Fix if peak-on-"keep" is the standard** (as in Unit 3): shift the whole photo block +7 f more (total +14 from Cut 16), `capture_frame` +7, shutter +7 f, photo exit end unchanged; re-render out ~688–712. If Hadi instead accepts "flash ends as 'keep' starts", this is a wording fix in the changes log — but as delivered, "flash on keep" is not what the viewer sees. The C4 worker already noted this ("landing blades-close itself on F718 would need +14, not the specified +7"); it was not carried into the changes log or taste items.

## Fail 3 — HISTORY highlight peaks 5 frames before "history." (C7)

- SIZE peak orig 1374 = "size" 1374 ✓; SPEED peak 1480 = "speed" 1480 ✓; lift starts 1454 = "Lift" 1454 ✓ (all verified on the final scene's curves, rendered 1366/1472/1446 after the pull, out 1357/1463/1437).
- HISTORY peak orig **1426**, but "history." is at **1431** (1426 is "its"). The inventory itself mislabels 1426 as the word frame, and the build faithfully hit the wrong target. All three coupled envelopes (underline, highlight, glow) peak together at 1426, so the fix is the same +5 f rise shift C7 already knows how to do, re-render ~out 1395–1420. Small, but it is exactly the "land on the spoken word" rule, and the other two land exactly.

## What passes

### C1 names shrink/grow + leaders
- 10 tray names shrink orig 3–16 to 1e-5, location still; 11 return tags grow from 3% dot (0.02322 of 0.774) to exactly 0.774 in four groups (orig 564/579/594/609, full +14), leaders draw 0.03 → 1.0 over the same 14 frames (curves in `curves.json`). No full-length leader pop-on: first-appearance is a dot with a 3% leader, confirmed on curves and by eye (`sheet_grow2.png`, out 573/574/581/588). Houseboat/speedboat leaders (pre-existing) draw orig 597→609, also not a pop.
- Flag (minor): the shrink is 13 frames key-to-key (3→16) while the grow and the C3 exits are 14 key-to-key. One frame, invisible in practice, but "kit 14f" is used both ways in the log.

### C2 readout/digits
- Third slot widens orig 9–29, comma + "0" grow 3% dot (20) → exactly 1.0 on "number," (29); "3" dot 234 → 1.0 on "above" (239); "4" dot 361 → 1.0 at 368 (top of rise; "rise." is 355, no word claim). No overshoot: the scan's 6 digit-swell overshoots in Cut 16 (115%/117%) are gone, none added.

### C3 exits
- Assigned exits are 14 f key-to-key, ends kept; grid group (parallels' parent, Size/History labels, Fulcrum) ends orig 1760 rendered = out **1768 = "three."** ✓. Flags, all pre-declared by the C3 worker and still true in the final scene: witness/shared-corner/houseboat exit 15 f (Keep rivet), register SIZE/HISTORY underline exits 7 f and lowercase size/history exits 13 f were outside C3's rows and remain. So "all exits 14f" in the log means all *assigned* exits.

### C6 glow on "close"
- Peak orig 1067 = "close" 1067 → out **1058** ✓ (pixel diff vs rest is maximal out 1058–1060, 2,291 px >30). Both arrows together, 12 f envelope, back to exact rest colour by orig 1075.
- Visibility: this glow is on the **dark** workshop background, not cream. Shaft pixels at peak are near-white (median changed pixel 245,253,213 vs rest 110,237,196); contrast against adjacent background at four heights is **4.2–18.6:1** (worst sample 4.18:1 at y=380 against a lit sign pixel; against the dark wall 12.3:1), and higher than at rest at every sample. Obvious by eye at phone size (`sheet_glow2.png`). **PASS** — the Unit 3 cream failure does not repeat here.
- Minor: the segment seam at out 1050→1051 (Cut 16 splice into s08) diffs 0.63 mean before the glow starts; same order as other splice seams, not visible in the strip.

### C8 pauses, voice, sync
- Net +20 f (1908 → 1928) ✓. Takes placed whole: B036 1, B037 143, B038 338, B039 535, B040 692, B041 769, B042 893, B043 974, B044 1167, B045 1318, B046 1515, B047 1633, B048 1813 (out frames). Mix − bed − effects − reconstructed voice = **1.2e-7 max**, so voice takes are sample-identical, moved only.
- The coordinator's widened key pull (all keys ≥1279 by −8) is correct: late-word sync checks land exact (size/speed/Lift/three. above; "go?" 1660, "There's" 1689 unchanged). The only late-sync miss is Fail 3, which is a target error, not the pull.

## Sound: PASS
- **Music one run:** bed = recording[8,574,735 + n] × envelope, max error **1.0 LSB of 24-bit**; envelope −24.84…−18.75 dB, max per-sample step 4.3e-5 (no gain jump). Lowest 0.5 s block **−51.6 dB**, none below −55.
- **Joins (sliding 0.5 s RMS):** 3→4 min −45.6 dB, 4→5 min −50.6 dB. No dip at either join.
- **Shutter:** effects track non-zero only at samples 1,104,043–1,145,909; matched filter finds it in the mix at exactly 1,104,043 (onset out 693.7) and **nowhere in the bed** (best NCC −0.029); nothing at the old baked-in spot. Gain/placement as planned.
- **Loudness/clicks:** −14.8 LUFS, LRA 4.0, true peak −1.8 dBFS (ffmpeg ebur128 on the MP4). Largest second-difference spikes are all the shutter attack at 23.116 s.

## Stitch (picture)
- **3→4: PASS.** Step Unit 3 v2 last → Unit 4 first is 1.67 mean / 151 px >30 (means 172.48 → 172.52). Note: Unit 3 v2's file **changed during this review** (shimmer redo, mtime 11:46 UTC, sha256 b9dce300… vs 78b44461… at start); I re-measured the join against the current file and it is unchanged.
- **4→5: FAIL** — see Fail 1. Exits across both joins are shrinks (tags at 3→4; grid/register at 4→5), consistent.

## Curve scans: PASS
- Scanner proven on Unit 2 v1: catches the canoe blink (B013, frames 1101–1105) and 6 exit drifts.
- Unit 4 v1 (1,619 channels, frames 1–1900): **0 blinks, 0 effective blinks, 0 exit drift** (Cut 16: 30 drifts, all the 10 tray-name parking jumps C1 removed), overshoots 32 vs Cut 16's 38 — the 6 removed are the C2 digit swells, **none added**.

## Spelling and sign: PASS
- All **102 text objects** identical name-and-body between v1 and Cut 16 scenes. No objects added/removed; two materials added (the C6 glow copies).
- LANGUAGE MODELS sign present and readable in the delivered video (out 100, `sheet_sign.png`).

## TASTE-ITEMS.md vs the full-context standard: FAIL (documentation)
- Item 1 (split-take question pause) meets it: unit, local + film time, exact words, screen now, options A/B, recommendation. (Its "local 0:54.4" is the take start; "go?" is at 0:55.3, "There's" 0:56.3 — worth stating both.)
- Items 2–4 do not: no timestamp, no spoken words, no what's-on-screen, and item 3's recommendation is conditional ("Recommend B if he wants…") rather than a recommendation with a reason. Item 2 also doesn't say what each label style would look like in Unit 4 specifically. Hadi would have to ask what these mean — the exact failure his rule exists to prevent. Rewrite items 2–4 in item 1's format, with out-video times (label moment e.g. out 574–633 grow; "too." out 736, 0:24.5; cutter exit vs "up?" out 1264, 0:42.1).
- Also flag: two delivery strips mislead. `C1-names-grow-after.png` is out 571, **before** the grow starts (out 574), so it shows no tags; `C3-grid-exit` is mid-exit (out 1744), not the "three." landing. Regenerate strips from out frames (grow 588, grid 1768).

## Recommended next steps
1. Splice Cut 16 local 1796–1908 into out 1816–1928 (Fail 1), re-mux audio unchanged, re-check 4→5 step and last-frame mean/dot.
2. Decide flash standard with Hadi's Unit 3 precedent: shift photo block +7 f more so the visible peak lands on "keep" (Fail 2), shutter with it; or explicitly accept peak-before-word and correct the log.
3. Shift HISTORY highlight rise +5 f to peak on "history." (Fail 3), re-render ~25 frames.
4. Rewrite TASTE-ITEMS 2–4 full-context; regenerate the two misleading strips.
5. Everything else can stand. Nothing was published.

Time: about 16 minutes of measurement against a 20-minute estimate (plus the extra last-frame item), within 2×.
