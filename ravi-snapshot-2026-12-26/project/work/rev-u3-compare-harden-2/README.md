# REV-U3-COMPARE-HARDEN-2 review

Verdict: **right way** — no must-fix. The three REV-U3-COMPARE-HARDEN must-fix
items are closed on live compare code; diff vs builder `pre/` confined to
`unit3-build/compare_gen_u3.py` (validate_decl additions, outright sign loop,
old in-branch sign counting removed, docstring).

## Critical list covered

- Known-bad first stands: plants-before.log sign-absent-gen PASS,
  judge-plus-presence-diff PASS, removed-v6-int CRASH TypeError,
  must-not-draw-string PASS, all before any edit.
- Derived re-runs diff-empty: builder probes (`probes-rerun.log`, PROBES ALL
  PASS, rc 0), reviewer round-1 plants (`plants-rerun.log` vs plants-after.log:
  three must-fix cases FAIL by name sign-absent / declaration-shape+matrix+
  presence / declaration-shape, every other line unchanged), round-1 probes
  (`probes-r1-rerun.log` vs round-1 probes-after.log).
- Sign judged outright: every workshop-sign-linked object drawn in GEN every
  span frame in range at y > 3.5 whatever v6 does; absent FAILs sign-absent
  (one per object, first frame + count), misplaced sign-place, no double
  judging (old branch counting removed). Boundary y=3.5 FAILs, 3.5001 PASSes
  (strict >, only strictens). Live judged sign counts unchanged
  7578/4662/8514/7380/5157/5877 = 9 objects x chunk frames, c01-c06 PASS in
  rerecord.log.
- judge + presence_difference refused by name in validate_decl, entry
  excluded so objects fall back to plain judging; presence_difference=false
  with judge PASSes (not a contradiction).
- removed_v6 / must_not_draw_gen validated as lists of names
  (`_is_str_list`): dict, int-in-list, padded, empty-string, falsy 0/''/False,
  unhashable shapes each refused by name, FAIL proof, no traceback; valid
  drawn-but-removed / removed-not-in-v6 still FAIL, empty lists PASS.
- Pins honest: unit + c01-c06 compare.json, 6 inputs each, pinned_by
  U3-COMPARE-HARDEN-2, every input + script SHA re-hashed live, stale []
  (`pins.log`). Not re-pinned by reviewer.
- Delivered files frozen: joined film SHA-256 e34c02b5... unchanged, mtime
  before this job; no Blender/draft/delivery touched.
- Named limits accepted on rule-12 evidence, not re-archived: duplicate
  removed names judge once via set (no exemption); sign span frames outside
  GEN range judged by the covering chunk (live span 1-4084 tiles).

## Own plants beyond builder probes (`plants.py` / `plants.log`)

FAIL by name as required: sign y NaN (non-finite + sign-place), sign
duplicate objects absent (sign-absent), sign absent without
presence_difference (sign-absent), judge + presence_judged with a dropped
frame (presence), judge + presence_difference=1 and judge={} +
presence_difference (declaration-shape), removed duplicate drawn,
must_not_draw_gen drawn outside entry span, removed+forbid same name,
removed name not in objects (all drawn-but-removed). judge=None +
presence_difference PASSes (no judge branch declared).

## Archive

2 rows, dropped: sign entry with objects=[] PASSes with the entry named in
declared_unjudged.entries; sign span shortened to 1-5 with sign absent after
PASSes. Live declaration is 9 objects, span 1-4084 (census of
intended-differences.json), empty-objects entries named-not-filled was the
round-1 accepted state, and span scope is every entry's declared grammar
(pinned input; editing it re-pins). No live a/b/c shown.

Register note: build entry stuck 'running' by the copied-record code-done
gate defect, owner SYS-CODEDONE-COPIED-RECORD-BIND; verdict judged on the
film work itself per brief. Ravi closes and refills.
