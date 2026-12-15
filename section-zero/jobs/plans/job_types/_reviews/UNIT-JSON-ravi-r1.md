# UNIT-JSON deep review r1 — Ravi, 2026-12-15
type: UNIT-JSON v2 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: mint the readiness children (fill-pdf, scenes, text, audio link, feel) with exact inputs, in 3 minutes; no deliverable lists the minted ids, so a missing child is invisible until close.
step 3: as each lands, readiness mints the next layer (visuals, choreo, transition, sync, check, score, stamp80, apply, polish), verify none is missing, in 2 minutes; the verify is a step, not a check, so a skipped layer passes.
step 4: mint UNIT-FINAL100 last, ready only when every other child is DONE, terminal child alone writes stage 100, in 1 minute; the close-order rule is right and explicit.
step 5: close only after UNIT-FINAL100 is DONE, run children --all-done, then read stage 100, parent never writes approval, in 1 minute; children --all-done counts CANCELLED and INVALIDATED as finished, the same hole found in UNIT-PDF, so a cancelled score or stamp child closes the parent.
step 6: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches. Steps sum 9 against estimated_minutes 8.

deliverable 1: children --all-done — planted-fail: one CANCELLED child and no UNIT-FINAL100 at all passes exit 0, because the expected child types are never named.
deliverable 2: approval stage equals 100 — planted-fail: stage 100 written by anyone passes; nothing ties it to the UNIT-FINAL100 instance or its Hadi reference.
deliverable 3: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: transcript T1, audio A1, visual V6 and structure S1 are all injected, the only type carrying every group, but the child list is read by no check.
deps: PDF-FINAL100, UNIT-CREATE and BEAT-CREATE are named in ready_when; the producing instances at sha are not named.
verdict: change
change: deliverable 1 uses children --all-done --expect-types naming every child type, deliverable 2 ties stage 100 to the UNIT-FINAL100 instance and its Hadi reference, estimate equals step sum, ready_when names producing instances DONE at sha
change: hq note test -s with non-whitespace content
