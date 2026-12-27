# U6-SPEC-FILL-C2 — Unit 6 spec fill extension C3+C4

Scope GEN 1320-1835 (C3) + 1836-2323 (C4); staged fill is full scope GEN 1-2323.
Despite the job name this is the C3+C4 extension: 107 library objects first drawn
after GEN 1319, plus house/mean/step arrows, arcs and the light sweep declared.

## Where it lives (coordination)

Live `unit6-build/spec/` was being read/merged by U6-GEN-C1, U6-CAM-RIG and
U6-SPEC-FONT-ROT while this ran, so the fill is staged, not merged:

- `unit6-build/spec-pending/spec-full-2323/` — spec jsons, TODO-FILL.tsv, proof.json
- `unit6-build/spec-pending/spec-full-2323-pending/` — u6-arrows-pending.json, u6-facing.json
- `unit6-build/spec-pending/spec-hub-fill.json` — hub fill beside the staged spec
  (dryrun/builder read it next to the spec dir)

Live spec was not written by this job (hashes in `live-spec-before.sha256`; the
files that changed during the run — anim/assets/intended-differences/TODO-FILL —
were changed by U6-SPEC-FONT-ROT, camera.json/layout.json/INDEX.json unchanged).

## Merge step (coordinator, after REV-U6-SPEC-FILL-C2)

1. Copy `spec-pending/spec-full-2323/*.json` + `TODO-FILL.tsv` over `unit6-build/spec/`
   (proof.json/spec-hub-fill.json stay out of spec/; hub fill to `unit6-build/spec-hub-fill.json`).
2. Copy `spec-pending/spec-full-2323-pending/u6-arrows-pending.json` and
   `u6-facing.json` over `unit6-build/spec-pending/`.
3. Re-run dryruns 1320-1835 and 1836-2323 on `unit6-build/spec` (dump sibling resolves).
   Expected remaining failure until U6-PROPS-LIB-2 lands: L4/L4b missing library
   objects (props blend still holds 136 objects, declaration covers 243).

WARNING, camera rig: an extract rerun without `--camera-rig-fill` overwrites
`camera.json` rig with the reference-path rig and destroys U6-CAM-RIG's merged
MF9 rig. This fill preserved that rig verbatim (`--camera-rig-fill
unit6-build/spec/camera.json`, rig equality asserted in check_fill.py). The rig
covers GEN 1-1319; dolly ends GEN 1319 until U6-CAM-RIG-C34 extends it (TODO row
`camera.json.rig.c3c4`, owner U6-CAM-RIG-C34, registered scheduled).

## What the fill declares

Census exact over the dump: 501 objects = 243 library + 112 kit_arrow + 60
axis_dash + 48 arc + 28 light_sweep + 9 leader_removed + camera. Kept 243,
later 0. Assets declaration covers all 243 library objects; re-extract owed by
U6-PROPS-LIB-2 (registered scheduled). Two library objects
(Drum 1 engraved 02 width, Drum 1 engraved 03 length) are drawn only inside the
MF7 drum-pause cut, so GEN never draws them: declared with hide runs empty
(hidden every frame, `never_drawn_gen` in u6-hide-render.json), census stays exact.

MF3 applied in extract (`mf3_alpha`, 74 library objects): house mean point and
24 home pins were drawn from GEN 1714-1717, before "house." at GEN 1892; entrance
alpha is shifted/compressed to the word with plateau/end sync preserved, and
house arrow drawn_runs are clamped to GEN 1892. Home drawings shift so alpha10
lands on "cluster." Home/house counts: house_mf3 26, home 48.

Pending arrows: fleet 13 tip tracks + later 15 (house 12, house mean, mean,
step original) with tip_keys/drawn_runs from the dump; shaft_d/material/hub_spans
owed by U6-ARROWS (registered scheduled; U5-ARROW-3D finished during this job,
so its TODO rows were re-owned). Mean edge fade (MF6) owner U6-ARROWS. Arcs 48
owner U6-ARROWS. Axis dashes 60 owner U6-AXIS-DASH (registered, code-done).
Light sweep: 28 objects with GEN drawn runs declared pending, owner
U6-LIGHT-SWEEP (registered scheduled) — one travelling sweep with fades, MF6,
Hadi call, build recommended; not built in this fill.

FONT facing classification at full scope: label 9. Follow/Use/Voyage/Boatness
labels rotate relative to camera over GEN 1-2323, so extract keys their rotation
from the dump instead of declaring facing; flag for KIT-TEXT-FACING review.

TODO-FILL.tsv: 35 rows, every owner live in the register (asserted):
KIT-TEXT-FACING, U6-ARROWS, U6-AXIS-DASH, U6-CAM-RIG-C34, U6-LIGHT-SWEEP,
U6-PROPS-LIB-2.

## Evidence (logs beside this file)

- Extract: from PROJ `python3 unit6-build/extract_spec_u6.py --end 2323 --spec-dir unit6-build/spec-pending/spec-full-2323 --pending-dir unit6-build/spec-pending/spec-full-2323-pending --camera-rig-fill unit6-build/spec/camera.json` — `extract-2323.log`, kept 243 later 0.
- Check: from PROJ `python3 work/u6-spec-fill-c2/check_fill.py` — `check.log`, CHECK-FILL PASS.
- Dryrun C3: from PROJ `python3 kit/dryrun_build.py unit6-build/spec-pending/spec-full-2323 --range 1320-1835` — `dryrun-1320-1835.log`.
- Dryrun C4: from PROJ `python3 kit/dryrun_build.py unit6-build/spec-pending/spec-full-2323 --range 1836-2323` — `dryrun-1836-2323.log`.

Dryrun result both ranges: every layer ok except L4_anim/L4b_hide
"no single editable object 'Average glint'" — the props library still holds
136 objects against the 243 declaration; owner U6-PROPS-LIB-2. That is the only
in-range failure. (Dryrun on the staged dir needs a `dump` sibling:
`ln -s ../dump unit6-build/spec-pending/dump`, removed after; on merge the live
spec dir resolves it directly.)
