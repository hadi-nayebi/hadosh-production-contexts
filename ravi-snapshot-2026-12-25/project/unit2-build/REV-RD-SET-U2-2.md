# REV-RD-SET-U2-2 (Dec 25, 2026, ~04:53–04:54 EST)

Verdict: **RD-SET-U2-2 = shortcut** (narrow; stays code-done). The
exactly-once counting now runs both directions for the enumerated
combinations, but its oracle does not model the builder, so whole
mover-entry shapes still false-PASS.

## Right and measured

- Builder selftest re-run alone under cpu.lock: PASS (reference + 6
  known-bad + 16 collection × movers combos, 2 passing forms), live
  `SET LINK SPEC PASS`, rc=0. `Workshop set` + bench_sign/tray movers,
  renamed sign/tray movers and duplicates now FAIL, as REV-RD-SET-U2
  required. Decision/spec unchanged; `u2-set-link` in kit CI CHECKS.
- Independent research: model-based testing — the model is the oracle
  and must predict the system's actual behaviour at every step; a model
  too abstract to predict outcomes cannot catch real faults
  (software-testing.tech/articles/model-based-testing). Property-based
  testing likewise requires the invariant to hold for every valid input,
  not only enumerated examples (engineer-atlas.dev/design/learn/
  property-based-testing).

## Why shortcut

`mover_assets()` identifies a mover by union of hints — key OR
`collection` OR quoted name anywhere in `how`. `kit/build_unit.py`
`L1_sets` does something else: each `rigid_movers` entry instances
exactly ONE collection, `cname = v.get('collection') or
v['how'].split("'")[1]` (first quoted name), and the key is unused.
My probe (`unit2-build/scratch/rev-rd-set-u2-2/probe.py`, run alone
under cpu.lock) compares check verdict vs that build model on 13
shapes: **7 mismatches**, including false PASSes inside the check's
claimed boundary ("sign and tray are each drawn EXACTLY ONCE"):

- `Workshop set` + a whole-set mover (`collection: 'Workshop set'`, or
  via `how`) → check PASS, build draws sign and tray **twice** (counted
  zero: neither asset collection name appears).
- `Workshop environment` + `bench_sign` key with
  `collection: 'Ceramic tray'` → check PASS, build instances only the
  tray; sign **missing**.
- Environment + one mover whose `how` quotes `'Ceramic tray'` then
  `'Back bench sign'`, or `collection: 'Back bench sign'` with `how`
  quoting the tray → check PASS, one asset missing (build takes the
  collection field, else the first quoted name only).
- Environment + whole-set mover → check FAILs "missing" though build
  draws each exactly once (false FAIL, same oracle divergence).

No live instance: Unit 2 spec movers are empty today. But the check is
the CI gate for the spec a later worker completes from inventory I02's
env+instances form, and its claim outruns its model — the same failure
shape as REV-RD-SET-U2, one level down.

Flags only: environment + both movers still passes (Unit 1 form,
disclosed; exactly-once holds, U2 decision prose is whole-set);
environment mover on top of `Workshop set` passes with environment
drawn twice (outside the sign/tray claim, session verify list covers
duplicate set objects).

## Right way (written into worker_build skill)

Model the builder exactly: per mover resolve `cname` as `L1_sets` does
(collection, else first quoted name in `how`; key unused), map `cname`
to draws (`Workshop set` → sign+tray, `Workshop environment` →
neither, `Back bench sign`/`Ceramic tray` → themselves), fail closed
on an unknown `cname`, and enumerate collection × mover-entry shapes
(whole-set mover by collection and by how, key/collection mismatch,
how quoting both, collection-over-how precedence, renamed, duplicates)
against that model. Redo `RD-SET-U2-3` + `REV-RD-SET-U2-3` registered.
