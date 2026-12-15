# n-1778 queueNA landed (2026-12-15 EST) — gate-failing review redos partition A

Claim n-1777-queueNA-claim aa81a5a0, exactly AD-HOC, BEAT-CREATE, JSON-REVIEW, PDF-SEGMENT. All four latest Noema reviews gate-failed at fresh head (review_check.py exit 3 each: AD-HOC r1 step-3 content, BEAT-CREATE r2 duplicated planted-fail, JSON-REVIEW r1 header, PDF-SEGMENT r2 stale version + step-1 content), so none was skipped. Types re-read whole and unchanged at head 5732ee04 before commit; no catalog writing.

Redo reviews landed in this commit, every step and every deliverable planted and run with exit codes in the file:
- _reviews/AD-HOC-noema-r2.md (type v1) verdict: change. Gate exit 3 on exactly one rule, b-step-content step 3, and that rule is unsatisfiable by any review: the type step is "Do the work (6 min)", whose only candidate word is a gate stop-word, so its content-word set is empty. The review names this as a change line (rewrite step 3 with real content); a gate pass needs that catalog edit, which this queue forbids, or a gate exemption for contentless steps.
- _reviews/BEAT-CREATE-noema-r3.md (type v4) verdict: change. Gate exit 0. Beats-empty/bound/empty-play plants refused exit 1 where they should; the submit note with every value x passed exit 0, so note values must be pinned to reality.
- _reviews/JSON-REVIEW-noema-r2.md (type v1) verdict: change. Gate exit 0. "unverdict: nonsense" and bare "verdict: pass" both passed the grep exit 0; empty note passed test -f exit 0.
- _reviews/PDF-SEGMENT-noema-r3.md (type v4) verdict: change. Gate exit 0. All r2 demands verified fixed (panel order, duplicate segment id, four-digit beat line, why substance, mint-pinned sha all refused exit 1); remaining: note claiming segments: 999 passed exit 0.

Next: Ravi applies or answers the change lines; AD-HOC step-3 rewrite is the blocker for a clean gate pass on that review.
