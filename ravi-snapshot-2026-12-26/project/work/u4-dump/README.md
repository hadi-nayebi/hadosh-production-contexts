# U4-DUMP — Unit 4 reference dump (Dec 26, 2026)

Ran the reviewed `unit4-build/run_u4_dump.sh` under `flock -n render-slot/blender.lock`
(one session, sequential Blender processes, read-only, never saves), 08:18–08:23 UTC.
Reference `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend`,
SHA-256 `e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901`
before and after (header seal `sha256_before == sha256_after ==` reference).

## Dump

`unit4-build/dump/` (195 MB): `dump-v3.json` (build-method inventory, 1,376 objects),
`v3.json` header + `v3.mw.f32` / `v3.col.f32` / `v3.pres.u8` / `v3.ch.f32`.
Evaluated every frame, frames 1–1962, 1,516 keys, 1,016 channels, `eval_mode` depsgraph,
`late_keys` empty, camera key exact. Eval dump 298.3 s (estimate was ~560 s).
Session log: `unit4-build/proof/u4-dump-session.log`.
Derived numbers: from PROJ `python3 work/u4-dump/verify.py` (log `work/u4-dump/verify.log`).

## Acceptance: FAIL, explained — the Clear-plate class, constant Fac 0

`check_dump.py unit4-build/dump v3 --frames 1962 --sha e6ecc3aa… --inv dump-v3.json`
FAILs on one item: `not_evaluated` holds exactly 45 objects, every one
`Clear plate | <base>` in collection `Dissolve | linked surfaces`.
That is the same dissolve rig as Unit 2 (two enabled view layers `ViewLayer` /
`Under the prints`, compositor Composite + MixRGB + 2 Render Layers), but Unit 4's
shape differs from the shape the existing `--exclude-clear-copies` waiver proves:

- copies carry custom props `background` + `lesson`, not `dissolves` + `background`;
- the Mix Fac is **not keyed**: `fac_default` 0.0, unlinked, tree action has no
  F-curves, no drivers, no NLA (probe `work/u4-dump/probe_compositor.py`,
  log `probe-compositor.log`; Mix input 1 = `Render Layers` (ViewLayer),
  input 2 = `Render Layers.001` (Under the prints)).

So in Unit 4 v3 the `Under the prints` layer contributes nothing on any frame:
the Clear copies never reach the picture, and the dump covers the whole picture.
The waiver as written cannot prove that (it requires the keyed-Fac shape and does
not read the Fac default), so acceptance stays FAIL until the checker learns this
shape. Owner: `U4-DUMP-ACCEPT` (extend the waiver to constant-Fac-0, proven from a
bound record; known-bad: Fac > 0 or keyed must still refuse). Nothing was
re-recorded or waived by hand. Acceptance attempts: `work/u4-dump/acceptance.log`,
`session.stdout.log`.

## Named limit: 10 unreadable channels from f1865

`unreadable` lists 10 channels (`B001 | LLM#2|body_hash`, `B007 | Google#2|body_hash`,
`Echo | *#2|bevel_start/end` ×4 objects), NaN frames 1865–1962 (98 frames);
presence/matrix for those `#2` keys are dumped all 1,962 frames, and the un-suffixed
`Echo | fork` is present only to f1864. `check_dump.py` does not judge `unreadable`;
judging it belongs to `U4-DUMP-ACCEPT`, and spec fill must not read those channels
past f1864 until then.

## Extras/geometry decision

Not run in this session, and needed before Unit 4 spec fill, not before accepting
this dump. The Unit 3 extras (`dump_u3_extras.py`, `sdna_u3.py`,
`dump_u3_geometry.py`, `compare_extras2.py`) name Unit 3 objects/surface and staged
checks; copying them unreviewed into the admitted session would break the reviewed
script's scope. Evidence the adaptation is parameterisation, not a new reader:
the SDNA reader ran unchanged on the Unit 4 reference in plain Python
(`work/u4-dump/sdna-v3-probe.json`: 1,376 objects, 1,022 meshes, 0 sequencer strips).
Owner: `U4-DUMP-EXTRAS` (adapt surface name + geometry/extras agreement session,
before spec fill). Story order: nothing on screen changed; the Z axis is first
introduced in Unit 4.
