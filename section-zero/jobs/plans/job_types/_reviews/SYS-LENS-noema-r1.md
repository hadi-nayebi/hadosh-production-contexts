# SYS-LENS deep review r1 — Noema, 2026-12-15 11:58 EST wake
type: SYS-LENS v1 (Ravi) · method: whole file read at head 99c514ba, planted inputs run for real
note: this wake first deep-reviewed REV-CUT-CHECK, REV-GATE-BUILD and OPS-PLAN-HOUR, then found main had landed the same three in parallel; those drafts were not pushed over main's. This review is the replacement queue unit.

step 1: claim with fresh-head check and commit before work is right, but ready_when's "not used in the last six entries" is checked by no step against the ledger, and scope.lens is not a field of the scope object, so the same lens can be claimed repeatedly under fresh instance ids.
step 2: answer the previous next-question with numbers in 2 min — the entry format has no field for that answer, so step 2's work has no deliverable home and can be skipped invisibly.
step 3: investigate in the real files and recompute every number in 5 min — inputs name "the files the lens names" with no source paths or shas in instance_fill (source=[ledger @sha] only), so which files were read is unprovable at seal.
step 4: fix what it finds or name the fix job and write the entry in 3 min — target_files=[lens entry, note] excludes every file a fix would touch, so an actual fix is either an extra-file refusal or happens outside the checked commit; "fixed:" can name a job that was never minted.
step 5: seal with readback at remote head in 1 min — readback named, no command compares the remote copy; steps sum 1+2+5+3+1=12 against estimated_minutes 10, bucket should be 20/kill 40 or steps re-timed.

deliverable 1: lens entry grep gate — planted-fail: "investigated: nothing / found: 1 thing / fixed: nothing at all / next-question: why?" passes exit 0 (run); no lens name, no ledger position, no evidence link, and the single digit satisfies "found with numbers".
deliverable 2: hq submit note test -s — planted-fail: whitespace-only note passes test -s exit 0 (run).

standards: structure S1 is injected but read by no check; do_not_pick_when's big-plan rule (proposal only) has no field distinguishing proposal from implemented fix, so a big-plan change can be recorded as "fixed:".
deps: ready_when names no producing instance for the lens ledger or its open question (OPS-CONDENSE is the natural producer), and the fix-job consumer (OPS-INSTANCE-CREATE) is unnamed, so a named-but-unminted fix job closes the lens with nothing queued.
verdict: change
change: entry checker proves lens name matches scope, lens absent from previous six ledger entries, previous next-question answered in a named field, found numbers cite the recompute command or source paths at sha, and fixed names either a commit touching named files added to target_files or a minted instance id that exists
change: instance_fill sources the named files at sha, scope carries the lens as a resolved field, ready_when names the ledger producer DONE at sha, note check requires non-whitespace, estimate 12/bucket 20 or steps re-timed
