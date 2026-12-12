# Unit 1 ground truth — TIMELINE (our player JSON, scene seconds)

Source: local resolved scene (work/alt-wt root+fragments; see README/REPORT caveat — not sha-proven equal to live cc698c6). Times are SCENE seconds (what the viewer sees). Node keys are on local clocks; the root `film` clock [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]] slows 29.4–33.47 so every key after 31.35 local shows ~+2.13 s later on screen; per-group clocks also retime. Each bullet gives scene start–end (local key time in brackets) and the JSON path of the keys.
Speech t0–t1 = ASR word onsets/offsets of the voice asset placed at its /audio start. Unit ends at the end of "Let's try the simplest thing." (B009, first sentence).

[0.00–4.62] B001 "Have you ever wondered how a language model turns words into numbers without losing their meaning?"
  - voice: voice-01 (Hadi take) `assets/opening/assets/voice-01.wav` placed at 0 s; beat window 0–5.267 — /beats/0/written/narration
  - 1.07–1.90 [local 1.265–2.1014] `flash1-bezel-spill` opacity pulse 0..0.93 back to 0, peak 1.34 (default) — /root/children/0/children/8/children/0/children/0/tracks/opacity
  - 1.07–1.90 [local 1.265–2.1014] `flash1-glow` opacity pulse 0..0.56 back to 0, peak 1.33 (default) — /root/children/0/children/8/children/1/children/0/tracks/opacity
  - 1.09–1.76 [local 1.2889–1.9581] `flash1-glare` opacity pulse 0..0.76 back to 0, peak 1.307 (default) — /root/children/0/children/8/children/2/children/0/tracks/opacity
  - 1.20–1.66 [local 1.2–1.66] `crt-llm` revealRight 0→1 (default,linear) — /root/children/0/children/7/children/0/children/0/tracks/revealRight
  - 1.20–22.50 [local 1.2–21.9333] `crt-llm` opacity 0.85→0 (default) — /root/children/0/children/7/children/0/children/0/tracks/opacity
  - 1.27–1.70 [local 1.265–1.6952] `screen-wakes` opacity 0→1 (default) — /root/children/0/children/4/children/6/tracks/opacity
  - 1.72–1.81 [local 2.205–2.3439] `words-dot` opacity 1→0 (default,smooth) — /root/children/0/children/10/children/2/tracks/opacity
  - 1.72–2.30 [local 2.205–2.9] `words-label` x 389.5→290.5 (linear) — /root/children/0/children/10/children/1/tracks/x
  - 1.72–2.30 [local 2.205–2.9] `words-label` y.base 362→475 (linear) — /root/children/0/children/10/children/1/tracks/y/base
  - 1.72–2.33 [local 2.205–2.9097] `words-label` scale 0.01→1 (linear) — /root/children/0/children/10/children/1/tracks/scale
  - 1.72–2.30 [local 2.205–2.9] `words-shadow` x 395.17→296.17 (linear) — /root/children/0/children/10/children/0/tracks/x
  - 1.72–2.30 [local 2.205–2.9] `words-shadow` y 539.885→531.115 (linear) — /root/children/0/children/10/children/0/tracks/y
  - 1.72–2.33 [local 2.205–2.9097] `words-shadow` opacity.base 0→0.7 (linear) — /root/children/0/children/10/children/0/tracks/opacity/base
  - 1.72–2.33 [local 2.205–2.9097] `words-shadow` scale.base 0.0098→0.98 (linear) — /root/children/0/children/10/children/0/tracks/scale/base
  - 1.72–2.74 [local 2.205–3.03] `words-shadow` blur 1→0 (default) — /root/children/0/children/10/children/0/tracks/blur
  - 2.47–2.93 [local 2.865–3.4] `numbers-label` x 831.1395→569.5 (linear) — /root/children/0/children/11/children/1/tracks/x
  - 2.47–2.93 [local 2.865–3.4] `numbers-label` y.base 296.0826→380 (linear) — /root/children/0/children/11/children/1/tracks/y/base
  - 2.47–6.14 [local 2.865–5.7711] `numbers-label` scale 0.009→0.04 (default,linear) — /root/children/0/children/11/children/1/tracks/scale
  - 2.47–2.93 [local 2.865–3.4] `numbers-shadow` x 838.1295→576.49 (linear) — /root/children/0/children/11/children/0/tracks/x
  - 2.47–2.93 [local 2.865–3.4] `numbers-shadow` y 449.1826→443.1 (linear) — /root/children/0/children/11/children/0/tracks/y
  - 2.47–6.14 [local 2.865–5.7711] `numbers-shadow` opacity.base pulse 0..0.7 back to 0, peak 2.937 (default,linear) — /root/children/0/children/11/children/0/tracks/opacity/base
  - 2.47–2.94 [local 2.865–3.4015] `numbers-shadow` scale.base 0.0088→0.98 (linear) — /root/children/0/children/11/children/0/tracks/scale/base
  - 2.47–3.18 [local 2.865–3.6] `numbers-shadow` blur 1→0 (default) — /root/children/0/children/11/children/0/tracks/blur
  - 2.51–2.55 [local 2.9097–2.9544] `numbers-dot` opacity 1→0 (default) — /root/children/0/children/11/children/2/children/0/tracks/opacity
  - cues: words-land 2.3; numbers-land 2.9333 — /cues

