# Capture evidence — Noema U1–U5 review (n-3043 list)

Rendered 2026-12-18 night EST, cold `system/capture/capture2.py --only <frames> --png-dir` (no warm server was running)
from fresh `git archive` extracts of each branch, scene `system/scenes/section-zero-b001-035.final.json`, 1280x720, 30 fps.
Beat start/end resolved per branch with that branch's `scene_include.load`; frame = round(film_seconds x 30).
Offsets are beat-local seconds as written in the flags (B032/B046 pulse `at` values are beat-local).

## O-AC1 caption answer (player-code read)

Block captions DO exist downstream, in the live shell, not in player.js: `system/compiler/v2/live.js`
`captions(spec)` (staging line 165, live line 128) groups word timings into subtitle cues of <=2 lines of
<=42 chars (staging live.js:159-165, flush at :196-200), with min-hold `chars/17 s` and >=1 s, never into
the next cue (staging live.js:202-209). Same rule in `system/capture/review.py build_captions` (:248,
min-hold :296-297) for review overlay. There is no `cc_on` anywhere in `section-zero/muse-polish` on either
branch (git grep, both heads); captions are derived from word timings/narration, no caption key in beats
and no CPS gate in code — the 17 CPS min-hold is the only readability rule, and it can be truncated by the
next cue. So O-AC1: block mode is real (live.js), derivation is word-based, min-hold exists but is not a
hard CPS gate.

## Frames

