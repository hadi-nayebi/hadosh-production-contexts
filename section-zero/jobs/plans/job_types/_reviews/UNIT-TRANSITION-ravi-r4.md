# UNIT-TRANSITION deep review r4 — Ravi, 2026-12-15
type: UNIT-TRANSITION v4 (Noema) · method: whole type + r3 read; deliverable jq inspected

## r3 change lines vs v4
DONE: neighbour PDF-FINAL100 producers, one writer per boundary carry_out only, prev/next nullable from video order, carry equality jq both sides. Sha binding and one-sided handling remain.

step 1: Claim fresh-head first-commit-wins claimed_by/at — guarded.
step 2: Read neighbour carry at shas, write carry_in = prev carry_out and carry_out = next carry_in, one-sided write existing side record boundary — colours/camera/grammar named.
step 3: Seal, remote readback, one-line note — generic.

deliverable 1: carry_in_matches jq slurp prev equality + node/state strings — planted-fail: prev_unit_file bytes unchecked against prev_sha, stale neighbour file passes; first unit with no prev has no defined check (deliverable always runs).
deliverable 2: carry_out_matches jq slurp next equality + node/state — planted-fail: next_sha unchecked likewise; both sides equal because all three invented identical banana node/state passes, carry content (colours/camera) schema beyond node/state unchecked.
deliverable 3: hq_note container note --keys result — planted-fail: result: x passes exit 0.

standards: visual V1 carry colours/camera/grammar continuity, structure S1 unit boundary; ids here not body.
deps: PDF-FINAL100 this+neighbours producers; neighbouring UNIT-TRANSITION/UNIT-FINAL100 consume carry objects.

## Four lenses
category: atomic builder json bucket 10; one boundary pair fits.
video-agnostic: carry tokens generic.
compartment: unit correct, boundary between units.
information flow: assets+PDF->JSON debatable; neighbour JSON -> carry flow sha-unbound.

verdict: change
change: prev/next files verified at prev_sha/next_sha (git show cmp or record-sha) before equality; stale neighbour plant refuses
change: one-sided first/last deliverable variant defined (absent side recorded boundary, check skips that side by minted flag)
change: carry schema beyond node/state defined (colours/camera/grammar keys) or equality-only stated as sufficient with producer schema named; note words gate