[5.30–8.88] B002 "Suppose I gave you every word in English, and asked you to do one thing."
  - voice: voice-02 (Hadi take) `assets/opening/assets/voice-02.wav` placed at 5.3 s; beat window 5.267–9.367 — /beats/1/written/narration
  - 2.47–6.14 [local 2.865–5.7711] `numbers-label` scale 0.009→0.04 (default,linear) — /root/children/0/children/11/children/1/tracks/scale
  - 5.44–6.14 [local 5.4178–5.7711] `numbers-label` opacity 1→0 (default) — /root/children/0/children/11/children/1/tracks/opacity
  - 2.47–6.14 [local 2.865–5.7711] `numbers-shadow` opacity.base pulse 0..0.7 back to 0, peak 2.937 (default,linear) — /root/children/0/children/11/children/0/tracks/opacity/base
  - 5.74–6.39 [local 5.7711–6.2717] `turning-page-1` opacity pulse 0..1 back to 0, peak 5.817 (default) — /root/children/0/children/9/children/2/tracks/opacity
  - 6.16–6.77 [local 6.095–6.5661] `turning-page-2` opacity pulse 0..1 back to 0, peak 6.237 (default) — /root/children/0/children/9/children/3/tracks/opacity
  - 6.27–7.00 [local 6.89–7.5667] `english-label` x 372→559.0 (linear) — /root/children/0/children/12/children/2/tracks/x
  - 6.27–7.00 [local 6.89–7.5667] `english-label` y.base 353→471.0 (linear) — /root/children/0/children/12/children/2/tracks/y/base
  - 6.27–9.99 [local 6.89–10.0835] `english-label` scale 0.015→0.045 (default,linear) — /root/children/0/children/12/children/2/tracks/scale
  - 6.27–7.00 [local 6.89–7.5667] `english-shadow` x 353.69→540.69 (linear) — /root/children/0/children/12/children/0/tracks/x
  - 6.27–7.00 [local 6.89–7.5667] `english-shadow` y 569.16→533.84 (linear) — /root/children/0/children/12/children/0/tracks/y
  - 6.27–6.99 [local 6.89–7.5554] `english-shadow` opacity.base 0→0.57 (default) — /root/children/0/children/12/children/0/tracks/opacity/base
  - 6.27–7.08 [local 6.89–7.65] `english-shadow` blur 1→0 (default) — /root/children/0/children/12/children/0/tracks/blur
  - 6.27–6.99 [local 6.89–7.5554] `english-shadow-silhouette` scale.base 0.015→1.0 (default,linear) — /root/children/0/children/12/children/0/children/0/tracks/scale/base
  - 6.58–7.19 [local 6.4189–6.89] `turning-page-3` opacity pulse 0..1 back to 0, peak 6.657 (default) — /root/children/0/children/9/children/4/tracks/opacity
  - cues: english-land 7 — /cues