| file | branch | beat | beat-local | film t (s) | frame | shows |
|---|---|---|---|---|---|---|
| staging-B009-sent1-f1210.png | muse/sz-next ca9c30552b | B009 (39.828-47.362) | +0.5 | 40.328 | 1210 | B009 sentence 1 landing window |
| staging-B009-sent2-f1270.png | muse/sz-next ca9c30552b | B009 (39.828-47.362) | +2.5 | 42.328 | 1270 | sentence 2 "One number for every word" window |
| staging-B009-sent3a-f1330.png | muse/sz-next ca9c30552b | B009 (39.828-47.362) | +4.5 | 44.328 | 1330 | sentence 3 canoe/yacht/galleon window |
| staging-B009-sent3b-f1390.png | muse/sz-next ca9c30552b | B009 (39.828-47.362) | +6.5 | 46.328 | 1390 | sentence 3 late |
| staging-B009-end-f1411.png | muse/sz-next ca9c30552b | B009 (39.828-47.362) | +7.2 | 47.028 | 1411 | B009 final frame before B010 |
| staging-B010-carryin-f1430.png | muse/sz-next ca9c30552b | B010 (47.362-52.142) | +0.3 | 47.662 | 1430 | B010 carry-in |
| staging-B010-lookup-f1481.png | muse/sz-next ca9c30552b | B010 (47.362-52.142) | +2.0 | 49.362 | 1481 | B010 lookup |
| staging-B021-open-f3997.png | muse/sz-next ca9c30552b | B021 (132.724-140.658) | +0.5 | 133.224 | 3997 | B021 hinge open |
| staging-B021-one-more-number-f4048.png | muse/sz-next ca9c30552b | B021 (132.724-140.658) | +2.2 | 134.924 | 4048 | "one more number" w08-w10 |
| staging-B021-two-numbers-f4102.png | muse/sz-next ca9c30552b | B021 (132.724-140.658) | +4.0 | 136.724 | 4102 | "two numbers" w15-w16, readout [8,-5] check |
| staging-B021-plane-f4186.png | muse/sz-next ca9c30552b | B021 (132.724-140.658) | +6.8 | 139.524 | 4186 | "plane" w28, tilt check |
| staging-B021-end-f4210.png | muse/sz-next ca9c30552b | B021 (132.724-140.658) | +7.6 | 140.324 | 4210 | B021 final frame |
| staging-B022-entry-f4229.png | muse/sz-next ca9c30552b | B022 (140.658-148.391) | +0.3 | 140.958 | 4229 | B022 entry |
| staging-B022-galleon-f4280.png | muse/sz-next ca9c30552b | B022 (140.658-148.391) | +2.0 | 142.658 | 4280 | B022 galleon line |
| staging-B032-pulse1-aswritten-f6553.png | muse/sz-next ca9c30552b | B032 (218.281-230.162) | +0.15 | 218.431 | 6553 | pulse 1 at beat+0.15 as written (pre-voice) |
| staging-B032-voice-w01-f6566.png | muse/sz-next ca9c30552b | B032 (218.281-230.162) | +0.57 | 218.851 | 6566 | voice w01 onset beat+0.57 |
| staging-B032-pulse2-aswritten-f6589.png | muse/sz-next ca9c30552b | B032 (218.281-230.162) | +1.353 | 219.634 | 6589 | pulse 2 at beat+1.353 as written |
| staging-B032-voice-w05-f6606.png | muse/sz-next ca9c30552b | B032 (218.281-230.162) | +1.903 | 220.184 | 6606 | voice w05 "pointed" beat+1.903 (t0 1.333+lead 0.57) |
| staging-B032-after-f6623.png | muse/sz-next ca9c30552b | B032 (218.281-230.162) | +2.5 | 220.781 | 6623 | after both pulses |
| staging-B046-before-pulse-f9482.png | muse/sz-next ca9c30552b | B046 (314.057-317.544) | +2.0 | 316.057 | 9482 | before pulse |
| staging-B046-pulse-aswritten-f9491.png | muse/sz-next ca9c30552b | B046 (314.057-317.544) | +2.3 | 316.357 | 9491 | fourth-slot pulse at beat+2.2 as written |
| staging-B046-before-fourth-f9521.png | muse/sz-next ca9c30552b | B046 (314.057-317.544) | +3.3 | 317.357 | 9521 | just before "fourth" (w12, beat+3.4) |
| staging-B046-fourth-spoken-f9530.png | muse/sz-next ca9c30552b | B046 (314.057-317.544) | +3.6 | 317.657 | 9530 | "fourth number" spoken |
| staging-B053-open-f11186.png | muse/sz-next ca9c30552b | B053 (372.657-375.738) | +0.2 | 372.857 | 11186 | P106 dolly check: beat open |
| staging-B053-mid-f11225.png | muse/sz-next ca9c30552b | B053 (372.657-375.738) | +1.5 | 374.157 | 11225 | mid-beat |
| staging-B053-end-f11267.png | muse/sz-next ca9c30552b | B053 (372.657-375.738) | +2.9 | 375.557 | 11267 | beat end |
| staging-B055-open-f12039.png | muse/sz-next ca9c30552b | B055 (401.085-425.475) | +0.2 | 401.285 | 12039 | camera move open |
| staging-B055-push-done-f12060.png | muse/sz-next ca9c30552b | B055 (401.085-425.475) | +0.9 | 401.985 | 12060 | beat+0.9 push complete as written |
| staging-B055-hold-check-f12108.png | muse/sz-next ca9c30552b | B055 (401.085-425.475) | +2.5 | 403.585 | 12108 | beat+2.5 far-side hold check |
| staging-B055-later-f12213.png | muse/sz-next ca9c30552b | B055 (401.085-425.475) | +6.0 | 407.085 | 12213 | beat+6 |
| staging-B033-u3-last-end-f7192.png | muse/sz-next ca9c30552b | B033 (230.162-240.029) | -0.3 | 239.729 | 7192 | U3 last beat B033 end (vn3 P31 side of boundary) |
| staging-B034-u4-first-open-f7210.png | muse/sz-next ca9c30552b | B034 (240.029-247.329) | +0.3 | 240.329 | 7210 | U4 first beat B034 open (vn4 P1 side) |
| staging-B034-u4-first-f7261.png | muse/sz-next ca9c30552b | B034 (240.029-247.329) | +2.0 | 242.029 | 7261 | B034 +2s cast/readout owner |
| live-B009-sent1-f1172.png | muse/section-zero-polish cac05d6c46 | B009 (38.578-46.112) | +0.5 | 39.078 | 1172 | B009 sentence 1 landing window |
| live-B009-sent2-f1232.png | muse/section-zero-polish cac05d6c46 | B009 (38.578-46.112) | +2.5 | 41.078 | 1232 | sentence 2 "One number for every word" window |
| live-B009-sent3a-f1292.png | muse/section-zero-polish cac05d6c46 | B009 (38.578-46.112) | +4.5 | 43.078 | 1292 | sentence 3 canoe/yacht/galleon window |
| live-B009-sent3b-f1352.png | muse/section-zero-polish cac05d6c46 | B009 (38.578-46.112) | +6.5 | 45.078 | 1352 | sentence 3 late |
| live-B009-end-f1373.png | muse/section-zero-polish cac05d6c46 | B009 (38.578-46.112) | +7.2 | 45.778 | 1373 | B009 final frame before B010 |
| live-B010-carryin-f1392.png | muse/section-zero-polish cac05d6c46 | B010 (46.112-50.812) | +0.3 | 46.412 | 1392 | B010 carry-in |
| live-B010-lookup-f1443.png | muse/section-zero-polish cac05d6c46 | B010 (46.112-50.812) | +2.0 | 48.112 | 1443 | B010 lookup |
| live-B021-open-f3971.png | muse/section-zero-polish cac05d6c46 | B021 (131.859-139.793) | +0.5 | 132.359 | 3971 | B021 hinge open |
| live-B021-one-more-number-f4022.png | muse/section-zero-polish cac05d6c46 | B021 (131.859-139.793) | +2.2 | 134.059 | 4022 | "one more number" w08-w10 |
| live-B021-two-numbers-f4076.png | muse/section-zero-polish cac05d6c46 | B021 (131.859-139.793) | +4.0 | 135.859 | 4076 | "two numbers" w15-w16, readout [8,-5] check |
| live-B021-plane-f4160.png | muse/section-zero-polish cac05d6c46 | B021 (131.859-139.793) | +6.8 | 138.659 | 4160 | "plane" w28, tilt check |
| live-B021-end-f4184.png | muse/section-zero-polish cac05d6c46 | B021 (131.859-139.793) | +7.6 | 139.459 | 4184 | B021 final frame |
| live-B022-entry-f4203.png | muse/section-zero-polish cac05d6c46 | B022 (139.793-147.526) | +0.3 | 140.093 | 4203 | B022 entry |
| live-B022-galleon-f4254.png | muse/section-zero-polish cac05d6c46 | B022 (139.793-147.526) | +2.0 | 141.793 | 4254 | B022 galleon line |
| live-B032-pulse1-aswritten-f6527.png | muse/section-zero-polish cac05d6c46 | B032 (217.416-228.649) | +0.15 | 217.566 | 6527 | pulse 1 at beat+0.15 as written (pre-voice) |
| live-B032-voice-w01-f6540.png | muse/section-zero-polish cac05d6c46 | B032 (217.416-228.649) | +0.57 | 217.986 | 6540 | voice w01 onset beat+0.57 |
| live-B032-pulse2-aswritten-f6563.png | muse/section-zero-polish cac05d6c46 | B032 (217.416-228.649) | +1.353 | 218.769 | 6563 | pulse 2 at beat+1.353 as written |
| live-B032-voice-w05-f6580.png | muse/section-zero-polish cac05d6c46 | B032 (217.416-228.649) | +1.903 | 219.319 | 6580 | voice w05 "pointed" beat+1.903 (t0 1.333+lead 0.57) |
| live-B032-after-f6597.png | muse/section-zero-polish cac05d6c46 | B032 (217.416-228.649) | +2.5 | 219.916 | 6597 | after both pulses |
| live-B046-before-pulse-f9511.png | muse/section-zero-polish cac05d6c46 | B046 (315.024-318.973) | +2.0 | 317.024 | 9511 | before pulse |
| live-B046-pulse-aswritten-f9520.png | muse/section-zero-polish cac05d6c46 | B046 (315.024-318.973) | +2.3 | 317.324 | 9520 | fourth-slot pulse at beat+2.2 as written |
| live-B046-before-fourth-f9550.png | muse/section-zero-polish cac05d6c46 | B046 (315.024-318.973) | +3.3 | 318.324 | 9550 | just before "fourth" (w12, beat+3.4) |
| live-B046-fourth-spoken-f9559.png | muse/section-zero-polish cac05d6c46 | B046 (315.024-318.973) | +3.6 | 318.624 | 9559 | "fourth number" spoken |
| live-B053-open-f11263.png | muse/section-zero-polish cac05d6c46 | B053 (375.236-378.317) | +0.2 | 375.436 | 11263 | P106 dolly check: beat open |
| live-B053-mid-f11302.png | muse/section-zero-polish cac05d6c46 | B053 (375.236-378.317) | +1.5 | 376.736 | 11302 | mid-beat |
| live-B053-end-f11344.png | muse/section-zero-polish cac05d6c46 | B053 (375.236-378.317) | +2.9 | 378.136 | 11344 | beat end |
| live-B055-open-f12116.png | muse/section-zero-polish cac05d6c46 | B055 (403.663-428.054) | +0.2 | 403.863 | 12116 | camera move open |
| live-B055-push-done-f12137.png | muse/section-zero-polish cac05d6c46 | B055 (403.663-428.054) | +0.9 | 404.563 | 12137 | beat+0.9 push complete as written |
| live-B055-hold-check-f12185.png | muse/section-zero-polish cac05d6c46 | B055 (403.663-428.054) | +2.5 | 406.163 | 12185 | beat+2.5 far-side hold check |
| live-B055-later-f12290.png | muse/section-zero-polish cac05d6c46 | B055 (403.663-428.054) | +6.0 | 409.663 | 12290 | beat+6 |
| live-B033-u3-last-end-f7146.png | muse/section-zero-polish cac05d6c46 | B033 (228.649-238.516) | -0.3 | 238.216 | 7146 | U3 last beat B033 end (vn3 P31 side of boundary) |
| live-B034-u4-first-open-f7164.png | muse/section-zero-polish cac05d6c46 | B034 (238.516-245.816) | +0.3 | 238.816 | 7164 | U4 first beat B034 open (vn4 P1 side) |
| live-B034-u4-first-f7215.png | muse/section-zero-polish cac05d6c46 | B034 (238.516-245.816) | +2.0 | 240.516 | 7215 | B034 +2s cast/readout owner |

Note: vn3 P31 / vn4 P1 panel ids are not in the scene JSON; boundary frames are U3 last beat (B033) end
and U4 first beat (B034) open/+2s, the beat-level equivalent.
## Render findings (measured, extrema check on all 66 PNGs)

- Live (muse/section-zero-polish cac05d6c46): all 11 B046/B053/B055 frames are uniform #040404
  (luma extrema 4,4) — those beats render dark/empty in the live scene as extracted, while staging
  renders them. Live B009–B034 frames render normally. This is presented as evidence, not diagnosed here.
- Staging B053 open frame is pure black (0,0); mid/end render — consistent with a fade/void at beat open.
- All other 54 frames are 1280x720 with real picture content; 44 unique images of 66 (holds repeat).
