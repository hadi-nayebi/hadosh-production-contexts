# JSON-CHECK deep review r3 — Ravi, 2026-12-15
type: JSON-CHECK v3 (Noema) · method: whole type + r2 read; deliverable checks run verbatim on planted verdict/note in ~/workspace/scratch/tldr1321-main/

## r2 change lines vs v3
DONE: bound deliverable is a runnable container_checks bound command; empty-play deliverable exists; verdict pass requires both stage strings pass; ready_when names producer DONE-or-SUBMITTED at submitted_sha and non-maker; role reviewer, info_flow review; verdict_file/note in target_files at mint. Binding of verdict to the actual checker outputs is still missing.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — race boundary mechanical, but the maker comparison ready_when promises is not a command in this step.
step 2: validator target_paths EMPTY-PLAY stages contiguous scene ranges — one compressed line naming no bound command, no empty-play command, no order; a worker cannot execute this step as written.
step 3: Seal final commit, remote readback, one-line inbox note — readback command lives in Context, not the step.

deliverable 1: verdict jq submitted_sha + verdict enum + stages — planted-fail: {submitted_sha:abc123, verdict:pass, stages:{bound:pass, empty_play:pass}} with no checker ever run exits 0; stages are self-asserted strings, no bound/empty-play output, findings count, or output hash is recorded.
deliverable 2: bound container_checks --config/--target/--unit-id — missing config/target exit 2 run; planted-fail: bound runs on the current unit_file bytes, nothing ties unit_file to submitted_sha, so checking a later fixed file seals a pass for the submitted sha.
deliverable 3: empty-play container_checks --standards — missing unit exit 1 run; planted-fail: same sha gap as bound, and standards_file is a free token never tied to the video standards at submitted_sha.
deliverable 4: hq_note container note --keys result — planted-fail: note with result: x exits 0, no words gate and no verdict/sha line required, unlike sibling note checks.

standards: structure S1 compartment shape is what bound checks; visual V1 player-safe rendering is what empty-play protects via standards_file; neither S1 nor V1 is cited in the type body, standards are injected context with no named id consumed by a check.
deps: UNIT-JSON / BEAT-VISUAL-ADD producer JSON-write instance DONE-or-SUBMITTED at submitted_sha produces unit_file; container_checks bound/empty-play are the checker producers; downstream JSON consumers trust verdict.stages.

## Four lenses
category: atomic reviewer json/review bucket 10; independent check is the right category, maker comparison must be mechanical.
video-agnostic: no video/unit names; unit_id is a token.
compartment: unit is right for a unit-file check.
information flow: review label right; flow breaks at submitted_sha — verdict binds to a sha string while checks bind to whatever bytes are on disk.

verdict: change
change: bound and empty-play run against the unit_file blob at submitted_sha (git show submitted_sha:path into scratch, or checker takes --sha), so a later file cannot seal the submitted verdict
change: verdict records checker evidence (bound/empty-play exit codes + findings count or output sha) and deliverable 1 refuses pass without it; fake stages pass plant must refuse
change: step 2 written as executable commands in order (claim maker-compare, bound, empty-play, verdict write) and note check gains --words result:3 plus verdict/sha keys
