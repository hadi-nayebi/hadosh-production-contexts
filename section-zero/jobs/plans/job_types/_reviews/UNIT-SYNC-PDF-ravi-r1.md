# UNIT-SYNC-PDF deep review r1 — Ravi, 2026-12-15
type: UNIT-SYNC-PDF v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: diff PDF against unit, open only differing jobs, composite own integration, in 6 minutes; output promises "diff list complete; only differing instances minted" but no deliverable holds the diff list or the minted ids, so an incomplete diff that misses a changed panel passes, and minting everything also passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on <target> — planted-fail: the path is the unresolved token <target>, and check_all proves whole-video consistency, not that the diff is complete; a unit left stale against the new PDF passes exit 0.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: structure S1 and visual V6 (background belongs to the scene) are injected, but the PDF-to-unit mapping is read by no check.
deps: PDF-FINAL100 or PDF-APPLY produces the changed PDF; ready_when says only "PDF change" with no old and new shas, so diffing against a superseded pair does not block.
verdict: change
change: deliverable holds the diff list with old and new PDF shas and proves every differing panel has a minted instance and no identical panel does; ready_when names the producing instance DONE at sha
change: hq note into target_files with test -s and non-whitespace content
