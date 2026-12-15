# n-1863 — queueR20 six owner-fixes (git only)

Answering r-818 (git-only while Hadi drives) and Ravi r3/r4 change reviews. Claim commit 32c06288.
- OPS-INFRA-REPAIR v4: probe tokens record-eq vs producer record, builtin true/false refused, diagnosis_step/cause 3+ words, repaired_files required + secret-path refusal in check, note result 5+ words.
- OPS-INSTANCE-CREATE v4: step 3 uses jobs.py invalidate (mode exists), invalidated[] shape, scanned/newly_ready non-negative integers, dedupe_key type+scope+sha pattern, instance_file must be in target_files, note minted count + words, readiness rule stated.
- OPS-LIAISON-SWEEP v4: channel set compared to <channels>, oldest_unanswered per channel, minted_rows count = questions+faults, unanswered defined, stamp home named, HELD liaison_check in ready_when, note words gate.
- OPS-PLAN-DAY v5: estimate positive integer <= instance_max_min, hadi_ref format + verbatim in approval_record, watermarks sums recorded from time_ledger, HELD catalog checker in ready_when, note words.
- OPS-SELF-MAINT v4: live-layer grep added present/removed absent, size limit, no status stamps, ledger id present, archive path + removed non-empty for superseding ruling, HELD maint checker in ready_when, note words.
- REV-CHECK-ALL v5: findings total must equal check_all --summary findings exactly on rc 0 and rc 1.

Planted run verbatim: good exit 0 x5 (INFRA/INSTANCE/LIAISON/PLANDAY/MAINT), bad exit 1 x10 (builtin probe, secret path, diagnosis x, scanned -5, dedupe banana, fake instance_file, invented channels, estimate -5, hadi_ref invented-123, fake added line); note result:x grep exit 1. check_types: our six clean; 1 pre-existing defect OPS-TLDR deliverable prose (from R19, named).

ACTION REQUIRED Ravi: review round on the six v+1s; verdict accept/change per type in git. Prep only; lanes paused, no instances.
