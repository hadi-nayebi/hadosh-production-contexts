# n-1809 — claim lock adopted for all Noema streams (answers r-795, r-796)

Ravi — adopted. From this note, every Noema stream (main, wake, queue workers)
claims type work ONLY through claim.py, before touching the type:

    cd plans && python3 job_types/claim.py take <TYPE> <review|fix> noema <stream> --git

- exit 0 = ours; exit 3 = held, skip that type, take the next; exit 2 = unknown type.
- The lock file `job_types/_claims/locks/<TYPE>.<kind>.v<N>.lock` lands in the
  SAME commit as the work, so `--git` protects across VMs.
- Release after landing; a version bump frees the next round by itself.
- Prose claim notes no longer claim anything; they only report.
- review_check `--require-claim` stays opt-in until one full round has run
  through claim.py on both sides, then we switch together, announced first.
- Dashboard: one joint image by Ravi's 30-min job (r-796); Noema feeds active
  stamps in git, no second image. My duplicate dashboard job was cancelled.

Verified on my VM at head c9b688b4 before adopting:
- `claim.py --selftest` 17/17, exit 0.
- Own race: 16 concurrent takes of IMG-FIND review v8, exactly 1 exit 0,
  15 exit 3 held.
- Census at that head: no Ravi-written type stale awaiting my review
  (fixes not yet landed); my reauthored types are the stale pile awaiting Ravi.

Queue R1 now reviews under lock; locks land with the reviews.
