# REV-U2-FADES — review of U2-FADES-KIT, U2-LEADER-FADE, U2-FADES-EXPORT (Dec 25 2026, ~02:40 EST)

Review only: no Blender, no lock, nothing in the film changed. Sources read: DISSOLVE-METHOD.md, INVENTORY-DRAFT.md §5,
kit/fades.py, kit/exits.py, kit/labels.py animate_leader, unit2-build/check_fades.py, unit2-build/export_fades_input.py,
and the FIX1 originals unit2-ravi-v1/work/project/opening/{motifs.py, dissolve.py, fast/__init__.py}.

## Verdicts

| Job | Verdict | Why |
|---|---|---|
| U2-FADES-KIT (kit/fades.py + check_fades.py) | **shortcut** (targeted redo) | The mechanism is right. But C2's reference curve is smoothstep taken from notes, not the measured FIX1 curve that Hadi watched. Consecutive same-kind events are also not refused. |
| U2-LEADER-FADE (labels.animate_leader fade) | **right way** | Goes through fades.key_fade with control = leader, presence via add_presence, no colour alpha. It only adds fade nodes to local materials; linked ones are left to the library session. |
| U2-FADES-EXPORT (export_fades_input.py + dump additions) | **shortcut** (same redo) | It already measures FIX1 alpha runs from the eval dump, the right source. But it throws away the per-frame values and the amplitude (`full`), so C2 can only compare against an assumed full 0→1 smoothstep. |

## What is right (keep)

- **One view layer and shared material alpha.** Each material gets Mix(surface, white Transparent) with its factor from Attribute(INSTANCER, `sz_fade`), so a missing property means solid. The instancer empty is the control, and rigged or local members get 1:1 drivers. This matches the Blender 4.3 manual's Attribute node (the Instancer lookup falls back to the object). Cycles lets partly transparent surfaces pass the same share of shadow rays, so the contact shadow fades too. Same pattern as Unit 1's Attribute exposure (rig_control: the shot keys only controls).
- **Sparse keys.** 2 Bezier keys per event with FREE flat handles at exactly 1/3 and 2/3 of the span. I checked independently that this is exactly smoothstep: the cubic Bernstein form gives y = 3u²−2u³ with x linear. Numeric max diff 0.0. Handles are re-set after `fc.update()`, and extrapolation is CONSTANT.
- **Presence** goes through add_presence (Constant hide_render) only, never hide_viewport or scale. Exit: hidden from last+1. Enter: shown from first, at fade 1. Either way it matches what FIX1 showed (FIX1 hid at `last` and showed from `first+1`, invisible frames both ways).
- **exits.exit_dissolve** keys the group control through key_fade, with no per-object colour alpha.
- **check_fades C1, C3–C7** and the exporter's leftover report (Clear plates, layers, compositor mix, stale or masked alpha, hide_viewport, `dissolves` prop). The masked_hidden and masked_scale0 classes handle the v1 "exits became shrinks" correction properly: old exit fades under a shrink or hide are reported but not re-created.
- **Every known-bad fixture fails its check.**

## Shortcuts found (redo job U2-FADES-C2-MEASURED, about 10 min)

1. **C2 compares GEN to an assumed curve, not to FIX1's own measured curve.**
   - What shipped: Unit 2 FINAL was drawn by the fast renderer. `fast/__init__.py` reads `o.color[3]` per object as coverage. Its shape comes from `motifs.fade()`: 2 keys, **AUTO_CLAMPED** Bezier. The compositor smoothstep in dissolve.py only fed the Cycles two-layer route.
   - Auto-clamped handles are not at 1/3. My model of Blender's auto-handle formula gives about 0.39 of the span (unverified formula). On a 16-frame span that differs from smoothstep by up to **about 0.018 opacity**, which is over C2's 0.01 tolerance.
   - So a GEN built as exact smoothstep passes C2 while differing from what Hadi watched, and the check cannot see it. That is the expected-value-from-notes pattern (REV-U1-CHECKS, REV-U1-GENFIX). The self-test's positive control is also the expectation recomputed by the same `fades.smoothstep`/`fade_value` code, with no independent anchor.
   - Right way:
     - The exporter writes each active fade's per-frame measured alpha and its start and end values into the FIX1 JSON.
     - C2 compares GEN opacity with that measured alpha on every span frame.
     - Add a known-bad: FIX1 measured auto-clamped plus GEN exact smoothstep must fail if the gap exceeds tolerance.
     - key_fade's curve shape is then chosen to match the measured curve: auto-clamped like FIX1, or explicit handles at the measured ratio. Partial-amplitude fades (`full` false) need an amplitude in the spec or a refusal.
     - The fades.py docstring line "FIX1's compositor factor is smoothstep" gets corrected to name the fast-renderer colour-alpha curve.
2. **Same-kind consecutive events on one control** (exit then exit, or enter then enter) are accepted by key_fade and check_spec. The Bezier curve then ramps 1→0 across the hold between events, while `fade_value` (and so C2) models a jump. Refuse it in check_spec/key_fade, or insert the hold key.

## Minor flags (no verdict change)

- `strip_old_dissolve` deletes every compositor MIX/ALPHAOVER node. It's a no-op on build_unit's fresh scene, but it would delete legitimate grade mixes in a FIX1-derived scene. Restrict it to the mix fed by the removed layer.
- `ensure_fade_material` adds the fade to every material it touches. Instancer lookup on nested collection instances (an instance inside an instance) reads the top-level instancer in Cycles. Keep fade controls on the top-level empty, or prove it on the U2-BENCH fade frame.
- `exit_return` and `fly_in` still key location and scale every frame (outside these jobs; Unit 1 uses sparse parabola keys). Handle in U2-SPEC.
- The per-surface fade shows stacked layers through each other (C7). It is an intended difference, listed in U2-COMPARE, and judged on the U2-BENCH fade frame.

## Tests

Light self-tests, all PASS (run 02:31–02:33 EST, one at a time):

| Test | Result | Time |
|---|---|---|
| kit/selftest_fades.py | 25/25 | 0.5 s |
| kit/selftest_leader_fade.py | 10/10 | 0.3 s |
| check_fades.py --selftest | 15/15 | 0.3 s |
| export_fades_input.py --selftest | 14/14 | 9.8 s |
| selftest_presence.py --old-dir kit/selftest_fixtures/pre-presence | 16/16 | 0.4 s |
| kit/selftest_checks.py | 12/12 | 7.7 s |
| test_look_auto.py | 4/4 | 0.2 s |
| check_dump.py --selftest | 9/9 | 0.3 s |

**Deferred until the render is done:** `kit/ci.py` full suite and `unit1-build/selftest_compare_gen.py`.

- One ci run did start at 02:34 EST, before Ravi's stop order. It ended **CI FAIL 22/23**, 103.9 s wall:
  - `compare-gen` failed with ValueError: cannot reshape array of size 4018176 into shape (1356,740,4). The size is 741 channels against a header of 740. Likely a channel-count mismatch in a compare fixture after the look-auto dump change. Not diagnosed.
  - The run also reported `kit/*.py changed during the run (ci.py)`: ci.py was rewritten mid-run, mtime 02:35:31 EST, presumably by the SYS-CI-RUNNER worker.
- The compare self-test I then started was killed at 02:37 because of CPU contention with the render.
- **Consequence:** kit/ci-last.json currently reads FAIL. If launchers gate on it, the Unit 2 dump session will refuse to start until ci passes after the render.
