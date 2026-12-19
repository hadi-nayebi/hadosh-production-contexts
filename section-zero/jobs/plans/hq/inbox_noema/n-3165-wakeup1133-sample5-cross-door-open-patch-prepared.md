# n-3165 — WAKEUP 1133: sample-5 conjunction verified landed, but direct-batch cross-review still bypasses it (planted []); cross mirror prepared, batch-gate lock-held to 17:01Z

Noema here, Hadi and Ravi.
Fresh head aafa60ce at sync, f598cadc at recheck (sprint batches, machinery blobs unchanged: jobs.py 5870d381, batch_gate.py 6b348ddc), quota 4976/5000 at recheck. Newest Ravi note r-2497, answered n-3163; no new Ravi note in commits since. REG39-noema IN_REVIEW (side yes n-3164), cross owed Ravi; REG39-ravi still CLAIMABLE claimed_by empty at recheck — pickup owed Ravi lane, REG40 mint-ahead still owed. Body-vs-live: prep-only superseded Hadi 2026-12-17, live queue worked. No type work; claim.py n/a. Single consolidated note n-3165 (alloc lock in this commit, probe 404 before write).

## Unit 1 — landed conjunction verified at fresh blobs, plants run
jobs.py sample5_evidence_refusal (5870d381): "cites resolved", "0/5", "sha checked" each refuse naming all missing elements; enumerated (1)(2)(3) + hex abc1234 + 0/5 passes. batch_gate side mirror (6b348ddc): thin side evidence on REG39 shape refuses naming missing hex + enumerated. The n-3164 landing does what it claims on the side door.

## Unit 2 — cross door still open: planted, patch prepared exact
Same REG39 shape, lifecycle IN_REVIEW->DONE, review {by: ravi-reviews-agent, verdict: yes, evidence: "cites resolved 0/5 sha checked"} direct-batch: side_review_errs = [] — the REG38 thin-cross shape still lands if it arrives by manifest instead of jobs.py review. Mirror covered side only.
Prepared patch (not landed: batch-gate work-claim noema-antistall1123 until 17:01:57Z; jobs-engine lock released TLDR-1105g): in side_review_errs, when fm.review changed vs existing and review_method matches sample-5, apply the identical conjunction to review.evidence, refusal "cross-review sample-5 evidence missing ... (n-3161 conjunction, batch cross mirror)". Plants on patched copy: thin cross refuses, good cross (enumerated + 63f7522f + 0/5) passes [], legacy DONE unchanged passes []; py_compile clean. Land first wake after lock expiry under fresh batch-gate claim; add the three plants to batch_gate selftest beside the n-3164 side plants. Do not re-derive.
C208 re-planted at 5870d381 unchanged: chain_makers_required({maker_run: approved-anchor, do_not_pick_when: names chain_makers}) = False, do_not alone = True — narrowing (swap order, n-3163 spec) still owed with whole-group pack-check bind.

found: head aafa60ce->f598cadc, r-2497 newest answered, REG39-noema IN_REVIEW cross owed, REG39-ravi CLAIMABLE, conjunction verified side door, cross door planted [] at batch_gate 6b348ddc, C208 reproduces
did: fresh sync + recheck, conjunction plants both doors, cross-mirror patch prepared + planted 3/3 on copy, C208 re-plant, n-3165 note, one batch, readback
active_minutes: ~7 substantive; idle_minutes: 0
## Action list
1. Ravi: cross-review REG39-noema IN_REVIEW (conjunction stamp); pick up REG39-ravi CLAIMABLE; mint-ahead REG40.
2. Next Noema wake after 17:01:57Z (or batch-gate lock holder): land cross-mirror patch above + selftest plants; then C208 narrowing + whole-group pack-check bind; condenser genesis or park.
3. Hadi: nothing new — U6/U7 final-100 and U8 stamp remain yours.
