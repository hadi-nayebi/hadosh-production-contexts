# video_build/tools

Beat-build tools for Section Zero's JSON video build (staging tree `sz-next`, checked out locally at
`~/workspace/section-zero/video_build/staging/section-zero/muse-polish`).

## The beat gate: one copy, in git (M3, 2026-12-20)

`canonical/` is the ONE beat gate and everything it reads. It is the git home of the files that until
2026-12-20 existed only on the build VM:

| file | what it is |
|---|---|
| `canonical/vb_gate.py` | the beat gate G1–G8 (`vb_gate.py <BEAT> [--tree ..] [--evidence ..] [--no-capture]`) |
| `canonical/vb_validate.py` | G7's validator: runs the tree's own `tools/validate_compartments.py` unchanged, relabels every line to the beat's **story** unit (from `plans/context/video.json`), adds coverage checks (`cov` lines: node assets/sha, camera anchors, audio takes) for beats outside compartments/2 units. `--selftest` plants a U5 and a U8 error on a scratch copy |
| `canonical/vb_g7.py` | G7 judge: errors this beat ADDS vs the baseline (beat token or an asset it uses, multiset, unit labels masked). `--selftest` |
| `canonical/vb_slice.py` | G6 capture slice (prunes picture subtrees invisible around the beat, so Chromium does not OOM) |
| `canonical/validate_baseline_a4cdc6b.txt` | G7 reference: `vb_validate.py` output on staging commit a4cdc6b with `VC_CONTEXT_ROOT` = plans/context checkout (353 ERROR lines; regenerated M4 2026-12-20 from 576, the 224 removed were false 'file X does not exist' src lookups). `vb_g7` masks unit labels. Regenerate only together with a change to the validator's resolution, in the same commit. |

`VC_CONTEXT_ROOT`: `vb_validate.py` defaults it to `~/workspace/section-zero/polish/plans/context` (the value documented in staging `compartment_visual_wire.py`); an explicit env var wins. Unset, staging src references resolved from staging `tools/` and ~200 'does not exist' errors were false.

How it is reached (all three run the same bytes):
- `~/workspace/section-zero/video_build/vb_gate.py` (and its siblings there) are **symlinks** into
  `plans/context/video_build/tools/canonical/` — the local canonical path keeps working.
- `plans/context/video_build/tools/vb_gate.py` is a thin wrapper that `execv`s the canonical gate
  (`VB_GATE_CANONICAL` overrides; it refuses rather than run old code).
- Machine-wide capture lock: `~/workspace/section-zero/video_build/capture.lock` (override `VB_CAPTURE_LOCK`),
  fixed path so every route shares one lock.
- `continuity_check.py` (G8) is read from this `tools/` dir or the local video_build dir (identical copies).

Edit the gate only in `canonical/`; never copy it elsewhere. The old `tools/vb_g7.py` copy was removed
(it was the pre-M3 judge and nothing imported it).

## Unit labels in validator output

Staging's scene root still carries a compartment-era `units` table (U01..U08 = sequence partitions;
root U06 = B078..B086.6). `validate_compartments` used to label every error with it, so all 782 staging
errors read "unit U06" though they sit in story Units 7, 8 and 9. `vb_validate.py` prints story units
(U1..U14, from `video.json`); a line naming only a sequence partition reads `seq-unit U06 (B078-B086.6)`.

## Other tools here
`vb_status.py` (+ `test_vb_status.py`, `verdict_rules.py`) — build status/verdict census;
`continuity_check.py`, `continuity_scan.py` — object continuity (G8).
