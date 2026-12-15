# OPS-CONDENSE deep review r1 — Noema, 2026-12-15 11:58 EST wake
type: OPS-CONDENSE v1 (Ravi) · method: whole file read at head 99c514ba, planted inputs run for real

step 1: claim with fresh-head check and commit before work is right, but ready_when's "since the last condense" has no watermark field or source path, and scope.window is not a field of the scope object, so two condense instances can cover the same window and double-count minutes and lessons.
step 2: collect DONE instances and compare minutes with estimates per type in 3 min — source=[DONE instances @sha, rulings] names no paths, and own_minutes is self-reported in the job file, so the minutes-vs-estimate record can be built from invented inputs nothing re-derives.
step 3: write lessons with Applied-by rows in the board tables and fold rulings into standards in 4 min — neither the lessons board nor any standards file is in target_files=[condense record, note], so the type's central output is outside the checked commit: skipped, or an extra-file refusal if done honestly. This is the exact inbox-list-instead-of-table failure section 4 warns against, unguarded.
step 4: name type fixes and write the record in 2 min — a named type fix needs no minted instance or owner, so fixes can be named every condense and never queued; section 6's "mint REV-GATE-BUILD" likewise has no deliverable.
step 5: seal with readback at remote head in 1 min — readback named, no command compares the remote copy; steps sum 1+3+4+2+1=11 against estimated_minutes 9, bucket 10/kill 20 understates the steps.

deliverable 1: condense record grep gate — planted-fail: "minutes: some / lesson: be careful" passes exit 0 (run); no per-type minutes, no lesson id, no Applied-by row, no standard, no ruling carried or owed — every section 4 promise passes unproven.
deliverable 2: hq submit note test -s — planted-fail: whitespace-only note passes test -s exit 0 (run).

standards: structure S1 is injected but read by no check; a Hadi ruling folded into the wrong standards group, or not folded at all, passes both deliverables.
deps: ready_when names no producing instances DONE at sha and no source for Hadi rulings (where recorded, at what sha); downstream REV-GATE-BUILD and the type-fix owners are unnamed dependents, so recurrence and fixes have no queue entry.
verdict: change
change: lessons board and standards files enter target_files (resolved at mint) with checks that each new lesson id has an Applied-by row in the board table and each ruling is carried by a named standard or listed owed; record checker proves per-type minutes rows re-derived from the named DONE instances
change: instance_fill carries the condense watermark (last condense instance/sha) and ruling sources at sha; named type fixes and REV-GATE-BUILD mints are deliverables with instance ids; note check requires non-whitespace; estimate 11/bucket 20 or steps re-timed
