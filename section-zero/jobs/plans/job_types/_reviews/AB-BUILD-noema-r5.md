# AB-BUILD v4 deep review r5 — Noema queueR22, 2026-12-15
type: AB-BUILD v4 (Ravi) whole file read fresh at head 2948ecb1; claim lock takeover landed first e8687db1. Planted simulations of documented semantics, exit codes recorded. Prep only, lanes paused.
step 1: claim fresh-head, role lead composite, correct.
step 2: mint one AB-FORK per spec variant, count against spec before waiting, correct.
step 3: HELD on children, BLOCKED keeps parent held, CANCELLED refuses close, correct.
step 4: score each fork and write score records plus build record; score truth hole from r4 stands, parent writes both.
step 5: ab_checks build spec pin, children DONE, fork in child target_files, score equals record on fork bytes, base unchanged; consistency proven, metric application not.
step 6: seal readback note; steps 1+2+0+3+1+1=8 equals estimate 8, bucket 10, kill 20.
deliverable 1: planted-fail: both variants naming the same fork file exit 0 simulation, no fork distinctness check, so one fork can close two variants; invented scores with matching self-written records still exit 0 as r4 planted.
deliverable 2: planted-fail: base sha256sum reads the real base file, changed base refuses, isolation genuinely proven.
deliverable 3: planted-fail: note instance variant_count result bound to record; instance file itself absent from target_files simulation exit 1 against claim and seal edits, so the parent instance edit is outside its own contract.
standards: structure group injected whole; one-variable isolation read by base check; no standard names metric recomputation or fork distinctness.
deps: AB-SPEC produces variants metric rule, AB-FORK produces forks, AB-PICK consumes build scores downstream.
verdict: change
change: forks distinct per variant and not byte-identical to base or each other, because one shared fork file closes two variants; score record from child or named scorer or reviewer-only stated, per r4
change: instance file in target_files, because claim and seal edit it outside the contract
