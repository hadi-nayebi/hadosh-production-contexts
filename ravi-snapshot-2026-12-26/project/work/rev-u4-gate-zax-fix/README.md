# REV-U4-GATE-ZAX-FIX — review of U4-GATE-ZAX-FIX (gate ZAX kit/story split)

**Verdict: right way. 0 MUST-FIX, 1 ARCHIVE.** Gate judged: `unit4-build/gate_u4_gen.py` sha256 313eb2a1… (matches builder README).

## Critical list (covered)
1. Selftest rerun: `render-slot/cpulock --job REV-U4-GATE-ZAX-FIX -- nice -n 15 python3 unit4-build/gate_u4_gen.py --selftest` → rc 0, `SELFTEST PASS (48/48)` (selftest.log).
2. Real v3 c01 slice (f1-680), z_axis false (= live spec/sets.json:85) → ZAX PASS "first drawn f58". Story Z f41 → FAIL "story Z drawn before the intro f58 on f41-57 (Spindle | inlay)". GridZ | spindle from f1 → FAIL "kit grid Z drawn while spec z_axis false on f1-680".
3. Unseen plants (probe_unseen.py, same real-v3 fixture, log probe_unseen.log) → 11/11 as expected:
   - GridZ | spindle drawn ONLY f600 → FAIL "on f600"
   - kit 'Origin grid | … | z+ ruler' drawn f300-320 → FAIL (ruler branch of KIT_Z_PAT works)
   - story Z hidden f58-88 → FAIL "not drawn in f58-88"; hidden f58-87 (drawn f88, inside 30 f grace) → PASS (boundary right)
   - GEN kit-arrow names `Rod | B036 | Speed axis` / `Arrowhead | B036 | Speed axis` (arrow_layer.arrow_names history kind, id 'B036 | Speed axis'): right timing PASS; rod early f41 FAIL; **arrowhead alone early f41 FAIL**; hidden f58-88 FAIL
   - brief spelling `Rod/Arrowhead | B036 Speed axis` (no middle pipe): head early FAIL
4. Key concern — will the GEN Z be judged? **Yes.** Z_PAT = `(?i)spindle|speed axis` (substring, case-insensitive) matches both arrow_layer spellings; KIT_Z_PAT (`^GridZ\b`, `^Origin grid |.*| z spindle$`, `| z[+-] ruler$`) does not, so they land in story Z. The EMPTY root 'B036 | Speed axis' is excluded by the MESH/CURVE/FONT filter (correct: empties don't render). The current spec route (spec-hub-fill z_axis: "v3 story asset kept as it stands … NOT a kit arrow") is judged through `Spindle | inlay` (MESH, v3 drawn f58-1325). KIT_Z_PAT names checked against kit/grid_asset.py l.57, 696, 713. 'Speed grid | Spindle' in the spec is a material, not an object (no false story Z).

## Findings
- ARCHIVE A1: under the current route (v3 asset kept), the head is plain `Arrowhead` (v3 drawn f58-514) and does not match Z_PAT, so a head-only early appearance would pass (probe row "only Arrowhead drawn early f41" → PASS). Not must-fix: no live input produces it (v3 head and spindle share drawn start f58 under one parent B036 | Speed axis; the rod is always judged), and under the kit route the head is named and judged. Disposition dropped, reason in review-archive.jsonl; flag to Ravi: if GEN keeps 'Arrowhead' and retimes it separately, include it by parent.

Nothing changed in the product. No Blender.

## Census
`python3 work/rev-u4-gate-zax-fix/census_z.py` (cwd PROJ, census_z.log): Z parts in real v3 = Spindle | inlay (story, judged), B036 | Speed axis (EMPTY, non-render), Arrowhead (MESH under B036 | Speed axis) → count_outside 1 = archive A1.
Recorded via jobsdb (record.py): REV done with method_verdict + spelling_shape_evidence; verdict copied onto U4-GATE-ZAX-FIX (reviewed_by set, status left code-done).