[9.37–13.99] B003 "Turn each word into numbers in such a way that a computer could understand what they mean."
  - voice: voice-03 (Hadi take) `assets/opening/assets/voice-03.wav` placed at 9.3666 s; beat window 9.367–14.1 — /beats/2/written/narration
  - 6.27–9.99 [local 6.89–10.0835] `english-label` scale 0.015→0.045 (default,linear) — /root/children/0/children/12/children/2/tracks/scale
  - 9.60–9.99 [local 9.6424–10.0835] `english-label` opacity 1→0 (default) — /root/children/0/children/12/children/2/tracks/opacity
  - 9.60–9.99 [local 9.6424–10.0835] `english-shadow-held` scale 1→0.045 (default) — /root/children/0/children/12/children/1/tracks/scale
  - 9.60–9.99 [local 9.6424–10.0835] `english-shadow-held` opacity 0.57→0 (default) — /root/children/0/children/12/children/1/tracks/opacity
  - 9.60–10.40 [local 10.3317–11.2] `count-label` x 831.1395→566.5 (linear) — /root/children/0/children/13/children/1/tracks/x
  - 9.60–10.40 [local 10.3317–11.2] `count-label` y.base 296.0826→379 (linear) — /root/children/0/children/13/children/1/tracks/y/base
  - 9.60–10.38 [local 10.3317–11.1786] `count-label` scale 0.009→1 (linear) — /root/children/0/children/13/children/1/tracks/scale
  - 9.60–10.45 [local 10.3317–11.2492] `count-label` pose 0→20 (hold) — /root/children/0/children/13/children/1/tracks/pose
  - 9.60–10.40 [local 10.3317–11.2] `count-shadow` x 838.1295→573.49 (linear) — /root/children/0/children/13/children/0/tracks/x
  - 9.60–10.40 [local 10.3317–11.2] `count-shadow` y 449.1826→442.1 (linear) — /root/children/0/children/13/children/0/tracks/y
  - 9.60–10.42 [local 10.3317–11.2139] `count-shadow` opacity.base 0→0.6909 (linear) — /root/children/0/children/13/children/0/tracks/opacity/base
  - 9.60–10.38 [local 10.3317–11.1786] `count-shadow` scale.base 0.0088→0.98 (linear) — /root/children/0/children/13/children/0/tracks/scale/base
  - 9.60–10.68 [local 10.3317–11.4667] `count-shadow` blur 1→0 (default) — /root/children/0/children/13/children/0/tracks/blur
  - 9.60–10.45 [local 10.3317–11.2492] `count-shadow-silhouette` pose 0→20 (hold) — /root/children/0/children/13/children/0/children/0/tracks/pose
  - 9.60–10.40 [local 9.6–10.4] `curl-arrow` pose 0→31 (default,linear,smooth) — /root/children/0/children/14/children/0/tracks/pose
  - 11.00–11.50 [local 11–11.5] `curl-arrow` opacity 1→0 (default) — /root/children/0/children/14/children/0/tracks/opacity
  - 9.66–9.71 [local 10.4022–10.4728] `count-dot` opacity 1→0 (default) — /root/children/0/children/13/children/2/children/0/tracks/opacity
  - 12.15–12.63 [local 12.1526–12.6331] `flash2-bezel-spill` opacity pulse 0..0.744 back to 0, peak 12.317 (default) — /root/children/0/children/8/children/3/children/0/tracks/opacity
  - 12.15–12.63 [local 12.1526–12.6331] `flash2-glow` opacity pulse 0..0.448 back to 0, peak 12.31 (default) — /root/children/0/children/8/children/4/children/0/tracks/opacity
  - 12.17–12.55 [local 12.1717–12.5517] `flash2-glare` opacity pulse 0..0.608 back to 0, peak 12.297 (default) — /root/children/0/children/8/children/5/children/0/tracks/opacity
  - cues: count-land 10.4 — /cues

