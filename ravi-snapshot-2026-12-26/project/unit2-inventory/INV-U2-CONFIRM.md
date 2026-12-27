# INV-U2 / INV-U2-2 / INV-U2-3 — Unit 2 inventory confirmed against the accepted FIX1 dump

2026-12-25 ~05:30 EST (INV-U2); identity-trace redo INV-U2-2 ~05:35–05:45 EST after
REV-INV-U2 judged the first proof shortcut (time-only overlap); bounded-scope redo
INV-U2-3 ~05:58 EST after REV-INV-U2-2 (backward channel + U2-99 time bound). Script `confirm_dump.py`,
evidence `INV-U2-CONFIRM.json`. Sources: `unit2-build/dump/dump-FIX1.json` +
`fix1.json`/`fix1.mw.f32`/`fix1.pres.u8` (acceptance PASS, reference sha unchanged) +
`fix1-acceptance.json`; `unit2-build/preview/out/u2-stutter.json`; pacing logic imported,
events rebuilt from FIX1 curves; pixel stills from `pacing/work/u2-dmean.npy`;
exit/flight identity from `unit2-ravi-v1/logs/apply_u2v1.json`.
No Blender, no ffmpeg, no full CI; heavy runs under cpu.lock nice 15.

## Verdict on the draft (INV-U2-3 bounded identity trace)

Method: bidirectional traceability by identity (ISTQB/DO-178C), never shared time.
Drivers expand to descendants + materials they use; forward = a claimed-channel
interval on an expanded identity overlapping the row frames exactly (no tolerance);
backward = every change interval maps to a row naming its identity, with channel
in the row's explicit set (claimed + overrides U2-42/U2-70/U2-86 scale),
hide_render only as a boundary toggle (start within 2 f of row start/end).

- **Items: 25/26 present in dump data.** I24 (render route) by explicit scene-settings
  evidence (Cycles, 1280×720, 30 fps, Standard, 2 enabled view layers, Fac 326 keys);
  I25 (audio) excluded — sequencer empty, U2-AUDIO proof stands. Empty proof never passes.
- **Rows: 105/105 forward.** Timing rows asserted inside recomputed pixel-still spans
  (coverage 0.92–1.00, ≤1 blip each); construction rows by their counted defects;
  U2-104 static identities exist (px from FINAL crops).
- **Backward: 962/962 intervals mapped, 0 uncovered** (944 non-Clear object/material +
  18 compositor Fac). Explicit construction scopes, identity + channel + time
  bound: exit-group hide_render toggles starting in (exit row end, row end + 25]
  → U2-99 (202 intervals; X1/X2/X3/X4 counts
  35/7/30/130 = apply-log fade_objects), flight bounce tails → U2-102, Fac → U2-101;
  1,005 Clear-copy intervals counted under U2-101.
- **Known-bads rejected** (self-test): empty proof; rows U2-03/U2-17/U2-105 shifted
  +30 f; a fake interval on an unlisted origin empty; a wrong-channel
  (hide_viewport) interval inside U2-03; a hide_render toggle on an exit identity
  at f2700, far after its exit; timing rows U2-28/U2-46 shifted
  +30 f. Honesty metric: 37 of 94 forward rows still pass +30 f because their
  intervals are long (listed in the JSON) — the trace proves identity + channel +
  overlap, not exact row endpoints for long rows.
- Item verdicts unchanged (25 shortcut, 1 right); rows 99 shortcut, 6 right.
  U2-105 `right_way` cell fixed (hide_render Constant f1512, scale stays 1).
  **Completeness rescored 87 → 86/100**: picture-change 10→9 and animated-curve
  10→9 (manual driver identities; flat/Clear counted, not per-interval traced;
  audio outside dump), construction facts 8→9 (fade scope resolved by
  U2-INV-FADES-18, reviewed right way). Rubric in the inventory.

## Counts confirmed / corrected

- Objects 1,591 = 1,294 mesh, 155 empty, 89 text, 51 curve, **1 camera, 1 light** (draft breakdown summed to 1,589).
- Curves **1,886** (draft 1,867 Cut-13): 594 colour, 594 hide_render, 297 hide_viewport,
  **243 scale** (draft 225), 84 location, 64 material-node, 9 rotation, **1 compositor Mix Fac**
  (326 keys, span f50–2457, 18 change intervals). Collections 15, materials 225, actions 688, libraries 0.
