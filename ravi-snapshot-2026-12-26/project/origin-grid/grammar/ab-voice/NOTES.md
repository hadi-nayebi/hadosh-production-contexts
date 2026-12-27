# Unit 5 new line: A/B/C voice takes (job J20, Dec 24, 2026)

Hadi 12:52: A/B test the new line as video versions, he chooses after watching. Authorized spend $0.225 max. Spent **$0.075** (one combined request, 3 takes, per `custom-skills/section_zero_narration_fal/SKILL.md`). Balance $10.93 → **$10.86** (fal shows 2 decimals).

## Spend record
- 12:54 EST: first attempt planned 9 calls (one request per candidate). It was against Hadi's combine rule. The first POST timed out and the script stopped. Checks: the submit log was empty, fal request history showed 0 requests for Dec 24, and the balance was unchanged at 10.93. Conclusion: nothing was submitted and nothing was billed.
- 13:01 EST: ONE combined request, `U05-AB-ABC`, 438 chars, about 20 s estimated. Text: PRE + A + OR, then PRE + B + OR, then PRE + C + OR. 3 seeds, so 3 calls, $0.075. fal's free estimate matched first. House recipe: exaggeration 0.62, cfg 0.30, temperature 0.70, approved Unit 1 reference. The private log is in `hidden_files/narration/fal-submits/20261224-180110.jsonl`.
- Takes: take-1 23.36 s, take-2 22.48 s, take-3 22.24 s (24 kHz). Stored in `takes/U05-AB-ABC/`.

## Checks
- **split.py**: forced word timings plus an ASR word check, using the `narration-find/venv` python. Then a beam-5 re-transcription of each cut line on its own.
- **scorecard.py**: all 3 takes FAIL as whole takes. This is expected for this request. The 9 short neighbour sentences run fast (6.3–7.6 syll/s), and every take's C line fails the word check (below). Those rules judge whole combined takes. The per-line figures below are what matter here.

| Line | Take | Words (split / beam-5) | Gaps before / after | Line pace (syll/s) | F0 |
|---|---|---|---|---|---|
| A | 1 | PASS / "a long part" (the→a, ASR-ambiguous) | 0.82 / 0.38 s | 6.02 | 126 Hz |
| A | 2 | PASS / exact | 0.90 / **0.00, runs into "Or"** | 6.69 | 131 Hz |
| **A** | **3** | PASS / "a long part" (ambiguous) | 0.64 / 0.40 s | **5.77** | 148 Hz |
| B | 1 | PASS / "so large **and** hides" | 0.24 / 0.58 s | 5.44 | 142 Hz |
| B | 2 | PASS / exact | 0.66 / **0.00** | 5.97 | 143 Hz |
| **B** | **3** | PASS / exact | 0.42 / 0.38 s | **5.52** | 142 Hz |
| **C** | **1** | FAIL / "buries **with** sets them apart" | 0.86 / 0.66 s | **5.12** | 148 Hz |
| C | 2 | FAIL / same "with", "origin" bleed | **0.00** / 0.60 s | 4.50 | 138 Hz |
| C | 3 | FAIL / "it varies with the system apart" (wrong words) | 0.82 / 0.72 s | 5.15 | 145 Hz |

Approved per-beat pace band: 4.60–6.28 syll/s. The reference pitch is 135.5 Hz.

## Chosen takes
- **A = take 3.** Clean silence on both sides, the pace closest to target of the A takes, and the split word check passes. Beam-5 hears "a long part" instead of "the long part". A weak "the" is often heard that way, so this needs a listening check. Take 1 is the backup.
- **B = take 3.** The only B take that is word-exact in both ASR passes and has clean gaps on both sides.
- **C = take 1. FLAG.** Every take blurs "buries what sets" into "buries with sets". It reads like a tongue-twister for the model, not a one-off seed fault. Take 1 has the cleanest gaps and pace. If Hadi likes C's meaning, it needs one more solo request (3 calls, $0.075, his OK) or a reworded "but it hides what sets them apart". C is fine for the A/B video, but **do not ship C take 1 as final** without a listening check.

## Output files (48 kHz stereo 16-bit, matching u5-v2-voice.wav)
Each line is cut at the quietest point in the gap (split.py), trimmed to at most 0.15 s of room tone on each side, with 5 ms edge fades.

| File | Length | Frames @30 | Speech only | LUFS | True peak |
|---|---|---|---|---|---|
| A.wav | 3.28 s | 98 | 3.12 s (94 f) | −16.0 | −3.4 dBTP |
| B.wav | 3.33 s | 100 | 3.15 s (94 f) | −16.0 | −2.7 dBTP |
| C.wav | 3.45 s | 104 | 3.22 s (97 f) | −16.0 | −2.1 dBTP |

**Level:** all three are set to the same −16.0 LUFS so the A/B comparison is fair. That is the highest level at which every line keeps its true peak at or under −2.1 dBTP, the ceiling of u5-v2-voice.wav. The neighbour sentences in the delivered track measure −13.6 LUFS (51.2–56.5 s), and the whole voice track measures −14.7. The new line therefore sits about 2.4 dB under its neighbours, and the mix builder needs a listening check for a dip. The fal takes are peakier than the delivered narration, with a crest about 1–2 dB higher. Raising them to −13.6 would push the true peak to about 0 dBTP. A heavy limiter (tested) cost several dB of loudness, so none was applied.

Slot for the proof clip: 0.87 s gap (26 f), then the line file, then 0.87 s gap, then "Or bend them…". The window is about 26 + 98/100/104 + 26 frames.

Per-line metadata: `ab-voice.json`. Plan: `ab-plan.json`. Wrapper: `run_fal.py` (runs fal_submit.py's guards against ab-plan.json).
