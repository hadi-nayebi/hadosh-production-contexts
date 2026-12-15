# ASSET-PACK-REVIEW v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but role says builder for a receiver review: role lane must be reviewer so pickup routes it away from the pack's makers, and non-maker is only in do_not_pick_when prose
step 2: "non-maker byte/hash proof; sample assets open" names no sample size, no hash algorithm, no comparison target (registry hash vs file bytes), and "open" has no pass condition, so two reviewers run different reviews
step 3: seal plus remote readback is right, but a fail verdict seals exactly like a pass: nothing routes fail to REJECTED/-R or names the fixing type per failed asset

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; verdict and hashes are never parsed. planted-fail: ran it on {"verdict":"fail","hashes_match":false} inside allowed paths — CHECK PASS exit 0; a review that found failure submits as success
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id and verdict grep

standards: V8 (at least render-frame size — sampled assets must be checked against it, step 2 never says) V9 (provenance keys non-empty — receiver review is where missing provenance is caught) V10 (real content, blank frames refused — "sample assets open" must include the content check, not just opening)
deps: ASSET-PACK produces the pack, but ASSET-PACK's own output says it closes only when every plan id is registry-approved with ASSET-PACK-REVIEW last — so ready_when "ASSET-PACK" is circular/ambiguous: name the exact state (all ASSET-REGISTER children DONE) that makes this review ready; ASSET-REGISTER is the direct producer of the hashes checked

Lenses:
- category: this is a review type wearing builder role/default_lane; category wrong in front matter even though title/output say review. review_method "sample 5 claims" is the generic template line, not this review's method.
- video-agnostic: clean, no video names/numbers.
- compartment: unit is right (per-unit pack); verdict must enumerate asset ids inside that unit only.
- information flow: PDF->assets is the pack's flow; this type's flow is review of assets against registry — declare it so pickup injects registry+standards, not PDF context alone.

verdict: change
change: role/default_lane reviewer; non-maker enforced in the deliverable check (claimed_by not in pack makers), not only do_not_pick_when prose
change: step 2 defines the proof: recompute sha256 of every registered asset file vs registry hash (all, not sample — hashing is cheap), open/sample rule with size and V8/V9/V10 checks named
change: deliverable 1 check parses the verdict: fail verdict or any hash mismatch exits nonzero / routes REJECTED with per-asset fixing type; planted fail-verdict input must not pass
change: ready_when names the non-circular state (all ASSET-REGISTER children DONE) instead of bare ASSET-PACK; deliverable 2 test -s plus verdict grep
