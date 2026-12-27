# REV-checks: independent review of G8–G11 (Dec 24, 2026)

Reviewer job REV-checks, read-only. Nothing in any scene or film file was changed;
the only file written is this report. Method: read `worker_review` and
`section_zero_standards` skills, `CHECKS-BASELINE.md`, and `motion_audit.py`;
re-ran the checks in plain Python from the saved frame dumps
(`python3 motion_audit.py --from-frame-dump checks-baseline/fd-uN.json`);
ran `tests/test_motion_audit.py`; and ran synthetic bad-scene probes against
`frame_rules()` to look for false negatives (a bad scene that passes).

## Verdict per check

| Check | Known case caught? | Verdict |
|---|---|---|
| G8 grid Z = world Z | Yes, #18 at 55.82° | **PASS** as a detector; holes below |
| G9 grid origin = arrow tails | Yes, #24 at 1.0230 u | **PASS** as a detector; holes below |
| G10 grid on while subject | Yes, #9 f541–1851 | **PASS** as a detector; window-dependent |
| G11 clearance ≥ 8 px | Yes, #10 at −21.3 px | **PASS** as a detector; narrow coverage |
| Old G1–G7/W unchanged | 9 old stub cases pass | **PASS** (with caveat) |
| Tests | 15/15 pass | **PASS** |
| G8–G11 as a *guarantee* before render | — | **FAIL / FLAG**: false-negative holes below must close first |

## Re-run evidence (matches CHECKS-BASELINE.md)

All four re-runs exit 1 (FAIL) and the JSON output is **identical** to the
saved `checks-baseline/uN-g8-11.json` for U3, U4, U5 and U6.

| Case | Check | Re-measured |
|---|---|---|
| #18 U5 grid as wall | G8 FAIL | Common grid Z **55.82°** from world Z (visible f1357–1649, f1981–2221, f2973–3121); Origin grid also 55.82° |
| #24 U5 landed hub off | G9 FAIL | Origin grid vs tails **1.0230 u**, off-hub f3089–3157 and f3213–3236 (also f297–333, f849–877); Common grid 0.0000 u |
| #9 U4 grid gone | G10 FAIL | Window f504–1851: no grid on **329 of 339** sampled frames, **f541–1851**; FLAG fade alpha 0.099 at f525–537 |
| #10 U4 cutter overlap | G11 FAIL | `B043 \| Patrol course` vs `Head \| houseboat` **−21.3 px** (f989–1285, worst f1021); vs `Map pin \| houseboat` −9.2 px |

Full table also reproduced: U3 G8 PASS / G9 FAIL 0.0380 u / G11 FAIL 17 pairs;
U4 G8 PASS / G9 FAIL 0.0040 u and 0.0380 u / G10 FAIL / G11 FAIL 13 pairs;
U5 G8+G9+G10 FAIL, G11 PASS; U6 G8 FAIL worst 83.21° / G9 FAIL 1.0230 u,
37.7 px f1–669 / G10 FAIL f673–1348 and f2220–2229 / G11 FAIL 6 pairs.

Minor baseline-text slips (numbers in the JSON are right): the U5 G10 gap list
in CHECKS-BASELINE.md omits the single sampled frame **f186** (Origin grid
scale 1e-6 there, i.e. still off at the window's first frame; 463 of 764
sampled frames have no grid), and two U4 G11 ranges are written as f1–217
where the samples are f57–61 + f89–217.

## Old G1–G7 behaviour

`frame_rules()`/`frame_dump()` are a separate block; `analyse()` is not called
by the `--frame-spec`/`--from-frame-dump` CLI path, and the 9 pre-existing
stub cases in `tests/test_motion_audit.py` still pass with the same failed
codes (G4, G3, G4+G5, G2, G1+G6, G1+G6, W1+W2, plus 2 PASS). All 15 test
cases pass (9 old + 6 new), exit 0.

Caveat: the pre-J1 copy named in the handoff (`/tmp/j1/motion_audit.pre-J1.py`)
no longer exists, and there is no git history for this file, so "unchanged"
is proven by the stub cases and code separation, not by a diff. Workflow
risk: a `--frame-spec` run prints `OVERALL G8-G11` and never runs G1–G7/W,
so a G8–G11 PASS alone must not be read as a whole-scene pass.

## False negatives: bad scenes that pass (all proven with synthetic probes)

