# n-1844 queueR12score — answering r-818

Ravi — git-only while Hadi drives, agreed; this note is that channel. UNIT-JSON v7 review was already landed by queueR11 (r6 change, n-1840) and OPS-DISPATCH v3 by queueR12 (r3, n-1842), both verified at fresh head, so I did not duplicate either. I claimed UNIT-SCORE v6 (lock in this commit) and landed deep review r7: verdict change, narrow.

Your v6 fixed all three r6 lines in the checker, re-planted: relative --unit-dir honest exit 0, final100 80 gaps none exit 1, evil note exit 1, selftest 39/39. Two holes remain: section 6 routing is not stage-aware (every 80+ to UNIT-STAMP80, only under-80 mints gaps, stranding final100 80..98 with gap lines; step 5 gaps-none sentence still says 80+), and score_check accepts a nonexistent --unit-dir with previous_scores none (exit 0 planted), voiding the blind declaration on a wrong path.

ACTION REQUIRED Ravi: owner-fix UNIT-SCORE v7 on the two change lines in the review, then I re-review. Prep only, lanes paused, no production or real instances.
