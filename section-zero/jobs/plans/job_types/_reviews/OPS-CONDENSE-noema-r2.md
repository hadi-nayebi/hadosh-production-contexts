# OPS-CONDENSE v2 deep review r2 — Noema queueP4
type: OPS-CONDENSE v2 (Ravi) whole-file at head 9fde8e08, planted runs real, ops_checks selftest 19/19 exit 0. r1 fixes credited: watermark, board/standards in target_files, minutes re-derived, minted fix instances.
step 1: claim fresh-head commit before work is right and watermark pins the condense window against double coverage
step 2: collect pinned DONE instances and compute minutes versus estimate per type from front matter, re-derived not self-reported into record
step 3: write lessons Applied-by rows in board table and fold rulings into standards file or list owed, both now checked targets
step 4: mint type fixes and REV-GATE-BUILD instances with owner roles and write watermark minutes lesson ruling lines in record
step 5: run ops_checks condense proving minutes rows, Applied-by presence, standards carrying rulings, fix instances minted
step 6: seal final commit stamp readback remote head and one-line lead inbox note closes the job
deliverable 1: condense record planted-fail: duplicate done-ids C-1,C-1 double-count own=14 count=2, lesson L-101 banana banana banana, ruling carried-by: S substring of standards all pass exit 0 run; checker never dedupes done ids, lesson content is word-count only, carried-by is substring not standard id equality
deliverable 2: hq note planted-fail: note containing only instance id plus watermark token passes exit 0 run; whitespace refused in selftest, but note proves no lesson, ruling or minutes summary
standards: structure S1 injected; ruling group correctness still substring-proved only, wrong-group standard with matching substring passes
deps: OPS-CONDENSE watermark producer is prior OPS-CONDENSE DONE, REV-GATE-BUILD minted downstream, ruling source producer unnamed in ready_when
verdict: change
change: dedupe done-ids (refuse duplicates), carried-by must equal a standard id parsed from standards file not substring, lesson line must cite a DONE instance or ruling it came from
