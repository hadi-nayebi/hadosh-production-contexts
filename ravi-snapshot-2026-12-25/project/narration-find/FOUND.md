# Narration find: Section Zero Units 7–14 (research, read-only)

Searched 2026-12-23, 14:42 to 15:20 EST, by a research worker for Ravi. Nothing was changed remotely: no Drive moves, shares or uploads, no repo writes, and no fal API calls that need a key. Everything downloaded went into this folder only.

## Headline

1. **The voice reference sample was found, and it still downloads from fal.** File: `approved-unit-one-voice.mp3`. It is 15.6 s long, mono, 24 kHz, 24 kbps MP3.
   - SHA-256: `85268d80787408b00ff9115cf2a1228108fe0fe062e384832af97de4d98dc21c`
   - Local copy: `fal-urls/0ab4181a_atRNYPzccMU1kyymyQ7XD_approved-unit-one-voice.mp3`
   - Source: it is the original `audio_url` of fal request `01a23523-247c-7230-bc6b-b89203d210bd` (Unit 1, beat 13), as documented in Drive `Section-Zero-Muse-delivery.md` (ID 1EwKKNlgaogETAe8ZGeBUg8hxTsUdm8ti).
   - Spoken words (by machine transcription): "…and that is Google alone, by Google's own count. Its monthly processing grew by more than 300 times in two years. To understand the scale, consider this. The usable public text written by people is estimated at 300 trillion tokens."
   - The fal URL itself is in the delivery doc. It is not repeated here because it is a private voice reference.
2. **No Hadi-clone narration of the LOCKED Unit 7–14 text exists in GitHub or Drive.** Every Hadi-clone take beyond Unit 6 was made on Dec 10–11, before Hadi locked the transcripts on Dec 13, and uses older wording.
3. **Estimate: about 113 of the 118 spoken beats need fal outright.** The other 5 beats (partial-sentence salvage) also need fal to sound consistent. Realistically, plan on all 118. The only real saving is that the reference sample now exists, so there's no need to re-create it.

## Coverage: locked Units 7–14 (118 spoken beats)

Locked text comes from `muse/sz-jobs` TRANSCRIPT_LOCKED unit-07 to unit-14 (`locked-beats.json`). Each beat was compared with every Hadi-clone take found: GitHub Dec 10 set (B001–B107) plus Drive arc-v4 set (28 takes).

| Unit | Spoken beats | Found, words match | Found, words differ (partial / close) | Missing |
|---|---:|---:|---:|---:|
| 7 | 13 | 0 | 2 partial | 11 |
| 8 | 13 | 0 | 0 | 13 |
| 9 | 11 | 0 | 1 close | 10 |
| 10 | 22 | 0 | 0 | 22 |
| 11 | 15 | 0 | 3 partial, 2 close | 10 |
| 12 | 16 | 0 | 0 | 16 |
| 13 | 17 | 0 | 0 | 17 |
| 14 | 11 | 0 | 0 | 11 |
| **Total** | **118** | **0** | **8** | **110** |

Partial means one sentence of the locked beat exists word for word inside an old take. Close means it's near-identical wording, but not exact.

| Beat | Locked sentence that exists | In which take |
|---|---|---|
| B066 | "At the tip of the house arrow, we have a local map again." (2nd sentence differs) | GitHub Dec 10 `B066.wav` |
| B081 | "Wood and stone come from nature." (other 3 sentences differ) | GitHub Dec 10 `B081.wav` |
| B095.1 | "A vessel made to travel on water." | GitHub Dec 10 `B088.wav` |
| B096 | "A vessel made to store water." | GitHub Dec 10 `B093.wav` |
| B096.1 | "Same vessel, same water." (next sentence: "This time…" vs locked "Now…") | GitHub Dec 10 `B093.wav` |
| B085 (close) | take says "That step is a translation", locked says "That trip is a translation" | Drive `B086a_voice.wav` |
| B095.2 (close) | "Each word brings its own direction" vs locked "Each word has its own direction" | GitHub Dec 10 `B088.wav` |
| B097.1 (close) | "A lantern was waiting on the far shore" vs locked "A lantern waited on the far shore" | GitHub Dec 10 `B097.wav` |

My recommendation: don't splice these. Cutting one sentence from an older take and pairing it with a new fal take means different seed and energy within a single beat. Generating the whole beat costs about the same and is cleaner.

## Audio sets found (beyond Units 1–6)