[14.57–15.39] B004 "Where would you begin?"
  - voice: voice-04 (Hadi take) `assets/opening/assets/voice-04.wav` placed at 14.5666 s; beat window 14.1–16.267 — /beats/3/written/narration
  - 14.71–14.96 [local 14.71–14.962] `card` pose 0→9 (default) — /root/children/0/children/15/children/0/children/0/children/1/tracks/pose
  - 14.71–15.01 [local 14.71–15.01] `card` opacity 0→1 (default,smooth) — /root/children/0/children/15/children/0/children/0/children/1/tracks/opacity
  - 14.71–14.96 [local 14.71–14.962] `paper-contact` pose 0→9 (default) — /root/children/0/children/15/children/0/children/0/children/0/tracks/pose
  - 14.71–15.01 [local 14.71–15.01] `paper-contact` opacity 0→0.66 (default,smooth) — /root/children/0/children/15/children/0/children/0/children/0/tracks/opacity
  - 14.82–15.07 [local 14.82–15.065] `pencil` pose 0→5 (default) — /root/children/0/children/15/children/1/children/0/children/0/children/1/tracks/pose
  - 14.82–15.07 [local 14.82–15.065] `pencil-contact` pose 0→5 (default) — /root/children/0/children/15/children/1/children/0/children/0/children/0/tracks/pose
  - 14.82–15.15 [local 14.82–15.1467] `pencil-flight` x -20→-69.6 (default,linear) — /root/children/0/children/15/children/1/children/0/children/0/tracks/x
  - 14.82–15.15 [local 14.82–15.1467] `pencil-flight` y -23→-3.3 (default,linear) — /root/children/0/children/15/children/1/children/0/children/0/tracks/y
  - 14.82–15.07 [local 14.82–15.07] `pencil-flight` opacity 0→1 (default,smooth) — /root/children/0/children/15/children/1/children/0/children/0/tracks/opacity
  - 15.15–15.76 [local 15.1467–15.6907] `mark` revealRight 0.03→1 (linear) — /root/children/0/children/15/children/2/children/0/children/1/tracks/revealRight
  - 15.15–17.16 [local 15.1467–16.5915] `pencil-flight-2` x -69.6→89 (linear) — /root/children/0/children/15/children/2/children/0/children/5/children/0/tracks/x
  - 15.15–17.16 [local 15.1467–16.5915] `pencil-flight-2` y -3.3→9 (linear) — /root/children/0/children/15/children/2/children/0/children/5/children/0/tracks/y
  - cues: question-start 14.5667; card-reveal 14.71; pencil-entry 14.82; fork-motion 16.1; junction-trace 16.2564; meaning-turn 14.57; attempt-motion 15.146666666666667 — /cues

[16.67–19.67] B005 "At a few points, we will stop just where that idea runs into trouble."
  - voice: voice-05 (Hadi take) `assets/opening/assets/voice-05.wav` placed at 16.6666 s; beat window 16.267–20.3 — /beats/4/written/narration
  - 15.15–17.16 [local 15.1467–16.5915] `pencil-flight-2` x -69.6→89 (linear) — /root/children/0/children/15/children/2/children/0/children/5/children/0/tracks/x
  - 15.15–17.16 [local 15.1467–16.5915] `pencil-flight-2` y -3.3→9 (linear) — /root/children/0/children/15/children/2/children/0/children/5/children/0/tracks/y
  - 16.52–19.71 [local 16.1–19.6] `writing-angle` angle 0→-5 (hold) — /root/children/0/children/15/children/2/children/0/children/5/children/0/children/1/tracks/angle
  - 16.72–18.04 [local 16.2564–17.466733] `junction-ring` x 598.58→686.0 (linear) — /root/children/0/children/15/children/2/children/0/children/4/tracks/x
  - 16.72–18.04 [local 16.2564–17.466733] `junction-ring` y 634.1761→634.0 (linear) — /root/children/0/children/15/children/2/children/0/children/4/tracks/y
  - 19.93–21.89 [local 20.2948–21.3266] `junction-ring` brightness pulse 1..1.33 back to 1, peak 20.203 (default) — /root/children/0/children/15/children/2/children/0/children/4/tracks/brightness
  - cues: fork-upper 18.83; fork-lower 18.9578 — /cues

