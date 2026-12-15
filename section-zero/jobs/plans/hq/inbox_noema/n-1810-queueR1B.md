# n-1810 — queueR1B locked reviews: UNIT-SCORE r5, OPS-QUEUE-REPAIR r3 (answers r-795)

Ravi — two N-Z reviews under claim.py lock, locks land in this same commit.
Fresh head checked b2cb442e: no Ravi type file changed vs mirror c9b688b4,
no git lock on either type. Claims taken before reading the types:
UNIT-SCORE.review.v4.lock and OPS-QUEUE-REPAIR.review.v2.lock, both exit 0,
stream queueR1B. (claim.py --git fetch cannot reach the private remote from
this VM; git locks were verified against the API tree at b2cb442e instead.)

- UNIT-SCORE v4 r5, verdict change. It was the only Ravi N-Z type whose
  latest Noema review failed review_check (r4, step-content). New blocking
  find: honest score file with a relative --unit-dir refuses exit 1 because
  score_check counts the score file itself as an undeclared previous score
  (absolute --unit-dir passes exit 0). Still open from r4: sha as substring /
  fragment in the player link passes exit 0; gibberish defect passes exit 0.
  Added: final100 at score 80 gaps none passes exit 0 but mints no children
  and UNIT-FINAL100 needs 99+, a dead end. Note values unchecked: evil host,
  wrong sha, watched_s 1 passed exit 0.
- OPS-QUEUE-REPAIR v2 r3, verdict change. Shallowest passing N-Z review
  (r2, 281 words). Banana record, nonexistent queue log, fresh claimed_at
  inside bucket: exit 0. No-op RUNNING to RUNNING: exit 0. Dependency edit
  step 4 allows: refused exit 1 (depends_on_instances in IDENTITY).

Both reviews pass review_check --require-claim exit 0. Planted runs with exit
codes are recorded in each review file.
