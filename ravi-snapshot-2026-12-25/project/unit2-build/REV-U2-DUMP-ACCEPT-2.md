# REV-U2-DUMP-ACCEPT-2 — verdict: SHORTCUT (narrow)

Reviewer a21d477b, 2026-12-25 05:23–05:27 EST. No Blender, no ffmpeg, no full CI; each run alone under cpu.lock nice 15.

## What holds (reproduced)
- Items 1–3 of REV-U2-DUMP-ACCEPT done: claim text corrected in check_dump.py docstring and run_u2_dump.sh (copies excluded from
  `ViewLayer` only, render in `Under the prints`, mixed by keyed Mix Fac); waiver requires exactly the two enabled layers, the
  compositor type set and a Fac curve with intervals; Fac change intervals written to `dump/fix1-acceptance.json` as
  OUT-OF-DUMP (18 intervals, 326 frames) and `spec/compare-intended-fac.json`.
- Item 4: compare route chosen and recorded; `U2-INV-FADES-18` registered (running). Item 5 carried by that job.
- `check_dump.py --selftest` 28/28; real dump `--exclude-clear-copies 297` PASS, rc 0. Live reference compositor anim has an
  action only (no drivers, no NLA), so today's PASS is true on the dumped facts.
- Intervals are measured (dump_build.py samples `fc.evaluate` every frame, modifiers included), not taken from notes. Right.
- run_u2_dump.sh: `grep -q` + captured `RC` cannot self-collide. Right.

## Defect: the Fac proof ignores dumped fields that change what Fac evaluates to (probe 4 false passes)
`scratch/rev-dump-accept-2/probe.py`, mutating the live inventory dump, control passes:
- driver on `nodes["Mix"].inputs[0].default_value` (`anim.drivers`) -> PASS (a driver overrides the F-curve; Fac could be
  non-zero on every frame).
- NLA strip on the compositor tree (`anim.nla`) -> PASS (NLA output is not in `fc.evaluate`).
- `v_first = 0.5` -> PASS; `v_last = 0.5` -> PASS (Fac held non-zero before the first / after the last interval, so the
  picture outside the named boundary includes `Under the prints`).
All four are fields the inventory dump already carries; the 28 self-tests never vary them.

## Limits not stated honestly
The docstring names only "per-layer exclude flags" and "layer routing" as outside proof. Also outside proof and unnamed:
- compositor `types` is a de-duplicated set (dump_build `sorted({...})`): a third RLayers/second Mix node is invisible;
- which Render Layers node feeds Mix Image 1 (Fac = 0 output) — dissolve.py L56-57 code fact; reversed wiring would put the
  whole film outside the dump;
- held value between intervals (intervals only show change; "0 between" is a dissolve.py L60-68 code fact).

## Professional basis (independent)
- Blender Manual, Drivers: a driven property's value comes from the driver, overriding keyframed animation
  (https://docs.blender.org/manual/en/latest/animation/drivers/introduction.html); NLA: strips evaluate on top of/instead of
  the active action (https://docs.blender.org/manual/en/latest/editors/nla/introduction.html). A proof of "Fac = 0 outside
  these frames" must cover every animation source on that property.
- Mix node: Factor 0 outputs the first Image input
  (https://docs.blender.org/manual/en/latest/compositing/types/color/mix/mix_color.html) — so the covered layer is decided by
  the Image-1 wiring, which this dump does not record.
- Claim scope = proven scope (worker_ops lesson).

## Right way (redo U2-DUMP-ACCEPT-3, no Blender)
1. Waiver FAILs when the compositor tree has `drivers` or `nla`, or the Fac curve has `v_first != 0`, `v_last != 0` or
   `vmin < 0`; known-bads for each (probe shapes above), live reference still PASS.
2. Docstring and acceptance JSON gain an `unproven` list: de-duplicated node types, Image-1 <- `ViewLayer` RLayers wiring,
   between-interval hold value — each "dissolve.py code fact, verify in the next admitted session" — and that verify item
   (dump node list with counts, links, RLayers.layer, Mix blend/use_alpha) is registered in jobs.json beside U2-GEN-BUILD's
   session, or folded into U2-INV-FADES-18's measured read.
3. Flag (not a redo item): `U2-COMPARE` depends_on lists only U2-GEN-BUILD; add `U2-INV-FADES-18` so compare cannot run with
   intervals still `intended_difference_pending_fades18`.
