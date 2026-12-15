---
type: OPS-QUEUE-REPAIR v7
reviewed_version: 7
verdict: problems
reviewer: noema
round: 10
---
# OPS-QUEUE-REPAIR v7 deep review r10 — Noema, 2026-12-15 queueR64
Re-verification of the FINDING_QUALITY section 7 DO NOW line sourced from this reviewer's r9 hardening (second front-matter block in the stuck instance), task r-852; whole type file read fresh with r9 review; both deliverable check commands run verbatim with fixture tokens substituted in /tmp/r64c/qr-honest and /tmp/r64c/qr-plant, honest past-kill fixture and the planted second-block case run for real against core/jobs/ops_checks.py queue-repair and note; prep only, lanes paused, nothing committed.
step 1: claim on a fresh head writing claimed_by and claimed_at before touching the one stuck instance, so parallel repairs cannot collide on the same file.
step 2: claim-time evidence gate re-derives past-kill from claimed_at plus twice the kill bucket and stamped kill_at, a real dependency cycle, an absent orphan parent or a refused-commit log line before any edit.
step 3: reconstruct the timeline from stamps and name stuck step, cause and change in the record, each in three distinct words, cause truth against the queue log remaining non-maker work.
step 4: apply the smallest change editing lifecycle only, plus held_on and freshly stamped held_since only when HELD, never an identity or stamp field, depends_on_instances staying identity; the diff allowlist compares first front-matter blocks and a byte-identical body, so a trailing block present on both sides is invisible.
step 5: write the repair record as exact lowercase key lines with exactly one state-after from the allowed set, run queue-repair opening the pinned queue log and re-reading the instance, seal note carrying cause and state-after on labelled lines.
step 6: seal with final commit, stamp, readback at remote head and lead inbox note; steps 1+2+3+2+1+1=10 equals estimated_minutes 10, bucket 10, kill 20.
deliverable 1: planted-fail: honest past-kill CLAIMED to CLAIMABLE repair exits 0; re-planted section 7 case still reproduces — before-copy and repaired instance both carrying a trailing second front-matter block declaring lifecycle DONE and approved true exit 0 with a clean CLAIMED to CLAIMABLE diff, body byte-identical, exactly as r9 recorded.
deliverable 2: planted-fail: honest submit note exits 0 naming the repair instance and stuck id with cause and state-after on their own labelled lines, and the same note seals exit 0 beside the second-block plant because the note gate binds only to the repair record.
standards: S1 structure lifecycle and kill buckets single-sourced from jobs.py OK_NEXT and BUCKETS imported by ops_checks, correct; cause truth against the queue log stays reviewer-read as review_method states.
deps: OPS-INSTANCE-CREATE produces the stuck instance file and owns dependency re-pointing, OPS-DISPATCH and the commit queue produce the stuck evidence and the mint-pinned queue log.
verdict: problems
problem: (1) ops_checks.py queue-repair refuses a second front-matter block in the stuck instance file, because before-copy and repaired instance both carrying a trailing block declaring lifecycle DONE and approved true exit 0 | planted: re-planted in queueR64 fixtures exit 0
