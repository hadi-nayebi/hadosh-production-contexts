# U4-AUDIO-LEVELS-AUDIT (Dec 26, 2026)

Read-only levels audit of the Unit 4 GEN audio beds against locked
Unit 3: voice clearly above the music bed, no clipping, joins seamless,
music volume-only. GEN inputs are exactly `u4-v2-voice.wav` and
`u4-v2-effects.wav` plus `clean-music/units/u4-clean-bed.wav`.
Reference voice is derived exactly: locked `u3-gen.wav` mix minus
`u3-clean-bed.wav`, shutter span masked.

## Method

`audit.py` measures sample-level peak/headroom, clipped samples
(at/above 0.999), RMS, DC offset (flag above 0.002), channel RMS,
per-beat voice vs music RMS in speech windows (RMS hop edges, same
method as the voice-placement audit) and in the pause after each beat,
music low stretches (0.5 s segments under -55.0 dB), the predicted GEN
mix (voice + effects + bed summed at gain 1.0, the kit default), and
join levels/sample steps either side. Speech ratio floor 12.0 dB,
headroom floor 0.5 dB. Census universe is every .wav recursive under
the Unit 4 audio dir, `clean-music/units` and `unit3-build/audio`;
exact rel-path roles are judged, everything else named do-not-use or
other, including the same-basename pre-rollout bed.

## Known-bad first (`known-bad.log`, PASS)

Plants through classify + measure + judge together: control PASS,
clipped voice CLIPPED, hot voice NO-HEADROOM, bed louder than voice
BED-TOO-LOUD (ratio_db -4.08), DC plant DC-OFFSET, NaN voice
NONFINITE. Uppercase, composite, mix and pre-rollout file spellings
classify do-not-use, never judged as GEN inputs.

## Unit 4 result (`run.log`, `levels.csv`, `files.csv`, rerun diff-empty)

- Voice above bed on every beat: beats 13, PASS 13, ratio_db min
  20.41, median 23.70, max 28.90. Locked reference: beats 17, PASS 17,
  ratio_db min 19.63, median 24.71, max 28.62. Unit 4 voice_rms_db
  median -17.18 (range -17.53..-16.71) vs reference median -16.99;
  music under speech median -40.81 vs reference -42.94, so the bed
  sits slightly hotter under Unit 4 speech yet the worst-beat ratio
  still beats the reference worst beat.
- Pauses: pause_music_rms_db median -41.29 (reference -43.44),
  pause_voice_rms_db median -57.80 (reference -58.49): bed carries the
  pauses, voice bed is near-silent between beats. Longest voice quiet
  run 1.71 s, matching the longest pause; no dead stretch beyond the
  narration pauses.
- Beds: gen-voice peak 0.7758, peak_db -2.21, clipped 0, rms_db
  -18.41, dc_max 0.000284, channels identical (-18.41 / -18.41, mono
  duplicated). gen-effects peak 0.3056, peak_db -10.30, clipped 0;
  its nonzero span frames 698.03..724.19 measures rms_db -40.41
  against voice_rms_db -18.09 and music_rms_db -39.60 under it.
  gen-music peak 0.0777, peak_db -22.19, clipped 0, rms_db -40.97,
  dc_max 0.000002, channel RMS -40.89 / -41.06. No bed clips, no DC
  defect, no channel imbalance.
- Predicted GEN mix summed at gain 1.0: peak 0.8248, peak_db -1.67,
  headroom_db 1.67, clipped 0, rms_db -18.39. Locked reference mix
  peak_db -1.84, headroom_db 1.84, rms_db -17.99. The Unit 4 sum is
  safe but hotter at the peak; no limiter or normalise is needed or
  allowed silently.
- Music low stretches 0 (segments 130, seg_rms_db min -51.64, median
  -42.03); reference bed has low_stretches 3 at phrase ends, so Unit 4
  has no level dip the reference lacks.
- Join 3->4: tail_0.5s_db -45.10 to head_0.5s_db -44.73,
  tail_0.1s_db -45.50 to head_0.1s_db -45.40, join_step 0.000564 vs
  typical_step 0.000332: level-matched, no click-sized step, matching
  the sample-contiguous join the music audit proved.
- Join 4->5 restart: tail_0.5s_db -41.07 to head_0.5s_db -43.32,
  join_step 0.000244 vs typical_step 0.000256. The Unit 5 head
  crossfade profile (100 ms RMS) min -45.26, no dip below the Unit 4
  head profile min -45.51: the restart fades without a hole.
- Census: source_count 26, judged_count 7, named_unjudged_count 19
  (do-not-use 17, other 2). Do-not-use includes v1 beds, the mix and
  voice-effects composites, pre-rollout same-basename beds, joined and
  slice files, the Unit 6 bed and shutter/effects sources.

## Decisions written into U4-GEN-INPUTS

(1) Assemble GEN audio from exactly the three judged beds at gain 1.0
sum (kit default); prove summed peak/headroom/clipped in the GEN audio
check against peak_db -1.67 / headroom_db 1.67 / clipped 0 as built,
with no limiter, normalise or extra duck applied silently; any gain
change re-proves ratio, joins and peak. (2) Keep bed gain as built:
worst-beat speech ratio 20.41 dB already beats the locked reference
worst beat 19.63 dB; GEN check proves per-beat ratio at/above the
12.0 dB floor and reports min/median. (3) Preserve exact bed files and
in-points so join levels stay as measured (3->4 -45.10 to -44.73,
4->5 tail -41.07 to head -43.32, crossfade profile min -45.26); if
length or pause map changes, rebuild from the same in-points and
re-prove join level and step, never stretch or splice. (4) Exact
inputs only; every do-not-use census file stays out, pre-rollout
same-basename bed included. (5) Keep channel layout as built (voice
mono duplicated, music stereo -40.89 / -41.06); no mono fold-down or
channel swap.

## Limits

RMS levels, not perceptual loudness (LUFS); sample peak, not
inter-sample true peak, so encode headroom beyond headroom_db 1.67 is
unproven here. Speech windows are RMS-hop edges, not word alignments.
Predicted mix assumes the gain 1.0 bed sum; if GEN assembles from
takes plus score envelope instead, the same peak/ratio/join proofs run
on that summed result. Effects span is any-nonzero, including tail.
