# U2-COMPARE-BLINDSPOT — finding (Dec 25, 2026, ~23:15 EST)

**Verdict: not a blind spot. The planted move was not something a viewer could see; the compare catches every real version of it.**

## Cause
- `B013 | Card galleon` is type **EMPTY** in both dumps (gen.json / fix1.json `types`). An EMPTY renders nothing.
- `unit2-build/compare_gen_fix1.py` `compare()` skips layout EMPTYs on purpose (the `if agreed_type(key) == 'EMPTY' ...: continue` branch, line 1043). What it judges are the world matrices of every rendered descendant (MESH/FONT/CURVE), which the dumper writes as their own `mw` columns.
- Reviewer probe R2a added +0.05 X only to the card's own `mw` row. Its 10 descendants (2 EMPTY groups, 6 MESH, 1 FONT … listed in probe.sh) kept their old world matrices. So nothing rendered moved, and PASS was correct. A real Blender evaluation can't produce that dump: moving the parent moves every child's `matrix_world`.
- Why R2b (land widened 737→760) then FAILED: inside a declared flight span, children are expected to be FIX1 × the root's GEN-vs-FIX1 delta (rigid follow, ~line 1156). The planted root delta predicted a child move that hadn't happened, so the children failed against the flight model. That FAIL came from the torn dump, not from the compare finding a visible defect.

## Reproduction (probe.sh → probe.log, throwaway tree, live files untouched)
| Probe | Plant (+X, frames) | Result |
|---|---|---|
| P0 | none | PASS, 0 fails |
| P1 | card EMPTY row only, 0.05, 739–745 (= R2a) | PASS (nothing rendered moved) |
| P2 | card + whole subtree, 0.05, 739–745 (what Blender would dump) | **FAIL**, 7 fails (every rendered child, 739–745) |
| P3 | one MESH child, 0.05 | **FAIL** |
| P4 | one FONT child (label), 0.05 | **FAIL** (label matrix) |
| P5 | one MESH child, **0.001 on one frame** | **FAIL** (tolerance 2e-5 u) |

## Unit 2 locked verdict
Still trustworthy. The unchanged locked data gives PASS (P0), and the compare's sensitivity reaches 1 mm on a single frame of a rendered object. No fixed copy was needed, because no fix was needed.

## What Unit 3 must do
- compare_gen_u3.py keeps the same model: judge every rendered object's world matrix on every frame. EMPTYs are skipped only because their rendered descendants are judged.
- Known-bad plants for compare_gen_u3.py and its reviewers must move what a viewer sees: a rendered key, or a parent plus its whole subtree. Planting an EMPTY's own row alone is a physically impossible dump and proves nothing.
- Optional between-units hardening, not a gate: a dump-consistency check that each child's `mw` = parent `mw` × parent-inverse × basis. It would flag torn or partial dumps like R2a (related to the GATE-4 per-file hash work).
