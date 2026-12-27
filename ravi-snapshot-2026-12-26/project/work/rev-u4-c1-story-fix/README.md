# REV-U4-C1-STORY-FIX — verdict: right way

Independent probe: from PROJ `render-slot/cpulock --job REV-U4-C1-STORY-FIX -- nice -n 15 python3 work/rev-u4-c1-story-fix/probe.py`
log `work/rev-u4-c1-story-fix/probe.log` (26 PASS, RESULT PASS). Builder check/dryrun logs read, not rerun
(check_story rewrites the fill/spec-copy; probe judges live spec vs spec-copy read-only).

## Critical list covered
- Word frame raw: locked list u4.json B037 "Let this grid mark a reference speed." + take start 143
  (u4-gen.json) + own WAV envelope onsets [3,69,121] resid [0,1,0] -> speed f185. Z-AXIS: label on word.
- Pill family complete: layout descendants of B036 | Speed heading = exactly the 5; SPEED-named census
  (25 names) shows no other member drawn 84-514 (Speed study / speed reference are EMPTY containers);
  no fades/look/leaders/arrows mentions; only heading carries anim (scale x3), children inherit.
- Grow: scale 1e-5 @184, 0.0146 @185 (dot on word), full 1.0 @198, monotonic, max 1.0 (no overshoot in
  original either; shape = original shifted +101, err 4e-15), exit keys 501/515 byte-identical, last drawn 514.
  All 5 members 185-514 n=330.
- Right angle root cause confirmed: asset members not in layout = exactly the 3 early marks (only such
  members); no hide row -> drawn 1962/1962 before. SO-6 text: "Remove from GEN... no mark added there"
  -> never-drawn is correct, not start-at-B047; C3 family B047 | Right angle.001/.002/.003 1748-1815
  unchanged per-frame. Consumer: kit/spec_eval.hide_plan on copy keys all 3 hidden [[1,1962]];
  L2_assets override hierarchy (fully editable) gives hide_carrier a real object.
- Per-frame diff live vs copy, 1135 judged names: undeclared diffs [] ; changed files only
  anim.json + u4-hide-render.json; live spec untouched (pill still 84-514 live, fill not applied).
- Siblings: C1 SIZE/EARLIER/RECENT 1-1312 carryover (Unit 3 axes); C3 B045 SIZE/HISTORY/SPEED scale
  full exactly on words 1363/1420/1469 (0.957 @word-1), grow lead-in, not the C1 defect.
  Indicator | FOURTH 1531-1602 vs B046 "fourth" f1599 (raw-verified) = 68 f early: builder flag
  confirmed, C3-rows owner needed (no live C3 audit job in register at review time); outside this job.
- Plants caught: pill 1 f early, right angle restored C2-only, missed member Ink | SPEED at 84,
  unseen spelling Tag | SPEED.001 drawn 84-514 (undeclared by name).

## Must-fix: none. Archive: none against this job.
Named limit accepted (builder): spec-level proof; built-picture re-proof at apply + C1 re-draft.
