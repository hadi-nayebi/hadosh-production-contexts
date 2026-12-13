# ATOM-CAPTION-B021 (row 5896) — producer report, 2026-12-12 23:10 EST

Verdict: NO-CHANGE close. Longest rendered B021 caption cue = **4.02 s** (<= 7 s band).
No JSON edit, no stage_writer enqueue (nothing to land; spool n/a).

## Staging proof (local mirror only, no GitHub)
- Tree measured: `work/u05-pdf/nocap` (freshest local staging copy of the fragment).
- `system/scenes/section-zero/b021-025.json` git blob sha
  `cd72c6119891a04853804a8a79ac7006c1590faf` == stage_writer `state.json` rem blob
  for that path (staging head `43c3301f5fb19c102166a61da8e39c9e8a16a703`, queue 0).
  Same bytes in work/u04-staging and work/u03-staging (sha256
  `160db07f202e9145214dbaf8c6ca919232c85303200cc5b620481c7fb0c451e2`).
- The suggested work/atom-space3d-lines2-mirror copy is older/different
  (blob d216e46b...), so it was NOT used.

## Census before (= after, unchanged)
`SZ_TREE=$PWD/work/u05-pdf/nocap python3 plans/knowledge/obs/legibility_census.py B021`
(exit 0):
```
beat     dur narr   cps  rcps cue_s labels maxwds maxch worst_label_persist
B021    7.93  133  17.4  17.2  4.02      1      2     7               23.17
  B021: 17.4 cps (133 chars / 7.62 s)
```
- cue_s 4.02 s = longest rendered cue (census replicates live.js captions():
  split at >80 chars / sentence end / >0.6 s pause, +0.25 s hold, clamp).
  B021 narration has 3 sentences, so it already renders as separate cues.
- The claimed 7.62 s is the whole-beat voice-clip span (133 chars / 7.62 s),
  not a caption cue — same invented breach as B023/B025 (rows 8740/8741).
- rcps 17.2 (rendered-cue CPS, over 17 target, under 20 cap) is a different
  rule (caption_cps), not this job's caption_time; not changed here.

## Validator
Unchanged tree, so no new errors possible from this job. For the record:
`work/5331/root/tools/validate_scene.py work/u05-pdf/nocap/system/scenes/section-zero-b001-035.final.json --no-smooth`
-> SUMMARY 9 errors, 37 warnings, 124 beats — all 9 pre-existing
(`beat B048..B056: layer skel-cap-b0NN not in the layer tree`), none in B021
or captions. Not claimed as 0; baseline only, no edit made to fix unrelated rows.

## Landing
- Enqueue: none (no-change). json_writes: 0. GitHub calls: 0. Player/live untouched.
