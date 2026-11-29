# Hadi's review of r2 (2026-11-28)

Reviewed: `claude-cut-r2.mp4` (commit 3af0c78, SHA-256 6616b259…). Score: **−10 / 100**. Overall verdict: it still reads as a slide presentation, not a motion-graphic film. Values for size, weight and level were chosen without research.

The verbatim review is `r2-hadi-verbatim.md`; each point below traces to a sentence there. Each point below must be resolved, with the rule from `cut/STANDARDS.md` it now follows, or answered in the r3 plan.

## Audio

1. **Cold-open channel change** (0:00–0:07). The tuning effect is too faint, and the voices run straight into one another. Each change needs an obvious tuning sound and a beat of silence. The final change into Hadi's voice must land as a new channel. (A5, A7)
2. **Agent voices recede** as the camera pulls back and the words turn into dots. Their level falls with the zoom.
3. **Effects compete with narration** throughout, worst at "What set this in motion" and in all of Unit 4. Voice, music and effect levels must come from established practice. (A2–A5)
4. **Unit 3 has a continuous noise bed** (the synthesized room tone). Remove it. (A6)
5. **Unit 4 chalk sound** reads as crumpling paper and is louder than the speech. Replace it. (A3, A7)
6. **"Think about it"**: keep the effect, and cut the pause after it to about 50–60% of its current length.
7. **L13 "are read in another language"**, in the Unit 2 examples, is spoken as "reed". Respell it for the voice regeneration (for example "red", or phonetic spelling). A1 "contract read" has the same past-tense word and is respelled too.
8. **L01** becomes "Did you know 3.2 quadrillion tokens are processed every month?"

## Text and lines

9. **2024 / 2026 labels** need to be about 2–3× larger. Every other piece of on-screen text needs the same check. (T1, T2)
10. **Unit 3 words** are barely legible. (T1)
11. **Unit 4 writing and timeline** are too small and thin. (T1, L4)
12. **Strokes are too thin everywhere**: icons, Unit 2 example borders, the timeline, chalk. (L1–L4)

## Framing and composition

13. **×10 shot**: the camera pushes in before "ten times" is said, and the numbers leave the frame at about ×5. (I5, T5)
14. **"Electron stream" / "token stream"** are left-aligned and exit the frame during the zoom. Center them so they stay in frame. (T5)
15. **Unit 3 uses about 10% of the frame**, with lines crossing words. (I2, I3)

## Visual approach

16. **The swarm** still doesn't read as a real murmuration or school of fish. The spoken tokens must visibly become the flock, then form the number when Hadi's voice comes in.
17. **Physical vs cognitive power** repeats one engine icon and one dot web. Use distinct images: industrial-revolution outcomes on one side, human problem-solving on the other. (I4)
18. **Unit 3 dotted lines**: the static lines of dots have no purpose. Remove them, or make them a moving flock.
19. **Units 3 and 4 look like slides.** Use real image assets with alpha instead of vector drawings. The desk is a real desktop with objects, not a flat brown plane. Chalk must look hand-drawn, not typed text and straight lines. (I1, L4)
20. **No scenes.** Every unit plays on a plain background with assets floating on it. Every unit must happen inside a deliberately chosen place, such as a classroom for the board or a library for Unit 3. Without a scene it's a slideshow. (I6)
21. **Symbols too small, not only too thin.** Hadi: "The individual symbols are too thin and small for the video, which so much real estate we have on the frame." Every symbol or object that carries meaning on its own must be large enough to recognise on a phone. (I9)
22. **The blackboard's colour was a random choice.** It must be a real board, photographed, with a real slate surface, frame and rail, not a chosen fill colour. (I1, L4)

## Hadi's r3 sound review of the Unit 1 opening (2026-11-28 21:38 and 21:54 ET)

Traced to the last two sections of `r2-hadi-verbatim.md`. Resolved in PLAN 1.0–1.6, §4 and §6.

23. **S1 Effects too loud, coming and going** at the opening. Gap effects stay ≥ 10 dB under the narration. (A5)
24. **S2 Radio voices 50–60% down and receding** (repeats P2). The robots were louder than the narrator. (A8)
25. **S3 Horn-like sound effects.** The delivered tuning sweeps are pure tones; dropped, and every effect's content is measured at intake. (A7)
26. **S4 A list of clips, not a radio.** The radio is one continuous tuner whose stations rise from and sink into static with the dial. (A8)
27. **S5 Approved (r3b).** Double the pause before the narrator (0.40 → 0.80 s), then seal it. Locked in `plan/locked/u1-radio.json`.
28. **S6 The radio must fade until barely audible** before the narrator (11:37 and 11:40 ET; repeats P2 and S2). One steady fade, linear in dB, from A1's first word to A4's last (−8 → −30 dB in the mix); the listening copies had hidden it (one-pass loudnorm), so every copy is now mastered with the film's static gain and checked against the mix (`render.mjs listen`). Approved and locked as r3e (11:42 ET). (A8)
29. **S7 Every sound effect at half volume, never competing with speech** (14:31 ET). Effects bus −10 dB (f126471; "half as loud" ≈ −10 dB, explainer-audio-mix §4); measured in the full mix by the live session at 16–40 dB under the narration. The locked radio (S5/S6) is on the agents bus and unchanged. Gate: audioqa A3/A5 on the candidate, and the per-effect table must show every effect at least 10 dB further down than before.
30. **S8 One final film with every request in it** (14:40 ET): the "red" retake (L13) must be the one heard, and Unit 2 must keep the film's pace. Unit 2 r3 is in the film (six units on the narration timeline, `assets/audio/narration/L13.wav`; ae4d53d, 169cc4e); the r2 unit is retired and `tools/preflight.py` fails if it, or an old master clip with an approved retake, is in the film. Gate: L13 heard as "red" on the candidate; Unit 2 runs to `plan/timeline.json`.
31. **S9 No sound effect over a black screen** (14:48 ET). STANDARDS A10, measured by `tools/fx_black.mjs` wherever the effects stem sounds, and run by `preflight.py --stems`. On the 169cc4e sources: 160 sounding moments, darkest frame under an effect luma 181/255: PASS.
32. **S10 Nothing is delivered unless every file is final** (14:52 ET): the compiler, the JSON and the assets. `tools/preflight.py` (retired units, placeholders, rejected files by SHA, old clips with retakes, locks, validator, effect levels, A10) must pass before any delivery render. On the 169cc4e sources plus this run: PREFLIGHT PASSED.