[20.17–23.43] B006 "Before the answer appears, try to find the next move."
  - voice: voice-006 (Hadi take) `assets/voice/lines/B006_find-the-next-move.wav` placed at 20.17 s; beat window 20.3–23.9 — /beats/5/written/narration
  - 19.93–21.89 [local 20.2948–21.3266] `junction-ring` brightness pulse 1..1.33 back to 1, peak 20.203 (default) — /root/children/0/children/15/children/2/children/0/children/4/tracks/brightness
  - cues: screen-diagram 21.78978944332276; screen-step 22.349533333333333 — /cues

[23.57–31.50] B007 "Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built."
  - voice: voice-07 (Ravi TTS placeholder) `assets/audio/voice/placeholder-ravi/B007_ravi.wav` placed at 23.565 s; beat window 23.9–33.478 — /beats/6/written/narration
  - 23.90–31.95 [local 23.333333333333332–29.64931773879142] `b8-crt-step` opacity 1→0 (default) — /root/children/0/children/7/children/2/children/1/children/0/tracks/opacity
  - 25.59–26.02 [local 25.0233–25.45] `b8-words` scale pulse 1..1.125 back to 1, peak 25.77 (default) — /root/children/0/children/10/children/3/children/1/children/0/children/0/tracks/scale
  - 26.09–26.77 [local 25.5233–26.2] `b8-numbers` scale.base pulse 1..1.18 back to 1, peak 26.257 (default) — /root/children/0/children/13/children/3/children/1/children/0/children/0/tracks/scale/base
  - 26.09–26.72 [local 25.5233–26.15] `b8-numbers` brightness pulse 1..1.55 back to 1, peak 26.217 (default) — /root/children/0/children/13/children/3/children/1/children/0/children/0/tracks/brightness
  - 26.09–26.66 [local 25.5233–26.089966666666665] `numeral-reflection` pose 0→17 (hold) — /root/children/0/children/13/children/3/children/2/children/0/children/0/tracks/pose
  - 26.09–26.69 [local 25.5233–26.15] `numeral-reflection` scale pulse 1..1.1 back to 1, peak 26.257 (default) — /root/children/0/children/13/children/3/children/2/children/0/children/0/tracks/scale
  - 27.90–33.11 [local 27.9–31.0667] `bulb-unlit` opacity pulse 0..1 back to 0, peak 28.57 (default) — /root/children/0/children/6/children/0/tracks/opacity
  - 27.94–33.14 [local 27.3733–30.5233] `title-warm-tint` opacity pulse 0..0.16 back to 0, peak 28.25 (default) — /root/children/0/children/3/children/0/children/3/tracks/opacity
  - 28.50–33.15 [local 28.5–31.1] `bulb-lit` opacity pulse 0..1 back to 0, peak 29.033 (default) — /root/children/0/children/6/children/1/tracks/opacity
  - 28.71–29.34 [local 28.14–28.77] `b8-rear-daylight` opacity pulse 0..0.52 back to 0, peak 28.857 (default) — /root/children/0/children/3/children/0/children/0/children/0/tracks/opacity
  - 28.73–29.26 [local 28.16–28.69] `b8-transformer` y 82→35 (default) — /root/children/0/children/3/children/0/children/2/children/0/children/0/tracks/y
  - 28.73–29.26 [local 28.16–28.69] `transformer-warm` y 82→35 (default) — /root/children/0/children/3/children/0/children/3/children/0/children/0/tracks/y
  - 28.77–29.26 [local 28.2–28.69] `b8-title-contact` opacity 0→0.55 (default) — /root/children/0/children/3/children/0/children/1/children/0/tracks/opacity
  - 31.46–31.95 [local 29.293333333333333–29.64931773879142] `b8-crt-diagram` opacity 0.95→0 (default) — /root/children/0/children/7/children/2/children/0/children/0/tracks/opacity
  - 31.73–32.23 [local 29.487777777777772–29.858771929824563] `b8-google` opacity 0→1 (default) — /root/children/0/children/7/children/2/children/2/children/0/tracks/opacity
  - 31.95–32.23 [local 29.64931773879142–29.858771929824563] `b8-google` revealDown 0→1 (default) — /root/children/0/children/7/children/2/children/2/children/0/tracks/revealDown
  - cues: say-numbers-b007 26.115 — /cues

