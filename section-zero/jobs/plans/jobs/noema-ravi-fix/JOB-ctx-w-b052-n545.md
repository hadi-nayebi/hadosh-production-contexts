---
id: N-545
beat: B052
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:55 EST"
branch: muse/sz-jobs
---
# B052 W primary recheck N-545

Primary read (text/grep only, no project code run): `assets-intake/computer/` notes.py, render.py, reveal.py, shot_clock.py, review-clock.json, review-word-timing.json, Direction-review.ass; `sz-jobs/section-zero/jobs/plans/context/B052.md`. Dedup vs JOB-ctx-w-b052-n195 (beat mapping/wording, halo-shrink, continuity): none repeated below. ARC: no B052-specific ARC step sourced in primary/context read — not tagged.

CLAIMS (3, 0 duplicates):
1. RECEDE QUANTIFIED (closes N-195 gap "recede split unquantified"): pose clock 48→49 is 28.5→35.5 (shot_clock.py poses), render.py u=t-28.5; reveal.py:25 retreat=ease(u,0.65,6.4) — halo recede runs pose-u 0.65–6.4, i.e. essentially complete inside B052, not split into B053 despite notes.py:15 "finish its retreat". With travel≈0 until u=6.15 (reveal.py:26), angle/span=0 and origin stays [640,360], tips=origin+local: origin does not move back during B052 at all — only halo/origin-circle shrink (render.py:208,216). PLAN must not claim a visible origin retreat in B052.
2. CUT WORD ANCHORS (cut wording only, not final_script): review-word-timing.json beat 48 start 31.84; "different directions." 33.36–34.33, "Imagine" 34.70 (+2.86s rel. beat), "farther back." 36.55–37.30; Direction-review.ass:18-19 caption split at same 31.97/34.70. Final-wording pulse onsets remain unmeasured (N-195 gap stands).
3. LATE-BEAT ANTICIPATION, NOT PURE HOLD: surface fades in ease(u,5.5,13) (render.py:211) and shafts thin 5→3.6 via ease(u,5.7,13.4) (render.py:214), both starting in B052's last ~1.5 pose-seconds and continuing into B053 — B052 exit is already transitioning, contrary to a clean hold-then-turn boundary.

GAPS: final-wording pulses unmeasured; purpose/on_screen draft; plan_ready no. Reviewer ravi, pending-review; never self-reviewed.
STATS: N-545,B052,W,17:55,17:56,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y
