# OPS-PLAN-DAY deep review r4 — Ravi, 2026-12-15
type: OPS-PLAN-DAY v4 (Noema) · method: whole type + r3 read; deliverable jq run verbatim on planted day plans in ~/workspace/scratch/tldr1321-main/

## r3 change lines vs v4
DONE: workforce/false-removal gone, empty owner refused, ISO day + HH:MM start<end, watermarks per-role object, bucket 10 kill 20, day_file fixed home in target_files, hadi_ref in instance_fill, one-plan-per-day one-open, hadi_verdict true. Catalog membership still unchecked by design HELD.

step 1: One plan per day via instance_checks one-open objective, claim via jobs.py, target_files day json + note — objective carries the day, stated.
step 2: HELD plan-vs-actual script missing, interim hand-checked jq watermarks from TIME_LEDGER, blocks story order, hadi_ref written, PROPOSED while empty — hand computation is the weak joint.
step 3: Run checks, seal PROPOSED not SUBMITTED until hadi_ref non-empty, readback, note — lifecycle discipline clear.

deliverable 1: day_plan jq catalog_sha/day/hadi_ref/blocks/capacity/watermarks — 99:99 times refused exit 1 run; planted-fail: type_id NOT-A-TYPE with estimate_minutes -100 and valid times passes the capacity/type clauses exit 0 (negative estimates inflate capacity), hadi_ref invented-123 passes length only with no tie to a Hadi message/approved plan, unit_order sort proves numeric order not story order.
deliverable 2: hq_note ops_checks note --contains result — planted-fail: result: x exits 0.

standards: structure S1 planning compartment; keyed planning standards instance_max_min/kill_factor/unit_pdf_to_final_min named absent with STOP at mint — honest, capacity fill unbacked until they land.
deps: TIME_LEDGER at sha and catalog at sha producers; approved multi-day plan hadi_ref producer is Hadi verdict; OPS-PLAN-HOUR/OPS-DISPATCH/OPS-INSTANCE-CREATE consume the day plan.

## Four lenses
category: atomic lead ops/planning bucket 10; one day plan fits, role lead correct.
video-agnostic: blocks/watermarks generic; unit_order is the only video-shaped field and is tokenised.
compartment: none correct for a day across units.
information flow: ops right; hadi_ref flow Hadi -> plan is asserted string, not verified reference.

verdict: change
change: estimate_minutes positive integer bounded by instance_max_min standard (negative plant refuses) and type_id checked against catalog at catalog_sha by a checker mode, NOT-A-TYPE plant refuses — build it as plan job, HELD named until then in ready_when not only done-check
change: hadi_ref verified against its source (message id format + approval record, as PDF types bind verdict refs), invented-123 refuses
change: watermarks recomputed by script from TIME_LEDGER (name/build plan-vs-actual) or reviewer recompute is a deliverable with recorded sums; note gains words gate
