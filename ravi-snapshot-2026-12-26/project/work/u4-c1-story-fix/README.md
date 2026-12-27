# U4-C1-STORY-FIX — SPEED pill + early right angle (fill + proof on spec copy)

Fill: `unit4-build/spec-rows-C1-story-fill.json` (entries 9). Live `unit4-build/spec/`
was not written; application happens with the C1 re-draft after C2. Proof copy:
`work/u4-c1-story-fix/spec-copy`.

## Frames chosen

- SPEED pill first drawn f185, exit kept f514. Word frame source: rows_a_lib.word_frames
  B037 (locked word list re-anchored to take onsets), take start 143, word speed = 185.
  Z-AXIS decision: label on the spoken word, not before; B037 onset 143 is "Let", the
  word itself is 185, so 185 is the entrance. Pill family by layout membership under
  B036 | Speed heading: heading, Brass keyline, Tag | SPEED, Ink | SPEED, SPEED | enamel
  (5 objects, runs 84-514 -> 185-514, n=330 drawn). Entrance grow shifted with presence:
  heading scale grow-start key 184 (scale ~0, not drawn, the as-built key+1 = first-drawn
  relation), full at 198, exit keys 501/515 unchanged on all scale indices. Declared
  presence diff 84-184, scale diff 84-197.
- Early right angle (B047 | Right angle, Right angle, Right angle.001): never drawn.
  SO-6 removed the early marks and adds no mark at B047; the C3 mark is the separate
  B047 | Right angle.001 family, runs 1748-1815, unchanged. The early three leaked
  because they are asset-collection members with no layout/anim/hide row (the only
  members not in layout), so they drew every frame (before n=1962 each, C1 and C2 and
  C3). Fix is add_always_hidden (keyed hide_render); the members list stays a truthful
  census of the linked collection, since L2_assets links the whole collection.
  So C2 needed the same fix and gets it from the same entry: absent C1, absent C2,
  absent C3 in the proof.

## Sibling census (SIZE/HISTORY pills, C1/C2/C3)

From check.log census lines (spoken words B043 size 1100, history 1114, speed 1139;
B045 size 1363, history 1420, speed 1469):

- C1: Tag | SIZE / EARLIER / RECENT with ink + enamel drawn 1-1312 — size/history axes
  introduced in Unit 3, carryover at the join, no story-order defect. SPEED was the
  only C1 pill defect.
- C2: no pill entrance; Tag | 02 + 02 | enamel 692-701 at the B040 take start.
  SIZE/EARLIER/RECENT continue; SPEED pill already gone after 514.
- C3: B045 | SIZE 1356-1385, HISTORY 1413-1438, SPEED 1462-1500 (Indicator twins same
  runs) grow to full exactly on their words 1363/1420/1469 — grow lead-in, readable
  on the word, not the C1 defect. Ink | SIZE.001 / SPEED.001 / HISTORY drawn
  1305-1902: register axis ink labels appearing in the pause before B045; all three
  axes are long introduced by then, so no introduction defect; register-build timing
  is a C3-rows judgment, not changed here. Observation outside scope:
  Indicator | FOURTH 1531-1602 before the B046 word fourth; owner C3 rows/audit.

## Proof

- from PROJ `render-slot/cpulock --job U4-C1-STORY-FIX -- nice -n 15 python3 work/u4-c1-story-fix/check_story.py`
  log `work/u4-c1-story-fix/check.log`: RESULT PASS. Judged names 1135 before and after,
  unjudged 0; unkeyed-drawn 11 -> 8 (the remaining 8 are CRT set members, judged
  drawn-always, outside this job); presence diffs only declared windows; scale diffs
  only 84-197; only anim.json + u4-hide-render.json changed in the copy.
- Known-bads caught by name: pill start one frame early, pill exit moved, right angle
  back (always_hidden dropped), undeclared object run change, C3 right angle shifted;
  applier refusals: was mismatch, unknown op, double apply.
- from PROJ `render-slot/cpulock --job U4-C1-STORY-FIX -- nice -n 15 python3 work/u4-c1-story-fix/dryrun_story.py`
  log `work/u4-c1-story-fix/dryrun.log`: builder dry run PASS on the filled copy
  (range 1-680, L4b_hide ok) and PASS on the unfilled base copy.

## Limits (named)

- Presence/scale proof is spec-level (hide runs + evaluated scale keys), not a built
  GEN dump; the built-picture re-proof belongs to the C1 re-draft job that applies
  this fill. No must-fix class is hidden by this: the fill's was-checks refuse if the
  live spec drifts before application.
- Application owner: coordinator registers the apply + C1 re-draft after C2; this fill
  names that in its basis. Review: REV-U4-C1-STORY-FIX (scheduled).