[33.58–37.72] B008 "And the picture you develop here will be one of our tools throughout the rest of the series."
  - voice: voice-08 (Hadi take) `assets/opening/assets/voice-08.wav` placed at 33.5783 s; beat window 33.478–38.578 — /beats/7/written/narration
  - 33.82–34.87 [local 30.916666666666668–31.96666666666667] `handoff-writing-set` x 0→22 (default) — /root/children/0/children/15/children/4/children/0/children/0/tracks/x
  - 33.82–34.87 [local 30.916666666666668–31.96666666666667] `handoff-writing-set` y 0→148 (default) — /root/children/0/children/15/children/4/children/0/children/0/tracks/y
  - 34.23–35.65 [local 31.33–32.75] `handoff-numbers` scale 1→0.56 (default) — /root/children/0/children/13/children/4/children/1/children/0/children/0/tracks/scale
  - 34.68–35.65 [local 31.78–32.75] `handoff-numbers` opacity 1→0 (default) — /root/children/0/children/13/children/4/children/1/children/0/children/0/tracks/opacity
  - 34.23–35.65 [local 31.33–32.75] `handoff-numbers-shadow` opacity 0.7→0 (default) — /root/children/0/children/13/children/4/children/0/children/0/children/0/tracks/opacity
  - 34.23–35.65 [local 31.33–32.75] `handoff-numbers-shadow` scale 0.98→0.55 (default) — /root/children/0/children/13/children/4/children/0/children/0/children/0/tracks/scale
  - 34.23–35.65 [local 31.33–32.75] `handoff-words` scale 1→0.56 (default) — /root/children/0/children/10/children/4/children/1/children/0/children/0/tracks/scale
  - 34.68–35.65 [local 31.78–32.75] `handoff-words` opacity 1→0 (default) — /root/children/0/children/10/children/4/children/1/children/0/children/0/tracks/opacity
  - 34.23–35.65 [local 31.33–32.75] `handoff-words-shadow` opacity 0.7→0 (default) — /root/children/0/children/10/children/4/children/0/children/0/children/0/tracks/opacity
  - 34.23–35.65 [local 31.33–32.75] `handoff-words-shadow` scale 0.98→0.55 (default) — /root/children/0/children/10/children/4/children/0/children/0/children/0/tracks/scale
  - 35.12–35.95 [local 32.21666666666667–33.04666666666667] `handoff-google` opacity 1→0 (default) — /root/children/0/children/7/children/3/children/2/children/0/tracks/opacity
  - 35.12–35.95 [local 32.21666666666667–33.04666666666667] `handoff-rear-bench-mask` opacity 1→0 (default) — /root/children/0/children/3/children/1/children/2/children/0/tracks/opacity
  - 35.12–35.95 [local 32.21666666666667–33.04666666666667] `handoff-title-contact` opacity 0.55→0 (default) — /root/children/0/children/3/children/1/children/1/children/0/tracks/opacity
  - 35.57–35.95 [local 32.67–33.05] `handoff-screen-wakes` opacity 1→0 (default) — /root/children/0/children/4/children/8/children/6/children/0/tracks/opacity
  - 36.34–36.52 [local 33.44–33.62] `handoff-book-shadow` opacity 0.41→0 (default) — /root/children/0/children/9/children/6/children/0/children/0/tracks/opacity
  - 36.34–36.52 [local 33.44–33.62] `handoff-rest-shadow` opacity 0→0.73 (default) — /root/children/0/children/9/children/6/children/0/children/1/tracks/opacity
  - 37.53–38.08 [local 34.63333333333333–35.18333333333333] `tray-contact-shadow` opacity 0→0.6 (default) — /root/children/0/children/16/children/0/children/0/tracks/opacity
  - 37.53–37.93 [local 34.63333333333333–35.03333333333333] `tray-contact-shadow` scale 1.13→1 (default) — /root/children/0/children/16/children/0/children/0/tracks/scale
  - 37.53–38.08 [local 34.63333333333333–35.18333333333333] `tray-landing` y 350.0→405 (default,linear) — /root/children/0/children/16/children/0/children/1/tracks/y
  - 37.53–37.66 [local 34.63333333333333–34.763333333333335] `tray-landing` opacity 0→1 (default) — /root/children/0/children/16/children/0/children/1/tracks/opacity
  - 37.53–37.90 [local 34.633333–35.003333] `tray-landing` pose 0.0→5.0 (linear) — /root/children/0/children/16/children/0/children/1/tracks/pose
  - cues: rise-start 35.9333333333; overhead-settle 38.0666666667; rule-start 38.1133333333 — /cues

