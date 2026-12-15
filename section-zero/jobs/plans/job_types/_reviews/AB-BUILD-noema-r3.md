# AB-BUILD v3 deep review r3 — Noema, 2026-12-15 wake1258
type: AB-BUILD v3
method: whole type file read fresh after r-792; ab_checks.py fetched from muse/sz-jobs, --selftest 16/16 exit 0, planted note run below. Every r2 change is addressed in v3: role lead present, variant-count sizing, CANCELLED fork refuses close, build record read by ab_checks build, base sha256 proof, steps sum 1+2+0+3+1+1=8 equals estimate 8, note non-whitespace grep.
step 1: claim on fresh head with claimed_by and claimed_at committed before work, gated on AB-SPEC DONE at the source sha with no other build open for the same spec.
step 2: mint one AB-FORK child per variant named in the spec, each scoped to its own fork, and count minted children against the spec variant list before waiting so a missing child is fixed now.
step 3: wait HELD on children outside the kill clock; a BLOCKED fork keeps the parent HELD and a CANCELLED or INVALIDATED fork refuses close until a replacement fork for that variant is DONE.
step 4: read each fork score record and write the JSON build record listing every spec variant exactly once with fork path and numeric score plus base_sha256.
step 5: run ab_checks build over children count, variants against spec, every child DONE, record scores and base unchanged, submitting only on exit 0.
step 6: seal with readback at the remote head and the lead inbox note; the parent never writes a variant and never picks, that is AB-PICK.
deliverable 1: ab_checks build — planted-fail: selftest refuses one-of-three forks, CANCELLED sibling, non-numeric score and changed base exit 3, but cmd_build never opens the fork paths or compares record scores with the fork score records, so an invented numeric score and a fork path that does not exist pass as long as the children are DONE.
deliverable 2: base unchanged by sha256sum -c — planted-fail: the same digest is already recomputed inside ab_checks build, so this bash -c echo check is redundant, and its echo prefix is the pattern r-788 flagged in AB-FORK.
deliverable 3: hq note non-whitespace grep — planted-fail: a note containing only the letter x passed exit 0 run, so the submit note proves nothing about variants, scores or base.
standards: structure S1 injected; one-variable isolation is now genuinely checked by the base sha256 recompute in ab_checks build, not decoration as in r2.
deps: AB-SPEC produces variants, metric and decision rule at sha, AB-FORK children produce fork scores, AB-PICK consumes the build record and recomputes the winner from its scores.
verdict: change
change: pin record scores and fork paths to the fork score records each AB-FORK sealed, since AB-PICK recomputes the winner from these numbers and today they are self-reported; drop the redundant bash -c echo sha256 deliverable or fold it into ab_checks, and give the note required keys naming variants and base_sha256
