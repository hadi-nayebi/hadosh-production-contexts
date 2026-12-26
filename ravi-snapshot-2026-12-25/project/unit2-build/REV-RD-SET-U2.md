# REV-RD-SET-U2 (Dec 25, 2026, ~04:36–04:49 EST)

Verdict: **RD-SET-U2 = shortcut** (narrow; stays code-done). The decision is
right; its check misses one direction of its own claim.

## Right and measured

- Decision: Unit 2 GEN links `kit/workshop_set.blend` collection
  `Workshop set` whole, no override, no rigid-mover instances. Independent
  research confirms: Blender manual, Link & Append — Link is a reference,
  source fixes propagate on reload, linked data is not editable (transform
  included) without Instance Collections or Library Overrides; Append copies
  with no reference. A static shared set with nothing to animate needs
  neither override nor mover instances (docs.blender.org manual,
  files/linked_libraries; cgiacademyhub linked-libraries guide: link+override
  only when the asset must change locally).
- The set file was designed for exactly this: `unit1-build/set_expose.py`
  (U1-SET-EXPOSE) regrouped `Workshop set` = environment + sign/tray rest
  instances so "any unit that links 'Workshop set' still sees the sign and
  tray exactly where they were", removed the dictionary to its own asset
  (never drawn twice), and Unit 1 alone links environment + keyed movers
  because its sign drops and tray falls. Unit 2 sign/tray static, rest pose
  = Unit 1 f1356 = Unit 2 f1, sign visible f1–9 (PREP.md, inventory I02).
  Whole-set link is the objectively correct simpler construction; PREP.md
  corrected, spec marked partial with pending U2-SPEC/U2-ASSETS items,
  admitted-session verify list finite and honest (contents not read,
  zstd .blend).
- Builder selftest re-run under cpu.lock: PASS (reference + 6 known-bad +
  Unit 1 form), live check PASS. (12.5 min of that was cpu.lock queue
  behind assembly/CI, work itself seconds.)
- `kit/ci.py` CHECKS carries `u2-set-link` running the selftest.

## Why shortcut

`check_set_link.py` enforces sign/tray **at least once** (environment
without movers fails) but not **at most once**: my probe
(`unit2-build/scratch/rev-rd-set-u2/probe.py`) shows `Workshop set` whole
PLUS `bench_sign`/`tray` rigid_movers → PASS. `kit/build_unit.py:109`
instances every `rigid_movers` entry, so that spec draws sign and tray
twice in GEN — the exact double-draw the set design exists to prevent, and
a live risk because inventory I02 still describes the env+instances form a
later spec worker could add movers from. SET-LINK.md's decision includes
"no rigid-mover instances"; the check does not enforce that part of its
own claim. No live instance (movers empty today).

Flags only: prose `how` check passes self-contradictory text after the
required phrases; never_override names without values pass (values live in
WORKSHOP_SET.md + session verify list); Unit 1 env+movers form passes by
design (disclosed in selftest) though the U2 decision is whole-set.

## Right way (written into worker_build skill)

Exactly-once assets get both directions proven: enumerate
collection × movers combinations in the selftest; `Workshop set` with any
sign/tray mover fails. Redo `RD-SET-U2-2` + `REV-RD-SET-U2-2` registered.