| Set | Where | Dates | Voice verdict | Text vs locked | Use for 7–14? |
|---|---|---|---|---|---|
| Dec 10 narration B001–B107, integer beats only (no B069/B070), 24 kHz mono, about 5–9 s each | GitHub `codex/direction-decision-records` (+3 other branches), `section-zero/direction/final-editable/assets/narration/`, commit 951b57c9ee | committed 2026-12-10 | Hadi clone (likely, by measurement) | pre-lock wording; 0 full matches | Only the partials above |
| Arc v4 voice delivery, 28 takes (B055, B075a … B105), 48 kHz PCM24 | Drive folder "working" (ID 1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC); manifest `HOLD-Section-Zero-Arc-v4-Voice-Delivery.md` with SHA-256s | 2026-12-11 | Hadi clone. The manifest says "Hadi's approved Section Zero reference with FAL Chatterbox". It was put ON HOLD (m-muse-010) pending wording approval. | different wording (pre-lock arc v4 script) | No (one close line, B085) |
| `unit07-narration-exec1211.mp3`, 89.9 s, 24 kHz mono. Covers ALL 13 locked Unit 7 beats word for word (B073 0.88, rest 1.0) | Drive folder "UNIT07-V6-RENDER-49180" (ID 1kzCaP6VS9KbtLpVGIQYLJb2HnfSg-ixA), file ID 1ND0gJD7urMp04n6iSyHni4kduKKLAHzF | 2026-12-14 | **NOT Hadi.** It measures as the placeholder/other TTS voice (see below). | matches locked Unit 7 | No: placeholder voice. Useful only as a timing guide (about 90 s for Unit 7). |
| `Unit9.wav` / `Unit10.wav` (4 identical copies), 106.8 s, 48 kHz stereo | Drive "Inputs" folders, 2026-12-22 | 2026-12-22 | Hadi clone | It's **Unit 5** narration ("Remember this photograph?…"), despite the names | No (Units 1–6) |
| Placeholder Ravi takes `placeholder-ravi/B0xx_ravi.wav`, `voice/alt/*_ravi.wav` | GitHub muse-polish paths, several branches; used for Units 7–14 in the `codex/section-zero-in-the-computer` review edit | Dec | Ravi TTS, never Hadi | locked text | Never count |
| `voice/lines/B006–B035`, `workshop-voice/*`, `Mix-01..13.flac`, quadrillion chunks in hadosh_academy_departments | GitHub | Nov–Dec | clone / mixes | Units 1–6 or earlier project | No |

**How voice was judged (heuristic; no listening):** MFCC mean/std speaker profile, z-scored. Known clone files (Unit 6 shipped voice, arc-v4, fal takes) sit 2.8–4.7 from the clone centroid and 7.9–9.5 from the placeholder centroid. Placeholder files sit 2.1–3.6 from placeholder and 8.6–9.2 from clone.
- Dec 10 GitHub takes: 3.1–4.6 from clone, 7.7–9.9 from placeholder → clone.
- Unit9.wav: 3.1 / 7.7 → clone.
- unit07 mp3: 8.5–8.9 from clone, 5.4–6.3 from placeholder → not clone.

It doesn't waveform-match the repo placeholder takes (r ≤ 0.12), so it's a different render, maybe another placeholder voice. A 10-second listen by Hadi would settle it. Script: `spk.py`.

## fal-hosted URLs (plain GET, no key, tested 15:05–15:18 EST)

All 19 URLs found (all in Drive `Section-Zero-Muse-delivery.md`) are **still live**. Two returned 503 at first and downloaded fine on retry. None are Unit 7–14 beats: they're the reference plus Units 2-era beats B021–B035.

