# REV-U5-ARROW-3D-2 — review of U5-ARROW-3D-2 (Unit 5 tip-arrow tails follow the v7 slide)

Reviewer worker 3188d27a-8b96-4591-b55b-710a6288cc11, 2026-12-26 ~17:30 EST. Read-only; no Blender session used
(the as-is loop holds priority on the slot). **Verdict: RIGHT WAY — no must-fix.**

Judged from the builder's real-Blender logs (4 boats, every frame 1–3380) plus a plain-Python pass over all 13 boats
using the kit planner (`AL.tail_at`/`tip_at`/`hub_at`, the same functions the Blender keys come from; Blender matched
them within 5e-5 on the 4 boats) against the v7 dump (`unit5-build/dump/v7.*`, GEN timeline via retime.json).

## Critical list
| # | Item | Evidence | Result |
|---|---|---|---|
| 1 | No tail jump on any of 13 boats while drawn, frame to frame vs v7 | `all13.log`: max step 0.01044 u (f972) on all 13, below v7's own 0.0108; built path fraction vs v7 path fraction over GEN 895–1042 differs 0.0000 on all 13 (v7 timing incl. the f992 pause kept); slide frames all drawn. Blender `blender_continuity_NEW.log`: 4 boats, step ≤0.01044, tail err ≤4.8e-5, tip ≤5.0e-5, 0 hide faults. OLD known-bad: 1.023 u at f930 FAIL | covered, pass |
| 2 | Tails never return to local | `all13.log`: frames on Hub | local after 1042 = 0 on all 13; arrows.json hub_spans `[[1,895,local],[1042,3380,distant]]` | covered, pass |
| 3 | Length bound changed 5% → v7 max +10%, re-judged without rerun; cutter 0.084 vs v7 0.074 | Bound from the reference is the right way (5% was invented). Re-judging is legitimate: the measured numbers are deterministic, only the threshold changed. **But** the builder measured v7 on 4 of 13 boats (0.1158); over all 13 v7 reaches 0.1622 (trireme f914). Built all-13 max 0.1274 (trireme f916), under its own v7. Built exceeds its own v7 on 7 boats, largest galleon 0.0946 vs 0.0652 (+0.029) — a smooth ~3% difference per frame during a continuous 146-frame slide, from the straight O→F3-FAR line vs v7's slightly curved path to the old FAR. No step, no snap; Hadi sees the same slide | covered, pass; bound population → archive A1 |
| 4 | Named refusal of undeclared hub change while drawn; hidden hub change still allowed | `probe.log` 12 known-bads refused by name (incl. switch at 930). `hidden_switch.log` (reviewer): canoe switch inside hidden gap 593–730 with no slide → ACCEPTED; switch at 930 drawn → REFUSED by name | covered, pass; missing positive test → archive A2 |
| 5 | Frozen Units 1–4 identical; camera.json byte-equal | `compare.log` IDENTICAL (u1-full, u2-full, u3-full, u3-c1, u4-full; kA/kB kit copies differing only by this change). camera.json sha 84896640… equal to `before/` (rechecked by reviewer) | covered, pass |
| 6 | v7 ~5 mm fade-in tail bob not reproduced | ~0.005 u against a 1.02 u slide (about 0.5%), v7 construction noise during fade-up that returns to O, not a story motion; tail resting exactly on its origin is the intent (world-space rule: tail sits on the hub) | ARCHIVE A3 (dropped) |

Also seen: dryrun all layers ok (`dryrun.log`), test_arrow_layer 178/178, probe_multi 69/69, probes 91/91.

## Archive (written to ops/review-archive.jsonl)
- A1 — v7 length-ratio bound measured on the 4 Blender boats only (0.1158), not the full 13 (0.1622). Lesson: a bound
  taken from the reference is measured over the whole population the check judges. Disposition: lesson
  (section_zero_unit_upgrade Lessons).
- A2 — the "hidden hub change still allowed" path had no positive test in the builder's suite (proven only here).
  Disposition: lesson (worker_build: every path a new refusal leaves open gets a positive test).
- A3 — v7 fade-in tail bob not reproduced. Dropped: sub-percent construction noise, not intent.

Commands: `python3 work/rev-u5-arrow-3d-2/all13.py` (log all13.log), `python3 work/rev-u5-arrow-3d-2/hidden_switch.py`
(log hidden_switch.log), cwd PROJ.
