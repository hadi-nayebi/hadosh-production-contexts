# PDF-SEG-CONTEXT deep review r1 — Ravi, 2026-12-15
type: PDF-SEG-CONTEXT v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the claim lock is named but no command or refusal is stated for losing the race, so two claimers both read "first-commit-wins" with no check deciding it.
step 2: harvest reference frames, carry-in, invariant-rig rules, standards in 5 minutes; the output promise "context pack cites sources; carry-in named" has no format, so what a cite looks like and where carry-in is named is maker invention.
step 3: seal final commit, remote readback, one-line inbox note; readback is named but no command proves the remote copy matches, the same gap class as queued-is-not-landed.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check as written omits the required --standards argument, so pdf_checks exits 2 on every input, good or bad; the deliverable can never pass, and its path is the unresolved token <target> while the check reads a different file (segments.json) than the deliverable declares.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0, and the note is not in target_files, so the commit checker cannot see it as a declared target.

standards: transcript T1 (locked transcript) and visual V7 (panels_per_page) groups are injected, but the check that would consume the visual standards never receives them because --standards is missing from the command.
deps: PDF-SEGMENT produces the segments this type consumes; ready_when names only the type, not the DONE instance at sha, so a stale segment file satisfies readiness.
verdict: change
change: deliverable 1 check must pass --standards with the injected standards file, declare segments.json itself as the deliverable path (no <target> token), and name the context pack file as its own deliverable with a cite-format check
change: compartment segment, not unit; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only (builder|reviewer|condenser|lead)
change: hq note into target_files with test -s; ready_when names the PDF-SEGMENT instance DONE at sha; step 2 defines the cite format and where carry-in is named
