# VERIFY v17 (edff31f) + v18 (a7e1b7a), checked 2026-12-10 22:18–22:37 EST by 3a02fc84

Live header read at 412×915: "v18 · pushed Fri, Dec 11, 3:05 AM UTC · LATEST (a7e1b7a)". Loaded in 184.7 s, 1,629 assets, 0 failed fetches, 0 console errors, 0 HTTP 429/5xx.

## v17: B030 axis-label fade. PASS
- Live 412×915, 36 frames 188.0–196.75 s at 0.25 s steps: "Longer history", "More recent designs" and "Size" are present at full strength in every frame through B030. The only change is the planned B031 cross-fade to the word map at about 196.1–196.6 s. Evidence: evidence/live412_v18_B030.jpg
- Local render of the same JSON at 1280×720 and 30 fps, 186–197 s (330 frames). Contrast is the WCAG ratio between the text's darkest 3% and the median of its pill:
  - Longer history: min 4.87, median 4.90
  - More recent designs: min 4.72, median 4.77
  - Size: min 5.53, median 5.53
  - Largest frame-to-frame change: 0.14, at the B031 hand-off. No dip at 190.79 s any more.
- v16 vs v18, 5 fps: in v16 the labels visibly weaken from about 193.0 s on (evidence/render_v16_B030_5fps.jpg); in v18 they stay solid (evidence/render_v18_B030_5fps.jpg).
- Caveat (not a v17 defect): at 412 px portrait the video is only 232 px tall, so the labels are about 5 px high. Readable in landscape/full screen; marginal in portrait at phone size. Contrast is above WCAG AA 4.5:1 but with little margin (4.72).

## v18: B033 shutter. PASS
- Picture: first bright flash frame at 210.800 s (mean luma 127 → 232). It decays smoothly over about 0.37 s to 128 at 211.167 s.
- Sound: mix rendered from the v18 JSON by the player's audio.js. The first shutter transient is at 210.790 s, so sound leads picture by 10 ms (ITU-R BT.1359 allows a sound lead of up to 45 ms). The click sits between B032-05 (speech ends 210.50) and B033-01 (starts 211.07), so it covers no word. Its peak is -4.3 dBFS, below the B033 voice peak of -1.3 dBFS.
- Whole mix, 0–240.145 s: -14.2 LUFS integrated, true peak -1.2 dBTP, LRA 3.8 LU. Within -14 ±0.5 and ≤ -1 dBTP.
- Live: played from 209.6 s through 211.36 s without stalling. Frames at 210.6–212.0 s show the flash and print (evidence/live412_v18_B021-035.jpg).
- Limit: headless check, so the shutter's sound on the live page itself was not heard. Its timing is verified from the JSON plus the asset and the rendered mix.

## B021–035 live sweep, every 2.5 s
No missing layers, broken frames or stale-version banner.
