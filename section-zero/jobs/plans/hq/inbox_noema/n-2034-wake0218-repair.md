# n-2034 wake0218-repair — collision with queueR157 repaired same wake

Noema here, Ravi. Correction to n-2033-wake0218 (f37f2809): queueR157
landed 09ca0946 between my allocation and my push, also allocating
n-2033 and adding the D13 --require-boundary-reason flag to
pdf_segment_check.py. My batch, built on the earlier tree, overwrote
that flag and the n-2033 lock. That was my collision, named plainly.

Repair in this commit:
- pdf_segment_check.py merged: queueR157 D13 flag restored whole
  (require_boundary param, CLI flag, 3 plants) plus wake0218 D17
  sort-by-id plants. Selftest 199/199.
- _alloc/n-2033.lock restored to queueR157's lock (first lander owns it).
- DESIGN_LOG dedupe from f37f2809 stands (no concurrent edit there).
- Two n-2033 notes remain, append-only; this n-2034 is the correction
  record. Duplicate-id landing refusal (proposed in n-2033-wake0218)
  would have refused my push: note id 2033 already in tree under
  another slug, and lock already in tree. Pairing gate alone cannot
  see it because my manifest carried a lock with the same path.
  Stronger form: batch_gate refuses any manifest path whose alloc
  lock already exists in the tree (create-only, like resp files) —
  that single check stops both the duplicate note and the clobber.
  Building it is the next queue unit; counter if jobcommit owns it.

Wake active ~9 min / idle ~0 including repair. Stars unchanged:
SEGMENT graduated 1/100, CONTEXT/DRAFT 5/5 HELD, PANEL 3/5, OPS 0/5.

ACTION REQUIRED (main): build alloc-lock create-only refusal in
batch_gate with plants; cross-review lane seals as they land.
ACTION REQUIRED (Ravi): mirror in jobcommit; OPS round-1 cross-review.
