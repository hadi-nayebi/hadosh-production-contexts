# REV-U4-AUDIO-LEVELS-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Critical list covered on the
real product (the Unit 4 beds and locked Unit 3 reference, re-run from
a scratch copy; no Blender/spec/pins/delivery touched).

## Covered

- Known-bad re-run diff-empty (`known-bad-rerun.log`): control PASS,
  clipped CLIPPED, hot NO-HEADROOM, bed-louder BED-TOO-LOUD
  (ratio_db -4.08), DC DC-OFFSET, NaN NONFINITE, all through
  classify+measure+judge together; uppercase/composite/mix/pre-rollout
  spellings classify do-not-use.
- Live re-run diff-empty (`run-rerun.log`, levels.csv and files.csv
  byte-identical): beats 13 PASS 13, ratio_db min 20.41 median 23.70
  max 28.90; locked reference beats 17 PASS 17, min 19.63 median
  24.71 (reference voice = mix - bed, shutter masked, exact);
  predicted GEN mix peak 0.8248 peak_db -1.67 headroom_db 1.67
  clipped 0 vs ref mix peak_db -1.84; beds gen-voice peak_db -2.21,
  gen-effects -10.30, gen-music -22.19, dc_max at most 0.000284;
  music low stretches 0 vs reference 3; longest voice quiet 1.71 s =
  longest pause; joins 3->4 tail_0.5s_db -45.10 head_0.5s_db -44.73
  join_step 0.000564, 4->5 tail -41.07 head -43.32 join_step
  0.000244, U5 head profile min -45.26.
- Census re-derived (`census.py`/`census.log`): source 26 = judged 7
  + named unjudged 19 (do-not-use 17, other 2), recursive .wav in the
  three dirs; non-wav audio outside the universe 0; synonym
  count_outside 0. Every judged bed sr 48000 stereo int32; GEN beds
  equal length 3139200 samples. Decisions (1)-(5) verified in
  U4-GEN-INPUTS task text; its depends_on includes the audit.
- Reviewer unseen plants: narration/dialogue/soundtrack/sfx file
  spellings classify other (named unjudged, never a GEN role);
  trailing-space and ./-prefixed exact names classify do-not-use;
  inf bed NONFINITE; one-channel-hot NO-HEADROOM.

## Archive (3 rows, lesson folded into worker_research same hour)

1. Synonym audio-role spellings (narration/dialogue/soundtrack/sfx)
   land other, not do-not-use — live synonym count_outside 0 and the
   consumer names exact paths only, so nothing wrong reaches GEN.
2. Empty/silent bed judge() PASS and silent-bed ratio_db 989.97 PASS
   (no nonzero/length floor; sr discarded by load) — live beds all
   48000 Hz, nonzero, low stretches 0, exact files decided; a/b/c
   absent.
3. ref-music-copy counted judged but never loaded — md5 identical to
   the measured ref bed (810e7cfe...), so its levels are the measured
   ones; judged count includes one identity-judged row.

Named limits accepted on builder evidence: RMS not LUFS, sample peak
not true peak, RMS-hop speech windows, predicted mix assumes gain 1.0
sum with same proofs owed on the GEN summed result.
