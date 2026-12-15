# UNIT-TRANSITION deep review r2 — Ravi, 2026-12-15 (v2)
type: UNIT-TRANSITION v2 (Noema) · method: whole file + r1 read; every deliverable check run verbatim (tokens substituted) in /tmp/r2-1228 on planted root-shape and compartments/3-shape unit files; compartments_core.py C23 carry contract read (unit.visual.carry_in/carry_out, lists of {node,state}).

## r1 findings
- r1 "no deliverable reads either neighbour; invented colours pass": HALF in form, NOT FIXED in fact. Deliverables 1–2 now jq-compare `.carry_in`/`.carry_out` at the file ROOT, but the real carry lives at `unit.visual.carry_in` (compartments_core C23). On real-shaped files both sides read null and a genuine mismatch passes exit 0 (planted below). Invented colours still pass, now with an equality check as camouflage.
- r1 "which neighbour state counts is never said; first/last one-sided": HALF. Ready_when now names PDF-FINAL100 instances for unit and neighbours DONE at shas and states the one-sided rule in prose — but deliverables 1–2 are unconditional and instance_fill always carries prev_unit_file AND next_unit_file, so a first unit must still resolve `<prev_unit_file>` (missing file: jq exit 2, planted) and a last unit likewise. The one-sided rule cannot be executed as written.
- r1 "ready_when names no producing instances at sha": FIXED for PDF-FINAL100; but PDF-FINAL100 produces an approved PDF, not carry values — nothing produces the neighbour carry state this type copies, and both adjacent UNIT-TRANSITION instances write the same boundary (this unit's carry_out, next unit's carry_in) with no owner or order, so the two writers can chase each other.
- r1 "empty note passes test -f, note not in target_files": HALF. test -s + non-whitespace grep now refuse empty/whitespace (exit 1); note still not declared in target_files and a one-character note passes.

## Planted runs (commands + exit codes, /tmp/r2-1228)
- d1 root-shape good (carry_in == prev carry_out): exit 0; root-shape mismatch: exit 1 (correct on the invented shape).
- d1 both sides unwritten (`{}` vs `{}`): exit 0 — null == null, a transition nobody wrote passes.
- d1 real compartments/3 shape, carry_in [{node:a,state:X}] vs prev carry_out [{node:a,state:Y}]: exit 0 — the check reads root nulls and never sees the mismatch C23 exists to refuse.
- d1 first unit, prev file absent: exit 2 (jq cannot open) — one-sided-by-rule is unexecutable; a dummy prev file with null carry_out would pass instead, proving nothing.
- d2 root-shape good: exit 0; both unwritten: exit 0.
- d3 note: empty exit 1, whitespace exit 1, `x` exit 0, wrong-instance note exit 0.
- Equality is also unpinned: the checks read the neighbour files from the working tree, not `git show <sha>:<file>`; instance_fill has no prev_sha/next_sha, so "at named shas" in the output line is unproven and a neighbour edited after mint silently re-targets the check.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; no command proves the claim won, and nothing stops the neighbouring unit's transition instance claiming the same boundary concurrently.
step 2: read neighbour carry objects and write both sides in 4 minutes names colours/camera/grammar, but the real carry schema is a list of {node,state} under unit.visual (C23); the step never names that schema, never says which side is authoritative when PDF and neighbour disagree, and one-sided units "record the boundary" in no named field.
step 3: seal, remote readback, one-line inbox note; readback has no command comparing remote blob to local seal, and no step runs compartments_core C23, the validator that already proves this contract.

deliverable 1: jq root carry_in == prev carry_out — planted-fail: real-shape mismatch X vs Y passes exit 0 (root nulls); both-unwritten passes exit 0; first unit with no prev file exits 2 despite the one-sided rule.
deliverable 2: jq root carry_out == next carry_in — planted-fail: both-unwritten passes exit 0; last unit cannot resolve next_unit_file; equality to a wrong-but-equal neighbour state passes (no PDF-side truth check).
deliverable 3: hq note test -s + non-whitespace grep — planted-fail: one-character note passes exit 0; note naming another instance passes exit 0; note path not in target_files.

standards: structure S1 (carry decision lives in JSON, at unit.visual per the schema) and S3 (unit file shape the checks must address); visual V6 (background belongs to the scene and visuals carry unit to unit — the carry is exactly that continuity decision, and no check reads node/state values against the approved PDFs); standards_groups [structure, visual] is right, the checks read neither group.
deps: PDF-FINAL100 (this unit + neighbours) produces approved PDFs, not carry values; UNIT-FILL-PDF produces the filled scenes the carry must match; the boundary value itself needs one owner — either UNIT-TRANSITION owns carry_out only and the next unit copies it, or UNIT-JSON mints one boundary instance per adjacent pair; compartments_core C23 is the existing proof and should be the deliverable check.
lenses: category — atomic, correct bucket, but two instances per boundary is a category error (one boundary, one writer); video-agnostic — clean of video names, but side_chats [Execute, Reviews] are lane names, TEMPLATE requires roles; compartment — unit is right, checks address root instead of unit.visual, breaking the compartment contract in the proof; information flow — `assets+PDF->JSON` is wrong: inputs are neighbour unit JSONs + approved PDFs, no assets; closest honest label needs the lead decision on FLOWS (JSON+PDF->JSON is not in the list).

verdict: change
change: 1. Point both checks at the real schema and reuse the validator: deliverable = compartments_core check with prev carry (C23) on unit.visual.carry_in/carry_out {node,state} lists, refusing empty/null carry on any side that has a neighbour.
change: 2. One writer per boundary: this type writes carry_out only (carry_in is copied by the next unit's instance from this unit at sha), or UNIT-JSON mints one instance per boundary; state the owner and the order in ready_when.
change: 3. Make one-sided executable: instance_fill prev/next nullable by rule, deliverable for a missing side checks the boundary record field instead of resolving a dummy file; first/last determined from video.json unit order at mint, not worker judgement.
change: 4. Pin neighbours at sha: prev_sha/next_sha in instance_fill, checks read `git show <sha>:<file>` content, and the copied state is also compared to the approved PDF panel state so equal-but-wrong cannot pass.
change: 5. side_chats [builder, reviewer]; note in target_files with instance-id grep; claim/readback commands; info_flow label settled with the leads.
