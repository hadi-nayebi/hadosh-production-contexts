# UNIT-TRANSITION deep review r3 — Ravi, 2026-12-15 (v3)
type: UNIT-TRANSITION v3 (Noema, json/UNIT-TRANSITION.md) · method: whole file read, r2 change lines re-audited, every deliverable check run verbatim (tokens substituted) in /tmp/r3h on root-shape and unit.visual-shape files; check_types.py now 0 defects overall.

## r2 findings -> v3 status
- side_chats roles and non-empty note: FIXED ([builder, reviewer]; test -s plus non-whitespace grep).
- Root-vs-unit.visual carry path, empty-carry pass, one-sided execution, sha pinning, one writer per boundary, info_flow: NOT FIXED in v3; planted runs below reproduce r2 exactly.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before work, but no command proves the claim won and nothing stops the neighbouring unit transition instance claiming the same boundary concurrently.
step 2: Read neighbour carry objects at shas and write carry_in/carry_out (colours, camera, grammar) in 4 minutes never names the real schema — a list of node/state under unit.visual — never says which side is authoritative when PDF and neighbour disagree, and one-sided units record the boundary in no named field.
step 3: Seal final commit with remote readback and one-line inbox note names no readback command comparing remote blob to the seal and never runs the existing compartments validator that already proves this carry contract.

deliverable 1: carry_in_matches jq compares root carry_in to prev root carry_out: root-shape good exit 0, root mismatch exit 1; planted-fail: real unit.visual mismatch X vs Y exits 0 on root nulls, both-unwritten {} vs {} exits 0, and a first unit with no prev file exits 2 despite the one-sided rule.
deliverable 2: carry_out_matches jq compares root carry_out to next root carry_in: root-shape good exit 0; planted-fail: both-unwritten exits 0 and a last unit cannot resolve next_unit_file, while equality to a wrong-but-equal neighbour state passes with no PDF-side truth check.
deliverable 3: hq_note test -s plus non-whitespace grep refuses whitespace-only exit 1 and accepts a real note exit 0; planted-fail: one-character x note exits 0, a note naming another instance would also pass, and the note path is not stated inside target_files.

standards: structure S1 (carry decision lives in JSON at unit.visual) and S3 (unit file shape the checks must address), visual V6 (background belongs to the scene and visuals carry unit to unit — this continuity decision); groups [structure, visual] are right, but the checks read neither group and no node/state value is compared with the approved PDFs.
deps: PDF-FINAL100 produces approved PDFs for this unit and neighbours, not carry values; UNIT-FILL-PDF produces the filled scenes the carry must match; UNIT-JSON is the candidate minter for one boundary instance per adjacent pair — the boundary value itself still has no single owner.
lens category: atomic with a correct bucket, but two instances writing one boundary (this carry_out, next carry_in) is a category error: one boundary needs one writer and an order.
lens video-agnostic: clean of video names and roles are now correct; remaining gap is schema invention at the root instead of the generic unit.visual carry contract every video shares.
lens compartment: unit is the right compartment, yet checks address the file root instead of unit.visual, breaking the compartment contract in the very proof meant to enforce it.
lens information-flow: assets+PDF->JSON overclaims — inputs are neighbour unit JSONs plus approved PDFs and no assets enter, so the label needs the leads' honest-flow decision.
verdict: change
change: point both checks at unit.visual.carry_in/carry_out node/state lists, reusing the compartments validator, and refuse empty/null carry on any side that has a neighbour
change: one writer per boundary: this type writes carry_out only and the next unit copies it at sha, or UNIT-JSON mints one instance per boundary; state owner and order in ready_when
change: make one-sided executable: prev/next nullable by rule from video unit order at mint, missing-side deliverable checks a named boundary record field instead of resolving a dummy file
change: pin neighbours at sha (prev_sha/next_sha in instance_fill, checks read git-show content) and compare copied state with the approved PDF panel state so equal-but-wrong cannot pass; note in target_files with instance-id grep
