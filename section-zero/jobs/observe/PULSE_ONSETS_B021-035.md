# Pulse onsets B021–B035: waveform-refined (2026-12-10 22:38–22:43 EST, lbl-std worker f0a1e613)

**Method.** Clean voice clips as placed in the fragments (`audio_runs`, scene time = clip `time[0]` + sample/sr, `sourceStart` 0). Word positions from the existing Vosk alignment (`scratch-final/audio/work/vosk_raw.json`, same model as `word_times.json`, run 17:17 on the 17:06 files; md5 of the wt and push copies match). Each target was refined on the waveform: 100 Hz–6 kHz and >2 kHz envelopes (10 ms window, 2 ms hop), plus a spectrogram. The onset is the **first consonant of the stressed syllable** (burst, frication or nasal onset). Decoding ran only through `pipeline/wt/tools/render_slot.sh`. Script: `plans/observe/work/pulse_onsets/onsets.py`. Plots (one per word, Vosk word lines in green): `plans/observe/work/pulse_onsets/*.png`. Estimated accuracy is ±10 ms for bursts and fricatives and ±20 ms for /n/, /j/ and /h/.
**Player:** the pulse peaks at `at + attack` (player.js `pulse()`, smoothstep envelope). **Rule:** `at` = onset − 0.17 with attack 0.15, so the peak lands at onset − 0.02 (inside −40..0 ms, ITU-R BT.1359-1).

| beat | word (stressed syllable) | measured onset | Vosk word start | current cue | current peak | offset now (ms, + = late) | new cue → peak | decision |
|---|---|---|---|---|---|---|---|---|
| B021 | NUM-bers (/n/) | 127.810 | 127.825 | 127.825 | 127.905 | **+95** | 127.640 → 127.790 | keep; needs the tag at rest (B021-025 F2). Acoustic prominence is on "numbers" (vowel −15 dB vs "two" −33 dB), so the "two vs numbers" ear check is settled |
| B024 | GAL-leon (/g/ burst) | 150.597 | 150.580 | 150.580 | 150.660 | **+63** | 150.427 → 150.577 | keep; yacht still 150.43–150.78 (F4b) |
| B025 | yacht (/j/) | 158.380 | 158.380 | — (planned) | — | — | 158.210 → 158.360 | add (v2 planned 158.19 → peak −40 ms, the edge of the window) |
| B028 | AR-rows (ring `pulse-origin`) | 177.355 | 177.355 | ring node | 177.46 | +105 | — | delete (arrows not on screen yet) |
| B029 | yacht (/j/) | 182.170 | 182.173 | ring node | 182.16 | −10 | 182.000 → 182.150 | ring replaced by a scale pulse (v2 had 182.003 → −17 ms; 182.000 is the exact convention) |
| B029 | LAR-ger (/l/), swell, not a pulse | 183.000 | 183.013 | swell keys | ≈182.95–183.0 | −50..0 | swell peak 182.98 | v2 planned 182.99 ± 0.02 → set 182.98 (−20 ms) |
| B030 | com-PARE (/p/ burst; word /k/ 189.945) | 190.085 | 189.925 | ring nodes ×2 | 189.83 | −255 (vs PARE) | — | delete (unnamed, two at once) |
| B032 | ca-NOE (/n/; word /k/ 199.310) | 199.365 | 199.295 | 199.295 | 199.375 | **+10** (+65 vs the word) | 199.195 → 199.345 | **keep: the only pulse in sentence 1** (see below) |
| B032 | KA-yak (/k/ burst) | 199.665 | 199.655 | 199.655 | 199.735 | **+70** | (199.495 → 199.645) | **drop**: peaks 0.36 s apart now, 0.30 s if both were corrected (< 0.5 s rule). Its capsule draw is its cue |
| B032 | ca-NOE 2nd (/n/; /k/ 204.800) | 204.860 | 204.770 | 204.770 | 204.850 | −10 (+50 vs /k/) | — | removed (v2): `capsule-canoe-again` lands on it, one cue per object |
| B032 | HO-ver (/h/), capsule target | 205.600 | 205.640 | — | — | — | capsule start 205.400 | — |
| B034 | HOUSE-boat (/h/; vowel 220.648) | 220.565 | 220.573 | 220.573 | 220.653 | **+88** | — | removed (v2): the chip is entering (teal glaze 220.13–220.53, ray 220.63–221.07) |
| B034 | SPEED-boat (/s/) | 221.370 | 221.383 | 221.383 | 221.463 | **+93** | — | removed (v2): amber glaze is entering 220.73–221.30 |
| B035 | SPEED-boat (/s/) | 229.785 | 229.818 | — (planned 229.648) | (229.798) | (+13 if built as v2) | 229.615 → 229.765 | add, with the corrected cue |

**The two onsets in the task brief were not used.** "galleon ≈150.505" is the onset of the preceding "the": its /ð/ and short vowel run 150.50–150.55, the /g/ closure 150.54–150.59, and the burst is at 150.597 (`B024_galleon.png`). "houseboat ≈220.398" is the onset of "at": the vowel after the /k/ release of "Look" starts at 220.395, /h/ at 220.565 and the "HOUSE" vowel at 220.648 (`B034_houseboat.png`). Pulsing at those times would put the peak 90–170 ms *before* the object is named. That is outside −40..0 ms, and a cue far ahead of the sound reads as unrelated.

**Every cue currently in the build is late:** +63 to +95 ms on 6 of 7 signals (the ITU detect limit is +45 ms). The +10 ms canoe value is late too, measured against the stressed /n/. Cause: cue = Vosk word start and the peak lands at cue + attack (0.08 s).

**B032, which mention keeps the pulse.** Sentence 1 ("The canoe and kayak pointed almost the same way") names two objects 0.30 s apart, so the 0.5 s rule allows only one pulse. Keep **canoe**: it is the anchor of both B032 comparisons (canoe–kayak, then canoe–hovercraft), so cueing it once ties the two together. Kayak is cued by its capsule draw. To keep one cue per object and one primary event at a time, both capsules then draw as a pair after the canoe peak: canoe 199.398, kayak 199.465 (0.20 s before /k/ 199.665, 67 ms stagger), each 0.40 s decelerate.

**Capsule draw starts** (0.20 s before the consonant onset): canoe 199.398 (local 197.265), kayak 199.465 (197.332), canoe-again 204.600 (202.467; v2 had 202.437), hovercraft 205.400 (203.267; v2 had 203.307). Local = scene − 2.1333.