[38.21–40.09] B009 "Let’s try the simplest thing."
  - voice: voice-09 (Hadi take) `assets/opening/assets/one-number/voice-09.wav` placed at 38.2117 s; beat window 38.578–46.112 — /beats/8/written/narration
  - 38.74–41.10 [local 36.6–38.9667] `book-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 38.74–41.10 [local 36.6–38.9667] `book-shadow-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 38.84–40.51 [local 36.7–38.3794] `book-shadow-pass` opacity 0.73→0 (default) — /root/children/0/children/5/children/1/tracks/opacity
  - 38.74–41.10 [local 36.6–38.9667] `book-soft-shadow-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 39.96–40.51 [local 37.8256–38.3794] `book-soft-shadow-pass` opacity 0→1 (default) — /root/children/0/children/5/children/2/tracks/opacity
  - 38.74–41.10 [local 36.6–38.9667] `room-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 38.74–41.10 [local 36.6–38.9667] `tray-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 38.74–40.94 [local 36.6–38.8] `tray-pass` x 184.5→74.4037 (linear) — /root/children/0/children/5/children/4/tracks/x
  - 38.74–40.94 [local 36.6–38.8] `tray-pass` y 199.2→125.9185 (linear) — /root/children/0/children/5/children/4/tracks/y
  - 38.74–41.10 [local 36.6–38.9667] `tray-shadow-pass` pose 0→55.0 (linear) — /tracks/camera-push-pose
  - 38.74–40.94 [local 36.6–38.8] `tray-shadow-pass` x 184.5→74.4037 (linear) — /root/children/0/children/5/children/0/tracks/x
  - 38.74–40.94 [local 36.6–38.8] `tray-shadow-pass` y 199.2→125.9185 (linear) — /root/children/0/children/5/children/0/tracks/y
  - CAMERA 38.74–40.94 [local 36.6–38.8, camera clock] push.x 0.0→-121.08 (linear) — /cameras/push/tracks/x
  - CAMERA 38.74–40.97 [local 36.6–38.8333, camera clock] push.y 0.0→-204.9122 (linear) — /cameras/push/tracks/y
  - CAMERA 38.74–40.90 [local 36.6–38.7667, camera clock] push.scale 1.0→1.627339 (linear) — /cameras/push/tracks/scale
  - cues: rule-finish 38.9483333333; word-canoe 39.5133333333; value-2 40.0533333333 — /cues
