# U3-GATE-G11-TRUNCATION

Gate G11 message truncated its failing list to 6 pairs
(`unit3-build/gate_u3_gen.py`: `failing[:6]`), hiding 13 of 19 GEN C4
overlap pairs and the one settled-class pair; builder and brief both
reported "6 moving overlaps, no settled" from the truncated list
(`work/u3-card-clearance-c4/REPORT.md`).

## Change (unit3-build/gate_u3_gen.py only; pre copy beside this file)

- G11 row now prints every failing pair with its count:
  `FAIL <n> failing pairs: <all>`, and every moving-clearance flag with
  its count: `moving-clearance flags <n>: <all>` (flags were count-only
  in the row; the FLAG lines below were already complete).
- Docstring: film_gate re-judges from the structured `g11` list, never by
  parsing the message (was "never from the truncated message").
- Selftest: new assertion that the v6 G11 message names all failing +
  flagged pairs with counts (segment split counts entries exactly;
  entries carry no `; ` inside).

No thresholds, classes, structured `g11`, flags list, or other rows
changed. Report-tier/delivery gate only; nothing in front of Blender.
Chunk pins, manifests and delivery files untouched.

## Proof

Known-bad first, GEN C4 (frames 2189-2948), from PROJ
`python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen-c04 --range 2189-2948 --blend unit3-build/Picture-03-GEN-c04.blend --blend unit3-build/assets/u3_props.blend --json work/u3-gate-g11-truncation/gate-c04-before.json`
(log `before.log`, rc 1): message named 6 pairs; structured `g11`
carried 19 failing + 5 flagged.

After the fix, same command with `--json work/u3-gate-g11-truncation/gate-c04-after.json`
(log `after.log`, rc 1): `FAIL 19 failing pairs: ...` naming all 19
(including `Rim | speedboat vs Map pin | hovercraft settled -2.4 px at
f2584`, the pair truncation hid) and `moving-clearance flags 5: ...`
naming all 5. Structured `g11`, flags and other rows identical
before/after.

From PROJ `python3 work/u3-gate-g11-truncation/probe.py` (log
`probe.log`): ALL PASS — before 6 named of 19, after 24 named
(19 + 5), structured/other rows identical.

From PROJ `python3 unit3-build/gate_u3_gen.py --selftest` (log
`selftest.log`): SELFTEST PASS (41/41), including v6 known-bad G11 FAIL
by name with all 18 failing + 5 flagged pairs named, and the
moving-only-clearance PASS row naming its 1 flag. From PROJ
`python3 unit3-build/test_gate_u3_gen.py` (log `test-gate.log`): same
41/41 PASS. Heavy runs under `render-slot/cpulock --job
U3-GATE-G11-TRUNCATION`.

## Named limits

- Two other truncations in the same file are outside this job's G11
  boundary and unchanged: `_ranges()` lists at most 6 frame ranges
  (G10 below-floor message) and G0 lists at most 4
  not_evaluated/late_keys/unreadable names. Same disease, other rows;
  Ravi to register if wanted.
- `draft/film_gate.py` comment still says "never the truncated
  message"; stale wording only (it reads structured `g11`), left
  untouched beside the running C5 delivery.
