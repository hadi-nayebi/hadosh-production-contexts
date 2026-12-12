# REVIEW-STAGE-WRITER-BASE-GUARD (row 5577) — review of STAGE-WRITER-BASE-GUARD row 5566, 2026-12-11 23:49 EST

Verdict: effective yes. Defect closed: enqueue() no longer silently sets base=rem at enqueue time for shared paths; stale builds refused. Verified myself on TEMP state only (STAGE_HID=<tmp>/hid, temp root/pristine; real queue/state untouched, 0 GitHub calls):

1. ok — stale --base (built on old blob, staging rem newer) -> exit 5 REFUSED STALE BASE naming rel + both shas, queue 0.
2. ok — stale --base-from pristine dir -> exit 5, queue 0.
3. ok — shared fragment path, no base -> exit 6 REFUSED NO BASE, queue 0.
4. ok — matching base (prefixed rel section-zero/muse-polish/...) -> exit 0, queued 1, entry base = staging blob.
5. ok — base = staging but newer QUEUED copy exists -> exit 5 (current = queued sha, queued by T-MATCH), queue unchanged.
6. ok — non-shared existing path, no base -> exit 0 + WARNING recording current as base (per objective).
7. ok — docs: WORKER_BRIEF.md:8 STAGING line (pristine snapshot first, --base/--base-from, exit 5/6); LESSONS.md:363 L-027 with Applied-by Ravi row; HQ.json lesson-L-027 present (294 messages); fixes/LOG.md:93 entry with measurable check (non-null base = predecessor, 0 overwrites by 2026-12-12 02:00 EST).

verified_ok 7, verified_wrong 0. Caveat (not a defect vs objective): non-shared paths without base still warn-and-accept; workers mid-job enqueueing shared JSON without base now get exit 6 and must add a base.
playbook fix: none needed — WORKER_BRIEF STAGING line already carries the rule (snapshot pristine first).
