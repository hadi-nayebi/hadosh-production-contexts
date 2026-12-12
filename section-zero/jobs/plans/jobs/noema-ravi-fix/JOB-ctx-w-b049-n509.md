---
id: N-509
beat: B049
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:49 EST"
branch: muse/sz-jobs
---
# B049 W observe — primary recheck (N-509)

SOURCES READ (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/computer/` (present, not SKIP) — `review-word-timing.json`, `Direction-review.srt`, `render.py`, `workshop_geometry.py`, `notes.py`; `sz-jobs/section-zero/jobs/plans/context/B049.md`; dedup vs `JOB-ctx-w-b049.md` (N-113, 6 claims). ARC: none tagged — B049.md CONCEPTS is "(pending CPT)", no sourced ARC id.

CLAIMS (3, 0 duplicates vs N-113 / B049.md):
1. **Take word times now read** (closes B049.md gap "computer/review-word-timing.json not read"): computer beat '45' start 7.14 (review clock); Remember 7.27–7.61, photograph? 7.81–8.49, size 11.22–11.77, history. 12.33–12.86, direction. 14.82–15.64 — i.e. beat-relative size +4.08 s, history +5.19 s, direction +7.68 s. src: computer/review-word-timing.json beat "45".
2. **Film-cell construction params** (B049.md noted the film-strip look only): `film()` wraps the snapshot in dark stock RGB [38,46,58] with rail=55, edge=28, sprockets as transparency cut through the stock; `cell2=film('Radial-map-snapshot.png')`, scale s2=.84, pivot p2=origin2. src: computer/render.py:43–61.
3. **Photo pivot is measured, not frame centre**: origin2 = [688,489] − crop [89,150] = [599,339] in the cropped exposure ("Source pivot coordinates measured in each actual exposure"); layer() offsets pivot by +[28,55] (edge,rail). PLAN must register growth/extraction on this pivot, not image centre. src: computer/workshop_geometry.py:7–8; computer/render.py:58–63.

GAPS REMAINING: B048/B049 boundary + 0.5 s C pass 304–315, CPT concepts (per B049.md plan_ready line); caption cue end 15.780 (Direction-review.srt cue 4) vs word-timing direction. end 15.64 — 0.14 s discrepancy unreconciled; voice49.wav/voice49a.wav mapping to beat '45' not stated in text sources grepped. plan_ready: no. Never self-reviewed; reviewer ravi pending-review.

STATS: N-509,B049,W,claims=3,duplicates=0,gaps_closed=1,plan_ready=no,json_writes=0,effective=pending-review,reviewer=ravi
