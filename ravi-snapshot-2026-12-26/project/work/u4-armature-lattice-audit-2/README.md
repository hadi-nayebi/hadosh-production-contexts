# Unit 4 armature/lattice audit redo (Dec 26, 2026)

Redo of U4-ARMATURE-LATTICE-AUDIT for the
REV-U4-ARMATURE-LATTICE-AUDIT must-fix only; census, channels
and decisions already proven, not redone. Evidence:
`known-bad.log`, `run.log`, `rerun.log` (rerun diff-empty),
`run.before.log` and `armature-lattice.before.csv` (run output
and CSV byte-identical after the fix).

Must-fix: ELEMENT_TYPES claimed TUBE beside BALL, CAPSULE,
PLANE, ELLIPSOID and CUBE, but the Blender api/4.3 Metaelem
Type Items page lists exactly those five names, so a TUBE
element PASSed the judge the GEN check inherits. TUBE is the
legacy pre-CAPSULE spelling. Fix in
`work/u4-armature-lattice-audit/audit.py`: ELEMENT_TYPES is
the five doc names, the docstring cites the Metaelem Type
Items page and names TUBE as legacy refusing by name, and a
legacy tube element type plant verdicts UNKNOWN-TYPE through
classify()+judge(). The audit README wording is corrected to
the same five names.

Known-bad first: KNOWN-BAD PASS, plants 53 bad 0, including
the new legacy TUBE plant UNKNOWN-TYPE. Live re-run unchanged:
source 1376 judged 1376 named_unjudged 0 difference 0,
PASS-NONE 1376, armature_objects 0, lattice_objects 0,
meta_objects 0, datablocks_recorded 0, count_outside 0,
modifiers BEVEL 253 and WEIGHTED_NORMAL 253 with
armature_modifiers 0 and lattice_modifiers 0, bone_parents 0,
extractor family reads 0, armature_lattice_csv_rows 1376;
locked Unit 3 reference source 1631, PASS-NONE 1631, same
measured zero. Live elements are 0 either way; the fix binds
the GEN check vocabulary, so a spec declaring a TUBE element
now refuses by name before Blender instead of raising
mid-session. Decisions in U4-GEN-INPUTS stand as written.
Read-only throughout: no Blender, spec, pins or delivery.
