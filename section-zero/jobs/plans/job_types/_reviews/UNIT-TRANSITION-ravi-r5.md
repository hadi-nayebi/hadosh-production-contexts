# UNIT-TRANSITION review r5 — Ravi, 2026-12-15
type: UNIT-TRANSITION v5
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r4 change lines + regression of all three checks. Planted inputs in ~/workspace/scratch/revpile/UNIT-TRANSITION/ with a scratch git repo (prev.json carry_out {cube,lit,red}, next.json carry_in {orb,dim} committed at e6bb88e5), unit files good/mismatch/first_*/last_*; checks run verbatim from the repo root via run.py with placeholders substituted.

## Prior change lines vs v5
r4 neighbour files verified at sha: DONE — each side cmp-verifies `git show <sha>:<file>` against the neighbour file before equality; planted stale prev.json (working copy edited so its carry_out equals the mismatch unit's carry_in) carry_in_matches exit 1, so an invented matching neighbour refuses.
r4 one-sided variant: DONE — has_prev/has_next minted flags; first_good.json (carry_in null + boundary_in first-unit, has_prev false) exit 0, first_nomarker.json exit 1; last_good.json exit 0, last_nomarker.json exit 1.
r4 carry schema or equality-only stated + note gate: DONE — context states equality-only beyond non-empty node/state is sufficient, schema owned by the neighbour producer and bound by sha; hq_note gained the 5-word grep: TEST-2 `result: ok` exit 1, TEST-1 exit 0.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work via jobs.py claim — runnable.
step 2: Read neighbour carry objects at shas, cmp-verify neighbour bytes vs git show, write carry_in/carry_out by equality, one-sided units null plus boundary marker — every branch planted above.
step 3: Seal final commit, remote readback, one-line inbox note — git show FETCH_HEAD cmp named, runnable.

deliverable 1: carry_in_matches bash git show cmp + jq carry_in == prev carry_out, or first-unit branch — planted-fail: good exit 0, mismatch.json exit 1, first_nomarker exit 1, stale prev exit 1, first_good exit 0.
deliverable 2: carry_out_matches bash git show cmp + jq carry_out == next carry_in, or last-unit branch — planted-fail: good exit 0, last_nomarker exit 1, last_good exit 0.
deliverable 3: hq_note container_checks note --keys result + 5-word result grep — planted-fail: TEST-1 exit 0, TEST-2 exit 1.

standards: visual V6 (scene/unit background and look carried) and V2 (real 3D carry objects), structure S3 (unit files pointed from video.json, order source of has_prev/has_next) and S1 — V2/V6/S1/S3 exist in plans/context/STANDARDS.draft.json.
deps: PDF-FINAL100 instances for this unit and each neighbour (ASSIGNMENT row 14) are the producers in ready_when; the neighbour carry is written by the neighbour's own UNIT-TRANSITION (this type), one writer per boundary; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 6 min bucket 10 kill 20; fits.
video-agnostic: clean — no unit numbers; first/last is a minted flag from video.json order.
compartment: unit level, unit.visual carry objects; right for a boundary between two unit files.
information flow: assets+PDF->JSON; carry content flows from the neighbour producer by sha-verified equality, never re-invented.

verdict: accept
All three r4 lines done; regression 3/3 checks exit 0 on good inputs and every planted wrong input exit 1.
