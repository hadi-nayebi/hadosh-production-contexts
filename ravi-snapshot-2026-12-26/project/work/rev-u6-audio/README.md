# REV-U6-AUDIO: right way

Independent check of the built WAVs (not the builder's log):
from PROJ `render-slot/cpulock --job REV-U6-AUDIO -- nice -n 15 python3 work/rev-u6-audio/check_u6_audio.py`
(log: `check.log`, main problems: []). Builder rerun with
`~/workspace/tools/audioenv/bin/python3` rc 0, run log byte-identical to
`work/u6-audio/run.log`, sample hashes unchanged (voice 7e880b45…, bed
399b7b41…, mix ce55c4d4…).

- Voice-only retime: 2323 f from 2346 f (cuts −93 f, inserts +70 f).
  Every kept sample bit-identical to the watched v5 voice except 3,838
  samples inside the 4 named 20 ms fade windows at the two zero-pause
  inserts; fade block RMS moves voice→room tone and back. All 4 cuts lie
  inside measured silence (frame RMS < −50 dB); no voiced frame cut.
  Five fills are room tone: RMS −62.1…−75.5 dB, peaks −50.1…−63.1 dBFS.
- Music: bed = clean recording samples 8,257,864…11,974,664 × envelope
  exactly (max 0.998 LSB24, s24 quantization only) — one continuous run,
  no splice, restart, chime or effect can hide in it. Envelope kept
  samples equal the watched envelope mapped by the same edits; inserts
  hold a constant ducked level. In-point equals Unit 5
  `next_unit_in_sample` 8,257,864; envelope step at 5→6 is 0.000 dB;
  mix join step 0.000376 vs local p999 0.073; bed 0.5 s levels across
  the join −47.0…−41.2 dB, no drop. Mix = voice + bed (max diff 3e-8).
- Pauses: 26 interior silent runs measured on the built voice, each
  matching its findings gap transformed by map_B and inside its
  floor/ceiling (sentence 0.70–1.50, question 1.45–1.65, mid ≤1.50).
  Five inserts land at exactly 0.70 s. Drum pause ("three."→"price,")
  is 1.50 s and flagged in `sound.json` for Hadi's C2 draft.
- Loudness (ffmpeg loudnorm, `loudness.log`): GEN −14.85 LUFS,
  TP −1.89 dBTP; watched v5 −14.76 LUFS, TP −1.85.

Known-bads planted in memory (mix recomputed consistently, so detection
comes from the real checks): bed splice 1 f, restart crossfade, loud
fill ×100, voiced frame silenced, extra pause frame, stale in-point
1 f early, effect in mix, effect in bed, zero-pause fill replaced loud,
envelope restart dip — 10/10 caught.

Named limits (builder-named, accepted): fills judged by measurement,
not by ear; the two zero-pause 20 ms crossfades soften word onsets —
Hadi hears them in the C2/C4 drafts. No must-fix, no archive items.
