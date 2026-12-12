# PUSH / INTEGRATE: move a PASSed muse/sz-next head onto the live branch
Family: FIX (integrator only; one integrator at a time, normally Ravi or a worker Ravi names). Output: the integration
commit (one version bump on Hadi's live player) + a line in the CONDENSED doc.

## Expected duration
PUSH median **0:15** (n=4, IQR 0:13–0:17); plus the live check at 412×915 (CHK ~2–5 min incl. ~150 s first load).

## Preconditions (sz_job.py enforces 1–3)
1. A REVIEW job on exactly the muse/sz-next head being moved, status `pass`, sha in its commit column.
3. No HQ.json; ≤ 300 files.
4. No other integration in progress (one at a time).

## Steps
```
fast-forward muse/section-zero-polish to the reviewed muse/sz-next head after Ravi's phone + ear check (ref PATCH, force=false)
```
→ live = the reviewed staging head (version on the card).
Then: live player https://hadi-nayebi.github.io/section-zero/ (add `?t=B0NN`) at 412×915, screenshots across the changed
beats and one outside them; look at every screenshot. Note: GitHub unauthenticated API limit 60/h per IP; space loads.
Update CONDENSED; `job set <J> --status merged --commit <sha>` for the EXECUTE and REVIEW rows.

## Worked example (real)
v12 efd3d11 (19:52:03–19:52:12, 9 s) via the git data API (blob → tree → commit → ref PATCH force=false), the same calls
`sz_job.py make_commit` uses (`audio-fix/push_guarded.py` asserted the head before pushing).

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "PUSH-INTEGRATE: ..." --deliverable <Drive link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: integrates stretch branches (retired) → sz-next → live
- 2026-12-12 SWEEP-0135-B: removed: precondition on stretch branch head → sz-next head
- 2026-12-12 SWEEP-0135-B: removed: stretch-fork sync precondition → deleted
- 2026-12-12 SWEEP-0135-B: removed: integrate a stretch branch → fast-forward from sz-next
- 2026-12-12 SWEEP-0135-B: removed: squash + merge stretch branch forward → deleted
