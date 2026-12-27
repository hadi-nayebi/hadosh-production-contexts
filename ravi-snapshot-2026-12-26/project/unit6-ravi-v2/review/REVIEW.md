# Unit 6 v2 post-render review (Dec 23, 2026 ~17:47-18:03 EST)

Movie: deliver/Unit-06-Ravi-v2.mp4 vs baseline unit6-ravi-v1/deliver/Unit-06-Ravi-v1.mp4.
Evidence: review/frames/, review/montage.png, review/diff.npy.
Note: scene-curve dump could not run - render-slot lock timed out twice (Unit 4 render holding it);
camera/boat numbers are pixel-measured plus build logs. Nothing changed.

| Check | Result | Evidence |
|---|---|---|
| Frame count/format | PASS | ffprobe counted 2346 frames both, 1280x720, 30 fps, 78.20 s |
| Frame-diff vs v1 | PASS | Mean diff 0.3-2.8 outside swing window (approved arrows/labels); luma delta <=0.46 except glow +0.72 and swing warp f1322-1474 (peak diff 23.3 f1345). No unchanged approved range; lowest frame diff 0.32 f2131 |
| Arrows phone | PASS sampled / FLAG | Strip f300/f900/f1310/f2346 heads read as directions, ~2x v1 at end; houses not hidden f1950/f2190/f2346. FLAG f2190 end-on heads read as bulbs at 400px; f1830 gold flare head blown-out flat triangle ~10 frames. Away >=14px not exhaustive for all 28 (lock timeout) |
| Labels B | PASS | Lowercase boats; houseboat 20px bright rows f300, transport 22px incl descender f1310; group labels one size, readable 400px. Dark-space luminous exception |
| Item 8 group grow/land | PASS | Transport bright-px 863->1918 f1080->1087 goods; sport 196->774 f1142->1149; patrol jump f1163->1170; staying 4493->6205 f1298->1305 aboard, not early; gradual growth, no pop-on |
| Item 9 safe margin | PASS | Log bbox inside (64,36)-(1216,684); pixel bright bbox f1305 x<=1211 |
| Drum words >=16px | PASS | Bright rows f300 SIZE 16 AGE 17 SPEED 17; f900 PRICE/CAPACITY/TIME ABOARD 17; CAPITALS cream |
| Item 16 glow | PASS note | Centre v2-v1 luma diff 1.93 f560 dimensions, peak 1.98 f566, falls after once f578; plateau across word, ~6f after onset |
| Item 17 fallback C | FLAG Hadi | B failure + C stated in CHANGES, not silent. Flare bright-px peak f1829-1830 (+29% vs v1), between same f1825 and way f1834. Original gold head large/pointed, readable 400px, not a tick. Copy flares too |
| Item 18 common origin | PASS | Bright-px 0 f1800 -> 4861 f1828 landing as copy arrives; matches boatness; safe margin |
| Item 31 drum pause | PASS | Voice ends ~22.4s, bed-only -41..-44 dBFS 22.5-25.0s, Try 25.0s = ~2.5s kept |
| Item 32 swing | PASS angular / FLAG pixel | Camera peak 1.59->1.30 deg/frame, start f1322, arrival f1474 same. Pixel temporal peak 47.2-47.8s not below v1 (8.07 f1416 vs 7.65 f1423) - confounded by doubled heads; mean td near-identical |
| Item 33 turn | PASS | v1 17 frozen frames f366-382; v2 zero, min td 0.0375 vs 0.0001 |
| Music/chimes/loudness | PASS | Audio corr 0.99988 with u6-v2-mix; bed clean recording sample-exact per rollout proof, no effects stem = no chimes; voice corr 0.996 vs v1; music to end fading to ~0 last sample; -14.76 LUFS/-1.94 dBTP; max jump 0.235 |
| 5->6 join vs U5 v1 | PASS recheck v2 | Luma 22.38 -> 23.24 step +0.86; rollout join_music PASS on v2 beds; repeat vs U5 v2 picture |
| End/Unit7 | PASS | f2346 composition = v1, mean diff 0.9, heads only; no reframing |

Questions for Hadi:
1. Item 17 Unit 6 1:00-1:01 "it still points the same way": option B framing cannot fit both steps (copy leaves frame); fallback C applied - both flare on "same way", both readable phone size, nothing clipped. Options accept C (recommended) or restage copy travel (bigger change).
2. Cream drum words 0:10/0:30: reserved axis colours unreadable on dark glaze (violet ~0.8:1); kept luminous cream ~7:1 capitals 16-17px. Options accept cream in dark space (recommended) or bright axis tints film-wide.
3. Minor: f2190 bulb heads, f1830 blown flare head, item16 plateau peak.

Verdict: ready for Hadi lock. No FAIL. FLAGs: item17 C, cream drums, minor arrow/glow notes.
