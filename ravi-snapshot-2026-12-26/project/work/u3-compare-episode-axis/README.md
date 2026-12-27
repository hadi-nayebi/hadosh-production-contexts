# U3-COMPARE-EPISODE-AXIS — STOPPED at delivery boundary, re-pin partial

**Boundary crossed:** `DAILY-U3-C5` started 04:18:41 EST Dec 26 during the re-pin loop
(c01 pinned 04:18:22, c02 04:18:36, c03 04:18:55; status check before c04 read `running`).
Per brief ("must not start during your re-pin — if it does, stop and report") this worker
stopped before pinning c04. Job left `running` for Ravi's decision; no review registered,
no code-done claimed.

## Pin state at stop (script on disk now `daad52b4…`, was `e60ccf72…`)
- c01, c02, c03: re-pinned by U3-COMPARE-EPISODE-AXIS through `draft/pin_compare.py --write`,
  honest PASS each (frames 1-842, 813-1330, 1273-2218), 5 traced inputs.
- c04, c05, unit pin: still `e60ccf72…` (old script SHA). The compare script file itself is
  already edited, so a delivery judging c05 against its pin will see script bytes != pin
  until c05 is re-pinned. Finishing c04+c05+unit pins is the remaining step once Ravi
  clears the boundary (pause DAILY-U3-C5 or authorise finishing under it).

## Fix already landed in `unit3-build/compare_gen_u3.py` (pre-edit copy beside this file)
- `boat_shaft_fail`: `shaft_axis` judged vs v6 shaft axis (basis Z normalised), not story angle.
- `boat_head_fail`: `head_axis` vs v6 shaft axis; `base_at_shaft_end` vs tail + GEN shaft
  basis X (= tail + GEN axis x drawn); v6 shaft missing refuses by name.
- `_axis_err`: degenerate/non-finite axis on either side = inf, FAIL by name.

## Proof (from PROJ, under cpulock; logs beside this file)
- `python3 work/u3-compare-episode-axis/probe.py before` — defect reproduced both ways on
  throwaway C5-dump copies with the episode turn (+23.4422 deg, story -61.0 to v6 f3800
  -37.5578) planted f3300-3309: episode-correct FAIL `shaft_axis` 0.307929, frozen-at-story
  PASS, detached-head FAIL `base_at_shaft_end` 0.05, honest PASS.
- `python3 work/u3-compare-episode-axis/probe.py after` — episode-correct PASS, frozen FAIL
  `shaft_axis`/`head_axis` 0.307929, detached-head FAIL `base_at_shaft_end`, ref-axis-zero
  FAIL `shaft_axis: inf`, honest PASS. (First after-run: my probe wrongly also demanded
  `base_at_shaft_end` in the frozen case; head base sits on its own frozen shaft end, so
  base correctly passes there. Assertion fixed, code unchanged, re-run ALL PASS.)

## Remaining for code-done
1. Ravi clears boundary; re-pin c04, c05 and unit pin via pin writer only.
2. Re-run probe `after` right before code-done; register fresh review; structured code_done.

## Finished (Ravi cleared the boundary, Dec 26 ~04:20 EST)
Re-pinned c05, c04, unit pin through `draft/pin_compare.py --write` only, honest PASS each:
- c05 frames [2919, 3491], 5 inputs (`pin-c05.log`)
- c04 frames [2159, 2978], 5 inputs (`pin-c04.log`)
- unit frames [1, 842], 5 inputs (`pin-unit.log`)
DAILY-U3-C5 outputs untouched. Probe `after` re-run right before code-done: ALL PASS,
identical to `after.log` modulo the cpulock wait line (`after-rerun.log`).
All six pins (unit + c01–c05) bind live script `daad52b4…` and their 5 traced inputs:
from PROJ `python3 work/u3-compare-episode-axis/verify_pins.py` (`verify-pins.log`).
Derived: from PROJ `python3 work/u3-compare-episode-axis/probe.py after` (`after-rerun.log`).
Named limit: the episode itself (speedboat f3704–3849) is judged on planted C5-dump
copies, not a built C6 GEN dump — U3-GEN-C6 compare is the first live episode judgment.
