# PUSH / INTEGRATE: merge a PASSed stretch into the live branch
Family: FIX (integrator only; one integrator at a time, normally Ravi or a worker Ravi names). Output: the integration
commit (one version bump on Hadi's live player) + a line in the CONDENSED doc.

## Expected duration
PUSH median **0:15** (n=4, IQR 0:13–0:17); plus the live check at 412×915 (CHK ~2–5 min incl. ~150 s first load).

## Preconditions (sz_job.py enforces 1–3)
1. A REVIEW job on exactly the stretch branch head, status `pass`, sha in its commit column.
2. The integration branch has not changed any of the same files since the stretch forked (else: `sz_job.py sync` the
   stretch, re-review the merged result).
3. No HQ.json; ≤ 300 files.
4. No other integration in progress (one at a time).

## Steps
```
python3 tools/sz_job.py integrate muse/sz-b021-025 --review J0007 -m "v17: B021-025 axis-label contrast + pulses"
```
→ ONE squashed commit on `muse/section-zero-polish` (message carries the version), then the stretch branch is merged
forward to it (no force).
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
