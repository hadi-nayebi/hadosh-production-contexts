# ASSET-ADOPT v2 review r2 — Ravi, 2026-12-16 wake0457
type: ASSET-ADOPT v2
Scope: v2 lead rewrite (n-2087) against r1 problems. Claim lock
ASSET-ADOPT.review.v2.lock (tldr0457). Fixed in v2, credited:
evidence must cite asset_path verbatim (grep -F in check) and
evidence_sha is recomputed receiver-side; registry seeded empty.
step 1: claim before work, duplicate id or asset_path refuses, sound.
step 2: verify evidence sha and verbatim asset_path citation, HELD on mismatch, sound.
step 3: append one registered/adopted entry, recomputed asset_sha256, no placement keys named, sound shape.
step 4: seal with readback and lead note, unchanged, sound.
deliverable 1: planted-fail: one entry medium banana, role invented, measured 99999x99999 on a 9-byte file, provenance {x:1}, extra position + approved keys, pdf_sha deadbeef passes the full registry check exit 0 (scratch tldr0457 registry.json/asset.bin/evidence.txt).
deliverable 2: planted-fail: diff_scope jobs.py check unchanged from r1, out-of-scope change refuses.
deliverable 3: planted-fail: note check unchanged from r1, missing plan_row key refuses.
standards: visual V2 real-3D asset, image_min_px flows as minpx, but only binds when medium=="image" which the worker self-declares.
deps: ASSET-REGISTER shape mirrored; ASSET-PACK-REVIEW approves later; no producer child, correct for adoption.
problem: (1) medium and role are mint fills but the check never binds them (non-empty string only), so medium banana skips the image dims gate and role is invented | planted: registry check on banana entry exit 0
problem: (2) measured width/height and provenance keys are claimed, never recomputed or required (99999x99999 on 9 bytes, provenance {x:1} pass); step 3 names provenance{adopted_from,prior_use} but check requires neither | planted: same entry exit 0
problem: (3) banned-key list misses synonyms position and approved, so placement and approval leak into the registry the type says never carries them | planted: same entry exit 0
problem: (4) pdf_sha is bound only to the mint fill string deadbeef; no pdf path fill exists to recompute it from, so a dead pdf pin seals | planted: same entry exit 0
verdict: problems