| Beat | fal request id | File (in fal-urls/) | Duration | Status |
|---|---|---|---:|---|
| reference | 01a23523-247c-7230-bc6b-b89203d210bd | 0ab4181a_…approved-unit-one-voice.mp3 | 15.6 s | live |
| B021 | 01a23a0c-1c0c-7d21-ad9a-13a1bfa22b06 | 0ab4e40c_kwQcBkD-RUNyL_3IeOOKn.wav | 6.44 s | live |
| B021 | 01a23dbe-122d-7ae1-a675-0786071ff826 | 0ab4fc44_WTp1UWY-v8bRZqyHJuLYB.wav | 5.24 s | live |
| B022 | 01a23dbd-eca5-7673-8e41-f6b6a8584bc4 | 0ab4fc43_LaLFp0mA1utqwqiZdwd6O.wav | 6.96 s | live |
| B023 | 01a23dc6-6826-71d1-8528-50cc8bd5d137 | 0ab4fc7a_4LfGthoC-FF0NevuO6AdF.wav | 7.12 s | live |
| B024 | 01a23dd7-ea7e-7e33-9fc9-faeeb5b8cf89 | 0ab4fced_POx21iUacMEQV-rNy0lBc.wav | 5.24 s | live |
| B025 | 01a23dd9-76b9-7060-91ac-82ea276b6a34 | 0ab4fcf7_aaVegS6_5FS00JlaSXED4.wav | 7.16 s | live |
| B026 | 01a23ddf-b75f-7c20-be7f-b296c16fdfe0 | 0ab4fd20_013xIqIeXB9l9Yerda0l1.wav | 6.68 s | live |
| B027 | 01a23de1-32f3-7771-828f-2a2d2741a296 | 0ab4fd2a_-QUFmzAEFHEXrJZE_IS07.wav | 2.84 s | live |
| B028 | 01a23de7-ed10-7ed1-a725-d398d4f21c48 | 0ab4fd57_hudvbx5C6OemBJViiNf24.wav | 6.44 s | live |
| B029 | 01a23dea-7ede-78d0-8a76-002df29496c5 | 0ab4fd67_qwCtXilwGF8kGFn1m-UVx.wav | 8.64 s | live |
| B030 | 01a252ca-77cc-7a61-b975-e5ca3f5762d8 | 0ab58635_j1vPHv4NNhVlyBwWC1G2a.wav | 6.32 s | live |
| B031/B033 | 01a23df6-ff06-7c70-802e-bf12f0767109 | 0ab4fdb9_MxJtN_JlY6vS9k8jfCmxx.wav | 6.12 s | live (retry) |
| B032 | 01a241f9-779e-7013-8ff5-319a2bd814d0 | 0ab51800_YWoLcDF-pvuh7DbCZRiOJ.wav | 11.12 s | live (retry) |
| B033 | 01a241da-3937-7613-b04c-efe282b492b0 | 0ab51733_TzTFtVXkOKlryraUy00nP.wav | 3.40 s | live |
| B034 | 01a23e31-1cd3-7ed0-be24-897198b9170d | 0ab4ff36_flD6dEqMizZXnGicNvpvL.wav | 4.24 s | live (retry) |
| B034 final q | 01a23e32-c36d-7273-aceb-f969a4f61ea7 | 0ab4ff40_EFStxtiVdS0_d58N7fVhZ.wav | 3.76 s | live (retry) |
| B035 | 01a23fc0-16e0-7dc1-b536-aadaa12a7896 | 0ab5096c_RWvpzqwhUI0ITMvw3O8YS.wav | 5.80 s | live |
| B035 | 01a24017-511b-7c52-846c-687b0654e28c | 0ab50ba8_pyTPPoFaWd2FQAW-PL61P.wav | 6.00 s | live |

There are also 20 fal request ids with exact inputs (seed, cfg, exaggeration, temperature, text) for Unit 1 beats 1–20 in Drive `Section-Zero-FAL-Inputs-and-Recorded-Direction.json` (ID 1YAR4kJ0rNh4KU1855BPa-Qyp8iX89o5b; copy at `drive/fal-inputs.json`). That file has no media URLs. Settings used: cfg 0.27–0.40, exaggeration 0.51–0.72, temperature 0.65–0.70, per-beat seeds. Once fal is connected, its request history may hold more outputs, including the Dec 10–11 B036–B107 takes; that needs the key.

## What's still missing / next

- 118 Hadi-clone takes of the locked Unit 7–14 text. Plan to generate all with fal-ai/chatterbox and the reference above.
- When fal is connected, check request history for any post-Dec-13 takes (none found in files). Expect none.
- Ask Hadi to listen to 10 seconds of `drive/unit07-narration-exec1211.mp3` to confirm it's not his clone (measured: not clone).

## Caveats

- Voice identity comes from a spectral/MFCC heuristic, not listening.
- Text matching uses faster-whisper base.en, so small word errors are possible. A 0.8–0.9 ratio may hide a one-word difference.
- The other-repos scan covered 146 of 193 hadosh_academy_departments branch trees (audio there is Nov quadrillion chunks, not Section Zero Units 7–14). hadi-nayebi.github.io was not tree-scanned; its tree API call failed.
- `muse/sz-jobs` tree was truncated at 58,478 entries.

## Files here

- `fal-urls/`: reference + 18 beat takes, `urls.txt`, `status.txt`, `status-retry.txt`
- `drive/`: delivery doc, fal-inputs.json, arc-v4 takes + HOLD manifest, unit07 mp3, Unit9/Unit10.wav, listening table
- `coverage.json`, `locked-beats.json`, `asr-*.txt`, `spk.py`, `voiceprint.py`
