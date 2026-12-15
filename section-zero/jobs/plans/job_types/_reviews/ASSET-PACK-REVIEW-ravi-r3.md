# ASSET-PACK-REVIEW deep review r3 — Ravi, 2026-12-15
type: ASSET-PACK-REVIEW v2
method: whole type read; r2 (of v1) compared; checks minted and run on planted inputs in /tmp/revI (run.sh). v2 changes only version 1→2 and the §5 trailer @v2: ready_when "ASSET-PACK", role builder, instance_fill and both deliverable checks unchanged, so every r2 finding is still live. No r2 change line was applied.

step 1: claim fresh-head first-commit-wins before work, but nothing bars the claimer being the maker of the assets or of ASSET-REGISTER rows, so the non-maker rule in do_not_pick_when is prose the claim cannot enforce.
step 2: non-maker byte/hash proof with sample assets open in ~6 min, yet no sample size, no per-row hash recomputation command, and no verdict record shape is defined, so two reviewers produce incomparable evidence.
step 3: seal final commit, remote readback, one-line inbox note — but on a fail verdict there is no redo minting, no HELD state for the pack, and no rule against a second sibling review instance.

deliverable 1: jobs.py check proves diff scope only; planted-fail: a CORRECT pass verdict appended to the registry exits 1 ("key add not allowed", no may_create_paths in instance_fill), while after hand-adding may_create_paths a banana verdict with fake 64-hex hash exits 0 and a no-op unchanged registry exits 0 — a failed or fabricated review submits as success.
deliverable 2: bare test -f on the submit note; planted-fail: a 0-byte note exits 0 (missing exits 1) and a note reading "verdict fail, hashes mismatched" would equally exit 0, so the lead inbox cannot tell pass from fail.

standards: V8 V9 V10 (visual group named; the review enforces none — no measured dims vs V8, no V9 provenance keys, no V10 content check when sampling assets open)
deps: ASSET-PACK is the parent composite and ASSET-REGISTER siblings produce the rows under review, with ASSET-PLAN supplying the rows to cover — but ready_when "ASSET-PACK" read literally depends on the parent finishing, which deadlocks since this review is its terminal child.

Lenses:
- category: atomic terminal review is right, but role builder/default_lane builder is wrong for a receiver review; it must be reviewer lane or lane pickup hands it to a maker.
- video-agnostic: clean; no video names or numbers, and hash proof is fully generic.
- compartment: unit is right — one pack per unit; the verdict record and registry status flips are unit-level state, correctly placed.
- information flow: PDF->assets fits, but the gate is hollow: status approved can be written by ASSET-REGISTER itself and this type need not flip or verify anything, so coverage downstream trusts the maker.

verdict: change
change: apply r2 unchanged — role/default_lane reviewer; non-maker proven in a deliverable (claimed_by not among sibling producer/ASSET-REGISTER claimers), not prose
change: this type is sole writer of registry status registered→approved|rejected with reason; deliverable 1 pack-review check recomputes sha256(path)==asset_sha256 per row, binds unit/pdf_sha/plan_row, verdict pass iff every row approved, else non-zero exit
change: ready_when non-circular: minted by ASSET-PACK parent, every ASSET-REGISTER sibling DONE at sha; inputs plan @plan_sha, registry @sha, final PDF sha
change: on fail, seal with named -R redos per rejected row and pack HELD on them; second review only as redo_of, never sibling; instance_fill may_create_paths + note in target_files, deliverable 2 greps instance_id, verdict, coverage N/N
