# U4-MUSIC-AUDIT (Dec 26, 2026)

Read-only audit of the music the Unit 4 GEN build will use, against Hadi's
rule: within a unit one continuous unedited run, only volume may change,
sound effects separate and never baked into the music.

## Method

`audit.py` fits every segment of a bed as gain(t) x the clean recording
(`clean-music/src/workshop-score.f32.wav`) at the expected contiguous
offset, gain re-fitted every 400 samples, segments of 0.5 s. Residual RMS
above -65.0 dB in a segment flags BAKED-OR-SPLICE: something besides the
recording at that offset is present (baked effect, splice, loop, cut).
Segment RMS below -55.0 dB flags LOW; two or more in a row is a level dip
stretch. Clean beds measure at most -76.0 dB residual, so the flag line
sits between clean and baked with margin both ways. Every candidate file
in the three audio dirs gets an exact-name role in `files.csv`; a variant
name is UNJUDGED and named, never silently judged.

## Known-bad first (`known-bad.log`, PASS)

- Old Unit 6 score with baked chimes: 15 segments flagged, residual max
  -51.7 dB.
- Old Unit 4 score with baked shutter: flagged at t 23.0 and t 23.5,
  residual max -40.3 dB.
- Reference locked Unit 3 clean run: 273 segments, baked flags only in
  the crossfade second (t 0.0 and t 0.5), no low stretch; rms_min_db
  -56.2 is single phrase-end segments, never a stretch.
- Plants on the clean bed: loop splice, level dip and baked shutter all
  flagged in their planted windows; file-name variants UNJUDGED.

## Unit 4 result (`run.log`, `segments.csv`, `files.csv`)

- GEN music is `clean-music/units/u4-clean-bed.wav`: 3139200 samples,
  1962.0 frames, 2 channels, peak 0.0777. All 131 segments PASS:
  flagged 0, residual max -76.0 dB, residual median -143.3 dB,
  rms_min_db -51.6, low stretches 0. One continuous run of the recording
  from sample 8574735; no cut, loop, duplicate or baked transient.
- Volume only: segment gain_med runs 0.0573 to 0.1143, the duck level
  -24.84 dB under voice and -18.82 dB in gaps.
- Join 3->4 seamless and sample-contiguous: Unit 3 in 2040335 plus
  6534400 samples = 8574735, exactly the Unit 4 in-point; level either
  side -45.4 dB then -44.7 dB, no dip, no restart.
- Join 4->5 is the restart: Unit 4 ends at recording sample 11713935,
  Unit 5 starts at 2849864 with its crossfade from 11713935 in its first
  second. Unit 4 tail level -41.3 dB, Unit 5 head -43.3 dB, no dip.
- Shutter is separate: `unit4-ravi-v2/work/audio/u4-v2-effects.wav`,
  3139200 samples, nonzero 1118187..1133400, onset_frame 698.87 above
  the audit threshold, peak 0.3056. The bed segment under it (t 23.0)
  has resid_db -91.8, PASS: nothing baked under the shutter.
- File census: 18 rows, roles DO-NOT-USE 8, GEN-EFFECTS 1, GEN-MUSIC 1,
  JOIN 1, OTHER-UNIT 1, REFERENCE 2, SFX-SOURCE 2, VOICE 2; no file
  fell to UNJUDGED.
  The pre-rollout parts, candidate and v1 beds are DO-NOT-USE: wrong
  length or superseded placement.

## Decisions written into U4-GEN-INPUTS

Use the clean bed plus the v2 effects track as separate inputs; never
the old score, candidate, part or v1 files. If Unit 4 length or pause
map changes, rebuild the bed from the same in-point (8574735) and move
the Unit 5 crossfade-from sample with the new end; do not stretch, loop
or splice the bed to fit. Re-run this audit on the rebuilt bed.

## Limits

Residual fitting proves the bed is the recording at one offset times a
slowly varying gain; it does not judge musical taste at the restart
crossfade, which Hadi judges on the joined film. Gain knots every 400
samples could in principle absorb an effect shorter than a knot with
the recording's own shape; the planted shutter and the live chimes and
shutter all flag far above the line, so no such case is live. Voice and
mix files are named in the census, not judged.
