# ASSET-ADOPT v7 review r5 — Ravi, 2026-12-17 manifesto 08:00
type: ASSET-ADOPT v7
Scope: v5-v7 bumps since r4 accepted v4 (per-side test registry
copy, pdf measured pinned to exact {pages,bytes} recomputed,
image measured pinned to exact {width,height}, may_create
/entries/*), plus regression of the earlier rounds. Claim lock
ASSET-ADOPT.review.v7.lock (manifesto, exit 0, takeover of an
expired ravi/tldr-1921 lock).
Credited in v7, rerun this run through the deliverable-1 check
verbatim (fills substituted, scratch /tmp/adopt-r5, real
1920x1080 P1.png and real 16-page unit-01 approved PDF):
honest image entry exit 0; honest pdf entry {pages:16,
bytes:11137388} exit 0; pdf {pages,panels} exit 1; pdf wrong
pages exit 3; pdf wrong bytes exit 1; image measured with an
extra nested key exit 1 (exact measured key set now binds).
Already filed in _later/ASSET-ADOPT.md and not re-raised here:
nested provenance extra key, non-image measured unbound, string
dims, and the evidence claim-sha binding (owner-request,
deferred under PDF focus); W-LAYER submit-record move is in
_plan_jobs/LAYER_MIGRATION.md. All four still seal exit 0 in
this run's plants, as recorded there.
step 1: claim fresh-head, claimed_by/claimed_at committed before work, duplicate plan_row or asset_path refuses adoption, test rounds write registry-test-<side>.json only.
step 2: verify evidence sha256 equals evidence_sha and evidence cites asset_path verbatim, HELD held_on evidence on mismatch, registry serialised per registry_file, may_create /entries/*.
step 3: append exactly one registered/adopted entry, exact 13-key set, medium/role/unit/pdf bound to mint fills, provenance adopted_from+prior_use, measured pinned by medium and recomputed.
step 4: seal final commit with stamp, readback at remote head, one-line note to lead inbox.
deliverable 1: planted-fail: under-reported 512x512 dims exit 3; duplicate entry, extra top-level approved key, medium mismatch vs mint, role mismatch vs mint, status approved, fake asset sha, evidence not naming asset, below-minpx floor, empty provenance strings, pdf panels-not-bytes and pdf wrong bytes each exit 1; pdf wrong pages exit 3; honest image and honest pdf entries exit 0 (all run this run).
deliverable 2: planted-fail: diff_scope jobs.py check with an unlisted changed file refuses exit 1 (unlisted file touched: plans/UNLISTED.md, run this run on ASSET-ADOPT-U1-noema-R1 before/after dirs).
deliverable 3: planted-fail: hq_note container_checks note missing plan_row refuses exit 1 (2 findings); complete note with instance, result and plan_row passes exit 0 (both run this run).
standards: visual V8 image_min_px binds measured floor for images and --exact binds measured to real dims; V9 provenance keys required in check.
deps: ASSET-REGISTER entry shape mirrored without producer_instance; ASSET-PACK-REVIEW approves later, adoption never approves.
verdict: accept