- Evaluated dump: 2,748 frames, 1,705 keys, 501 channels, 297 not-evaluated (the Clear copies),
  0 late keys; acceptance PASS with boundary = 18 Fac intervals / 326 out-of-dump frames.
- Scene: Cycles, 1280×720, 30 fps, Standard, camera `Camera | Wide → Tray`, two enabled view
  layers (`ViewLayer`, `Under the prints`). Sign `B007 | LANGUAGE MODELS` present all 2,748
  evaluated frames (visible f1–9 by camera). Audio I25 not in dump (sequencer empty; U2-AUDIO stands).

## Corrections applied to the inventory (via make_draft.py, regenerated)

1. **Fades superseded-by U2-INV-FADES-18**: rows I26, U2-58, U2-101 marked. Only 29 alpha
   curves vary (walnut parts, **f1453–1468 in FIX1**, not Cut-13 f1478–1493), but the
   compositor Mix Fac changes in **18 intervals** and Clear copies render in the enabled
   second layer. Per-interval objects/pixels = U2-INV-FADES-18; not built from these rows alone.
2. **Dead alpha U2-100**: 268 of 297 non-Clear alpha curves flat at 1.0 (230 exit groups +
   19 era ticket + 19 rank cards), not "230 + 76".
3. **Scale-hide U2-99**: 156 of 243 scale curves bottom at 1e-5, 31 at 1e-4, 45 at 0.
4. **U2-102** bounce range extended 1767 → **1786** (era ticket tail f1772–1786 was the only uncovered interval).
5. **P8 focus ring**: belongs to era group (parent `Era | compass`) but **no fade-in** —
   alpha flat 1.0, hide_render off f1750–1751, present f1751 (+38 f after "galleon" f1713,
   outside −31..+15). It does not acknowledge the word; spec adds a warm-focus pulse at f1713.
6. **Density heading/method** fixed (stills = pixels both MP4s; onsets = F-curves) and
   **pacing rerun on FIX1 curves**: 83 onsets, **9.06/10 s** (draft 84 / 9.17 from remapped
   Cut-13), emphasis **31 on-time / 14 generic / 1 none unchanged**, longest ≥3-motion run
   0.93 s (B009 f40–67; draft 0.90). Emphasis rule stated: onset −31..+15 f **or emphasis
   already active** (B016 "larger." f1655, offset −34, Growing head 1621–1661 active).

## Stutter scan (addendum)

**Line | Datum = snap/pop defect, intended hiding.** Frame by frame (evaluated dump):
f1509–1511 Datum at (−1.8, −0.66, 0.098), scale 1, present, alpha 1; f1512 origin
(0.10, −0.58, 0.084), scale 1e-5, still present. Cause: parent `B009 | Number row`
scale 1→1e-5 in **one frame f1511→1512**, right after the walnut cover slide ends f1510.
All 16 number-row children jump with it (Datum/Datum.001/baseline 1.90 world units;
430.1 px per 15 fps preview image vs limit 54.2). Hiding under the cover is intended;
the 1-frame scale snap is not. **New row U2-105** (extends U2-59): spec keys hide_render
Constant at f1512 via add_presence, scale stays 1.

**>2×-limit fast launches** (limit 54.2 px/preview image), noted on their rows:
galleon prints U2-12 f109–127 peak 120.7, U2-38 f720–737 peak 129.5 (scale full in 4 f,
corner drop), U2-64 f1560–1577 peak 127.8 (scale full in 4 f, corner drop);
B016 Growing head U2-69 f1698–1710 peak 118.5 (FA-J22 shrink pulling the head origin in,
not a flight); Porcelain pin.061 U2-70 f1750–1767 peak 123.3 (era ticket part).
Sparse-arc rebuilds with grow-to-apex must re-pass the stutter scan.

## Still not measurable from the dump alone

Canoe/yacht/rank label px and arrow-head px (no geometry bounds in dump; galleon ~23–24 px
and "c. 1600" 26 px stand from FINAL crops). Grow-from-dot: ID cards reach full scale in
7–8 f, trade/rank galleon in 4 f (corner drops), era ticket 12 f.