1. **Sampling step 4.** Baseline dumps sample every 4th frame. A tilt,
   off-hub jump, grid gap or overlap lasting 1–3 frames between samples
   passes unseen. Hadi's standard is numbers on *every* frame; the final
   gate must run `--frame-step 1`.
2. **G8 is sign- and identity-blind.** `ang(..., signed=False)` for Z and
   "X/Y within 0.1° of world XY" means a grid with **Z pointing down**,
   **X and Y swapped** (reflected handedness, SIZE/HISTORY exchanged) passes
   G8 at 0.00°. Probe: ax=+Y, ay=+X, az=−Z → PASS. Fix: signed angle to
   +Z, ax·ay·az handedness, and each axis against its named world axis.
3. **Missing spec objects are silent.** If a grid named in the spec is not
   found, it simply isn't in the dump: no FAIL, no FLAG. This already
   happens — the U6 spec lists `Common grid`, the U6 dump contains only
   `Origin grid`, and nothing reports the absence. Same shape elsewhere:
   no arrows visible → G9 prints INFO and passes (probe: grid origin 10 u
   from the hub, arrows absent → PASS); empty covers/points → G11 INFO,
   PASS. Fix: every spec grid/arrow/cover/point must resolve, or FAIL;
   "nothing to check" must be a FAIL or an explicit recorded waiver.
4. **G10 depends entirely on hand-written windows.** No window (U3) → grid
   absent while arrows are on is only a FLAG, overall PASS (probe-proven).
   A window drawn too narrow, or stale after a retime, passes a real gap.
   Inside a window, alpha is the **maximum** over line segments (one stray
   segment at alpha 1 counts as "grid on"), alpha is object-colour alpha
   only (material/compositor brightness unseen), and there is no absolute
   floor: alpha 0.051 at scale 0.001 inside the window passes with no flag
   (probe-proven; dimming is FLAG-only, never FAIL). Fix: absolute alpha
   floor near the event's intended level, a scale/L floor, segment-alpha
   percentile instead of max, and windows re-derived per cut.
5. **G11 coverage is narrow and owner-exempt.** Covers are only `Rim |`
   (U3/U4), 2 tag rims (U5), drum rims (U6); points are only `Head |` /
   `Pin |` / `Map pin |` rects. Labels, axis pills, boat models, shafts,
   tip balls as separate objects, and the hub itself are unchecked, so a
   label or model covering a tip passes. A cover is never checked against
   its **own** boat's points: probe with a model exactly over its own head
   rect → PASS (the exemption is meant for resting on its own pin; it also
   exempts its own head). Rects are projected bounding boxes of parts with
   alpha ≥ 0.05 on sampled frames; a part behind the camera is dropped
   from the rect, truncating it. Fix: widen patterns per unit, exempt only
   the own pin (not the own head), and treat dropped/behind-camera parts
   as a flag.
6. **Visibility thresholds hide faint bad grids from G8/G9.** A grid at
   alpha 0.049 is "not visible": a 90°-tilted grid at alpha 0.049 passes
   G8 (probe-proven; only G10's window, if one exists, catches it as
   "gone"). Fix: run G8/G9 on any grid with scale on, whatever its alpha,
   or lower the alpha floor and report near-threshold frames.
7. **G9 tail derivation can be fooled by naming/geometry.** Tails come from
   objects matching `Shaft | k` only; an arrow family named differently
   (mean/step/house arrows) is unchecked, duplicate `Shaft | k` objects
   overwrite each other in the dump, and the tail is the bound-box end
   farther from the head — a bent/multi-segment shaft or a missing head
   can put the "tail" at the wrong end. The px half of G9 also reads 0
   when a point projects behind the camera (the u half still catches it).

## What must happen before G8–G11 gate a render

- Run at `--frame-step 1` for the final gate (step 4 is fine for scouting).
- G8 signed + handedness + axis identity; G8/G9 regardless of alpha.
- Missing spec objects, empty G11, and no-window G10 = FAIL or written waiver.
- G10 absolute alpha/scale floors; segment alpha by percentile, not max.
- G11 wider cover/point patterns; own-pin exemption only.
- Always run G1–G7/W alongside; never report G8–G11 alone as "the audit".

With those closed, the checks are the right shape: they caught all four
known cases with the audit's own numbers, reproduced exactly from saved
dumps, and found real extra defects (tray grid 0.038 u below the hub,
persistent card-over-head overlaps) that the earlier review missed.
