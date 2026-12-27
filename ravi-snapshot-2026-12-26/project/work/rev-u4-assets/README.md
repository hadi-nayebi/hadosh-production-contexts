# REV-U4-ASSETS — review of U4-ASSETS (Dec 26, 2026)

Verdict: **right way**. Must-fix: none. Archive: none.

Critical list covered (cwd PROJ for every command):
- Real product: `unit4-build/assets/u4_props.blend` sha256 f48734d0…6c26 = proof output_sha256; v3 source sha256 e6ecc3aa…4901 unchanged (sha256sum rerun).
- Check rerun: `python3 unit4-build/check_u4_assets.py` → CHECK PASS kept 459 excluded 141, 15 known-bads caught (check-rerun.log, 1.5 s).
- Census rerun: `python3 work/U4-ASSETS/census_count.py` → identical to builder census.log (census-rerun.log).
- Independent census from dump: `python3 work/rev-u4-assets/indep_census.py` → dump 1376 = census 1376 names equal; groups.json members 459 == census kept; kept never visible 0; deleted leftovers visible 0; excluded visible objects are all rigs/leaders/grid the kit rebuilds (indep-census.log).
- Z axis once: `python3 work/rev-u4-assets/z_dup_census.py` (every object within 0.06 of the hub) + blend_census of the library and workshop set (lib-z.log): only Z-like objects = B036 | Speed axis (Spindle | inlay + Arrowhead, first drawn f58). Size/History axis empties + notches/tags are XY story props on the tray (f1–93, same life as v3 grid; their bars Major axis/.001 excluded, kit grid principal axes replace them). B037 Suspended XY sits at z 1.38 (lifted plane), not a second hub axis. Set Z-like = keyboard `Key | Z`, `Print | Z`. Kit grid z_axis false is declared in spec/intended-differences.json and spec-hub-fill.json z_axis route.
- Clear plate drop verified in the dump: compositor Mix (MIX) Fac 0.0 unlinked, no compositor fcurves, input 1 = ViewLayer → "Under the prints" never reaches the picture.
- Sign: not copied; check refuses a local `B007 | LANGUAGE MODELS`; smoke shows 2 linked sign instances.
- Unseen spellings: classifier regex census (spelling-census.log) count outside 5, all legitimate (story-axis arrowheads, Speed heading, a deleted leftover). Plants into check problems() (plant.log): `arrowhead.016`, `Grid • divisions.001`, `Spindle | inlay.001`, `Vector|canoe` → all refused by name ("undeclared local object").

Named limits accepted (builder's own): camera-parented B040 / Photograph / Flash cleared, layout must re-parent (U3 precedent); fade/look prep judged picture-neutral from smoke + Fac 0, not a render.

Flag for coordinator (outside this job's boundary, not a U4-ASSETS fault): `unit4-build/gen-inputs-decisions.json` lines 51–52 still say "spec declares z_axis true" — contradicts the 14:05 decision (z_axis false). U4-SPEC-FILL must not read it as the grid setting. groups.json note "Z AXIS TWICE RISK … must pick one" is now decided.
