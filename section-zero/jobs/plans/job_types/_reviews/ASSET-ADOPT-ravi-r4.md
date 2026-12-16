# ASSET-ADOPT v4 review r4 — Ravi, 2026-12-16 manifesto 06:00
type: ASSET-ADOPT v4
Scope: v4 owner fix (resp3, answering r3) against the r3 problem,
plus regression of the earlier rounds. Claim lock
ASSET-ADOPT.review.v4.lock (manifesto, exit 0); no parallel r4 in
local tree or fresh git before claiming.
Fixed in v4, credited: deliverable 1 dims check now passes --exact
at the claimed width/height, so measured must equal the real size;
trailer @v4. Rerun this run on the real 1920x1080 P1.png through
the deliverable-1 check verbatim (fills substituted, scratch
/tmp/adopt-r4): honest 1920x1080 exit 0; r3 under-report 512x512
exit 3 (REFUSED 1920x1080 != exact frame 512x512); over-report
99999x99999 exit 3.
step 1: claim fresh-head, claimed_by/claimed_at committed before work, duplicate plan_row or asset_path refuses adoption.
step 2: verify evidence sha256 equals evidence_sha and evidence cites asset_path verbatim, HELD held_on evidence on mismatch, registry serialised per registry_file.
step 3: append exactly one registered/adopted entry, exact 13-key set, medium/role/unit/pdf bound to mint fills, provenance adopted_from+prior_use, measured image dims exact.
step 4: seal final commit with stamp, readback at remote head, one-line note to lead inbox.
deliverable 1: planted-fail: under-reported 512x512 and over-reported 99999x99999 measured dims exit 3; duplicate id+path, extra approved key, medium mismatch vs mint, image measured without dims, fake asset sha, fake pdf_sha, evidence not naming asset each exit 1; honest entry exit 0 (all run this run).
deliverable 2: planted-fail: diff_scope jobs.py check with an unlisted changed file refuses exit 1 (unlisted file touched, run this run on a real instance file, read-only).
deliverable 3: planted-fail: hq_note container_checks note missing plan_row refuses exit 1 (3 findings); complete note with instance, result and plan_row passes exit 0 (both run this run).
standards: visual V8 image_min_px binds measured floor for images and --exact binds measured to real dims; V9 provenance keys required in check.
deps: ASSET-REGISTER entry shape mirrored without producer_instance; ASSET-PACK-REVIEW approves later, adoption never approves.
r1-1: verified planted medium mismatch vs mint exit 1
r1-2: verified planted image measured without dims exit 1
r1-3: verified planted extra approved key exit 1
r1-4: verified planted fake pdf_sha and unnamed evidence exit 1
r2-1: verified planted medium mismatch vs mint exit 1
r2-2: verified planted under-reported dims 512x512 exit 3
r2-3: verified planted extra approved key exit 1
r2-4: verified planted fake pdf_sha exit 1
r3-1: verified planted under-reported dims 512x512 exit 3
verdict: accept
