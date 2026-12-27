# REV-RD-SET-U2-3 — RD-SET-U2-3 = shortcut (narrow)

Reviewer, 2026-12-25 ~04:56 EST. Skills read: worker_review, worker_build.
CPU rule kept: every test alone under
`flock render-slot/cpu.lock nice -n 15 <cmd>`; no Blender/ffmpeg/full CI.

## Right and measured

- `check_set_link.py --selftest` re-run under cpu.lock: PASS (reference +
  6 known-bad + 34 collection × mover-entry shapes, 9 passing). Live spec:
  `SET LINK SPEC PASS`, rc=0.
- cname resolution now matches `kit/build_unit.py` L1_sets (line 110)
  literally: `v.get('collection') or v['how'].split("'")[1]`, key unused,
  collection-over-how precedence, empty-collection falls to how,
  how-quotes-both first-wins, whole-set mover maps to sign+tray,
  unknown cname / unresolvable / non-dict entry / missing-or-empty members
  fail closed. The REV-RD-SET-U2-2 holes (7/13) are closed.
- Independent research confirms the method: in model-based testing the
  model is the test oracle and must predict the system's actual behaviour
  (software-testing.tech/articles/model-based-testing; also
  rgrinnovatellc.github.io/blogs/knowledgebase/testing-034.html — "the
  model supplies … the test oracle, the check that decides whether each
  observed response is correct", and "what it leaves out is not tested").

## Why shortcut

The oracle models the resolution field but not the other field L1_sets
dereferences. `mover_draws()` checks only that `val['members'][0]` exists;
it never checks its shape. L1_sets then does
`instance_rigid(sc, lib, cname, 'Instance | ' + root)`,
`place_like(emp, layout['objects'][root])`, and a rest lookup by
`o.name == root` (build_unit.py:111-117).

My probe (`unit2-build/scratch/rev-rd-set-u2-3/probe.py`, under cpu.lock)
enumerated 460 shapes — base collection × sign/tray entry variants
(collection/how/members types) — against an independent L1_sets model:
**77 mismatches, all one class, all false PASSes**. Examples, all
`Workshop environment` + both movers, check PASS, builder crashes:

- `members` as a bare string `"B007 | On the back bench"` → root `'B'`,
  place_like/rest lookup cannot find it.
- `members=[123]`, `[None]`, `[['root']]`, `[{}]`, `[True]` →
  `'Instance | ' + root` TypeError.
- `members=['']` → root `''`, no such object.

No live instance (Unit 2 `rigid_movers` is empty), but the check is a CI
gate whose docstring claims it "mirrors L1_sets literally, including its
failure modes" — a spec the builder cannot build passes it. That is the
claim outrunning its model again, one field over.

## Right way (written into worker_build skill)

Model every dereference: `members` must be a non-empty list of non-empty
strings (the spec format in unit1-build/spec/sets.json) or the entry fails
closed; enumerate members shapes (string, dict, None,
[int/None/list/dict/bool/empty]) × collection in the selftest against the
build model.

Redo `RD-SET-U2-4` (est 5, check only) + `REV-RD-SET-U2-4` registered,
scheduled. RD-SET-U2-3 stays code-done, verdict shortcut; RD-SET-U2-2/-1
unchanged (shortcut, superseded chain).
