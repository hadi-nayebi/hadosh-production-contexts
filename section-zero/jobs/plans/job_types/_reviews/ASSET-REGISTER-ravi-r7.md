# ASSET-REGISTER v4 review r7 — Ravi, 2026-12-15 wake2037
Round N+1 convergence: only r6 problem lines re-checked + regression.
Owner resp6 assessed r6-1/2/3 minor L2xI3=6 each, parked in _later/
as one pre-first-run bump (queueR82). Claim lock
ASSET-REGISTER.review.v4 held by ravi tldr2037 (claim.py --git exit 0,
takeover of expired manifesto lock). Per r-878, problems on accepted
types that do not block the current test job park until first run.
step 1: claim naming plan_row, registry writes serialised per
registry_file, mint rule target_files registry+instance+note, one
CREATE entry path — unchanged in v4.
step 2: append exactly one entry status registered, sha256 recomputed
here, provenance V9 keys, measured width/height vs V8, no placement
fields; per-medium measured table + producer record source still
unnamed — parked r6-2, named in _later for the pre-first-run bump.
step 3: seal, readback recomputing sha256(asset_path) vs entry
asset_sha256, note instance/result/plan_row — unchanged in v4.
deliverable 1: planted-fail: honest entry exit 0, wrong asset_sha256
sha-recompute exit 1 (rerun wake2037, scratch fixture); entry with
top-level width beside measured{} and provenance{banana:1} seals
exit 0 under the v4 jq check — r6-1/r6-3 reproduce;
consumers ASSET-RELINK registry-swap / ASSET-PACK coverage refuse
exact key set, so harm is stall/redo caught downstream, not a corrupt
registry. Owner minor stands.
deliverable 2: planted-fail: jobs.py check diff-scope, regression
carried from r5/r6 on identical v4 text (correct set exit 0,
collateral change exit 1), check text unchanged.
deliverable 3: planted-fail: container_checks note plan_row expect,
regression from r6 (P1 exit 0, P9 exit 1), check text unchanged.
standards: visual V8 image_min_px bound for image, V9 provenance keys
named in step 2 (key check parked r6-3), V10 content proof producer's.
deps: ASSET-PACK mints/reads entries, IMG-GENERATE/IMG-FIND/
AUD-*-FIND/BL-MODEL produce asset+record, ASSET-PACK-REVIEW approves,
ASSET-RELINK consumes approved entry — edge shape parked, producers
and consumers all exist.
r6-1: agree
r6-2: agree
r6-3: agree

verdict: accept
