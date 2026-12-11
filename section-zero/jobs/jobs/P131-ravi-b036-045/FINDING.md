# P131 — "Ravi only" for B036–B045: premise false, no change needed (2026-12-11 06:23:49–06:25 EST)

Live 21f1423 (pipeline/wt refreshed, 0 differ).

- All 10 voice clips in b036-040 (audio-8) and b041-045 (audio-b041) have NO `voices` map and their `asset` is already a Ravi take:
  line-b036..b040-ravi and ravi-b041..b045 -> assets/audio/voice/placeholder-ravi/B0xx_voice.wav.
- Each file is byte-identical (sha256) to the P064/J0084 Ravi TTS take (plans/jobs/J0084-voice-ravi-full/wav, MANIFEST text matches current script).
- audio.js applyVoiceMode: a clip without `voices` plays its `asset` in every mode -> B036–B045 play Ravi in BOTH "Ravi only" and "My voice + Ravi".
  (Mixed = Ravi here is correct under Hadi 02:32: lines being iterated play all-Ravi; no Hadi take of current wording.)
- Film-wide simulation of Ravi mode (129 voice clips, root + all fragments): the ONLY clips that resolve to a non-Ravi file are
  B011–B030 (20 clips: b011-015 ×5, b016-020 ×5, b021-025 ×5, b026-030 ×5) = Hadi's voice. Those are owned by P051-M2 (paused, rebuild.sh ready).
- So the validator's "fallback" warning is about MIXED mode (81 lines with no Hadi take -> Ravi), not Ravi mode.

Decision: no commit, no card (a card would claim a change that didn't happen). Ravi-only becomes fully true when P051-M2 lands.
