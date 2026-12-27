# Unit 4 · Ravi v1 — changes log (Dec 23, 2026). NOT published, for Hadi's morning review.
1908 → 1928 frames (+20, pauses net), 64.27 s, 15.2 MB, 1280x720 30fps. Scene: work/project/opening/Picture-04-Ravi-v1.blend
Merge order C1 C2 C3 C4 C6 C7 C8 (10 s). One shared batch render, union of changed frames (970 f):
s01 1-47 511s, s02 75-92 155s, s03 230-250 20s, s04 358-378 17s, s05 490-518 17s, s06 560-630 15s,
s07 684-800 22s, s08 1060-1075 20s, s09 1271-1450 25s, s10 1451-1650 31s, s11 1651-1800 162s, s12 1801-1900 1184s
(camera-move ranges dominate; total render ~36 min, split across a timeout resume). Unchanged frames spliced from Cut 16 (sign already present, seam OK per sign audit).
Assembly yuv420p frame-exact, no RGB round-trip. Audio: voice whole takes pause-moved + J9 clean bed + separate shutter.

| Fix | What | Edit s | Verify s | Proof |
|---|---|---|---|---|
| C1 | 10 tray names kit 14f shrink out F3-16, 11 grow from 3% dot at tips F564-623 (cutter first appears in return group), leaders draw on, all fade mechanism removed (90 alpha curves, dissolves, compositor) | 368 | 61 | code curves + batch frames 1-25,560-630 |
| C2 | Readout third slot widens + "0" grows in place landing 100% on "number," F29; "3" lands "above" F239, "4" lands F368, no overshoot (115/117% swells removed) | 143 | 44 | code 19/19 + frames 5-35,230-250,358-378 |
| C3 | All assigned exits harmonised to kit 14f shrink, ends kept, grid group ends F1768 on "three." Flags: witness exits via Shared corner 15f (Keep rivet, untouched); register 7f entries harmonised | 212 | 55 | code diff 219 curves + batch ranges |
| C4 | Photo block +7f: flash snap off on "keep" F718 (was "Let's" F711), blades close F711, photo exit 14f 781-795, capture_frame 700->707, packed photo still last clear frame (0 non-photo channels differ F700 vs F707) | 117 | 75 | code + frames 684-800 |
| C5 | Clean music (J9 plan P2): u4-clean-bed.wav, recording 178.640-242.907s seamless from Unit 3, one run volume only; shutter separate track gain 0.346 onset frame 693.7 out (blades close), never in music. No dip/patch | coord | QA | bed HF old spot -72.1dB, new -78.0; effects HF -39.6 |
| C6 | Amber #F6BF63 glow-up-and-back 12f both houseboat+cutter arrows peak "close" F1067 via Bounce (fast-renderer contract) | 85 | 40 | code + frames 1060-1075, strip |
| C7 | SIZE/HISTORY/SPEED highlight peaks land F1374/F1426/F1480 on their words; houseboat lift starts "Lift" F1454 | 190 | 95 | code 31/31 + frames 1329-1472 |
| C8 | Pauses: holds +10/+8/+9/+17/+20, trims -27/-17, net +20; still frames proven (0-25px); gaps: below 0.81, speed? 1.59, too 0.90 (below idea range, plan value flagged), speed 0.80, up? 1.58, changes 1.10, three 1.22. Coordinator sync fix: key pull widened to ALL keys >=1279 by -8 (literal [1280,1348] would leave picture 8f late vs voice thereafter + 6f tag exits) | 300 | 200 | frame-diff + code |

QA: 1928 frames, 0 black, min mean 21.8, brightness jumps only flash (692-698) + CRT dive (1844+);
loudness -14.8 LUFS, true peak -1.7 dBTP; clicks only shutter onset 23.116s; bed min 0.5s block -51.6 dB, none below -55;
each worker blink/overshoot/exit-drift scans clean on its channels (scans proven on Unit 2 v1 in inventory);
spelling/text unchanged (no text objects touched); sync landings exact in code (C2/C4/C6/C7);
exits all shrink in neighbourhood incl Unit3->4 join (tags) and 4->5 (grid/register shrink, houseboat 15f Keep);
environment/sign unchanged from Cut 16. Downstream: Units 5-6 shift +20f from Unit 4 (+ Unit 3 -61 already in J9 plan film starts).

## Review fixes (Dec 23, 2026, after independent review; NOT published)
Previous video kept as deliver/Unit-04-Ravi-v1-pre-reviewfix.mp4. One timed worker per fix, code-verify first; coordinator merged scene edits (Picture-04-Ravi-v1.blend updated), rendered only changed ranges at -t 1 (backdrops 155s; c1 3-17 9s, flash 692-735 7s, hist 1402-1423 5s), GOP-wise splice (stream-copy spans decoded-identical 870/870 frames; re-encoded GOP unchanged frames mean diff 0.25 levels, max 1.0).
| Fix | What | Edit s | Verify s | Proof |
|---|---|---|---|---|
| R1 tail | Cut 16 local 1796-1908 spliced into out 1816-1928 (113f, no render); last frame matches Cut 16, 4->5 join back to Cut 16 step (gray mean 1.34, 169px>30) | ~180 | ~360 | items/R1-tail/report.md + qa2 |
| R2 flash | Photo block +7f more (+14 total): blades close / visible peak out 701 = "keep" (YAVG 252.0, was peak out 694); capture_frame 714, packed photo still last clear frame; exit 781-795 unchanged, no collision; shutter +7f, onset out 700.7, gain 0.346 | ~90 | ~90 | code diff 15 curves + pixel YAVG |
| R3 history | HISTORY rise keys +5f, peak rendered 1423 = "history." (was 5f early on "its"); SIZE/SPEED/lift untouched | ~60 | ~60 | verify 27/27 + curve diff |
| R4 docs+C1 | TASTE-ITEMS 2-4 rewritten full-context; C1 shrink F3-16 -> F3-17 (kit 14 key-to-key), parking F21 invisible; strips C1 grow (out 588) + C3 grid (out 1768) regenerated, C4/C7 strips updated | ~720 total | incl. | items/R4-docs/report.md |
Audio: mix rebuilt as old mix - old shutter + shutter shifted +7f (work/audio/u4-v1-reviewfix.wav); bed/voice identical, diff only samples 1104043-1157109 (shutter window); -14.8 LUFS, true peak -1.7, clicks only shutter attack 23.35s. Final: 1928f, 64.27s, 14.4MB.
**Warning — backdrop frame mapping in `opening/film.py`:** for rendered f >= 1788 backdrop is `full{f}.png` (complete, actors ignored, f >= 1859), rendered at original numbers. After C8 key pull (-8 for keys >=1279) rendered f needs backdrop f+8; film.py loads f, so the dive lagged 8f. Fixed here by Cut 16 tail splice. For any future re-render >=1788 from a key-pulled scene, offset backdrop index by the pull (+8 here) incl. f>=1859, or splice the unchanged tail. Do not trust a dive re-render from the pulled scene until mapping is fixed. (film.py itself not edited: shared script.)
