# REV-RD-SET-U2-4 — RD-SET-U2-4 = right way

Reviewer, 2026-12-25 ~04:59 EST. Skills read: worker_review, worker_build.
CPU rule kept: every test alone under
`flock render-slot/cpu.lock nice -n 15 <cmd>`; no Blender/ffmpeg/full CI.

## Evidence

- Builder selftest re-run under cpu.lock: PASS (reference + 6 known-bad +
  113 collection × mover-entry shapes vs build model, 17 passing); live
  spec `SET LINK SPEC PASS`, rc=0. The check is in kit CI
  (`kit/ci.py:99`, `u2-set-link`).
- My independent probe (`unit2-build/scratch/rev-rd-set-u2-4/probe.py`,
  under cpu.lock) derives expected outcomes from
  `kit/build_unit.py` L1_sets (lines 109–121) and the check's stated
  boundary, not from the check's own oracle: **17,238 shapes,
  0 mismatches**. Coverage: single-mover full cross of base collection
  (Workshop set / Workshop environment) × collection (missing, every
  JSON falsy/truthy-non-string, all four known, unknown, padded) × how
  (missing, non-string, quoteless, empty-quoted, each known collection,
  both quote orders) × members (missing, bare string, dict, None, int,
  bool, empty, [int/None/list/dict/bool/empty/0/False], bad later
  members, tuple, root, root+child); non-dict entries and non-dict
  `rigid_movers` containers; extra fields; and all pairs/triples of 12
  mover archetypes (sign/tray/whole-set/environment/unknown/how-forms/
  bad-members/unresolvable/junk) under both bases.
- The REV-RD-SET-U2-3 false-PASS class is closed: `members` must be a
  non-empty list of non-empty strings or the entry fails closed, on the
  sign mover itself and on an environment mover under both bases.
  cname resolution still matches L1_sets literally (collection truthy
  wins, else first quoted name in how, key unused), whole-set mover
  maps to sign+tray, unknown/unresolvable/non-dict fail closed, and
  sign/tray exactly-once holds in both directions.

## Why right way

The oracle now models every field L1_sets dereferences from a mover
entry (entry key iterated-unused, `collection`, `how`, `members[0]`
and its concat/layout/rest-lookup uses), with a finite stated boundary:
root naming a real layout object / collection member, duplicate roots,
and environment drawn twice are named outside the claim and left to the
admitted-session verify list — judged against that boundary, they pass
here by design, not by omission. Independent research confirms the
method: in model-based testing the model is both test generator and
oracle and must predict the system's actual behaviour, and what the
model leaves out is not tested — so the boundary must be explicit
(https://software-testing.tech/articles/model-based-testing;
https://rgrinnovatellc.github.io/blogs/knowledgebase/testing-034.html).
The underlying decision also stands: link, never append, no override —
Blender's manual: Link creates a reference reflected on reload, Append
copies without reference
(https://docs.blender.org/manual/sr/latest/files/linked_libraries/link_append.html).

Flag only, no verdict change: the docstring's falsy-collection list
omits `{}` (behaviour and selftest both cover it); a `members` tuple
fails closed although the builder would accept it — correct for the
JSON spec format.

RD-SET-U2-4 done, verdict right way (per-job `review_verdicts`);
RD-SET-U2-3/-2/-1 stay shortcut, superseded. No redo; the set-link
check chain is closed.
