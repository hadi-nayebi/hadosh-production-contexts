---
id: N-195
row: "0052"
beat: B052
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:53 EST"
attempts: 2
report: JOB-ctx-w-b052-n195.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "16:52"
end: "16:53"
branch: muse/sz-jobs
plan_ready: no
---
# B052 W primary redo N-195 (supersedes N-116 done-partial, primary now read)

PRIMARY READ: assets-intake/computer/ (extracted N-188) — notes.py, Direction-section-transcript.txt, review-clock.json, render.py. oned/ checked: covers Beats 1–20 only (oned/README.md), no B052 material — W primary for B052 is computer/, not oned/.

LOAD-BEARING CLAIMS (3, primary-cited, 0 duplicates vs N-116 secondary):
1. BEAT MAPPING + WORDING CHANGE (decision-changing): B052 = computer beat '48', not '52' — review-clock.json ['48', 6.4667s] matches final_script B052 6.47s exactly; computer '52' (6.23s, houseboat/cutter tips, notes.py:20) is a later beat. Cut narration (Direction-section-transcript.txt 0:32): "Their arrows seem to point in different directions. Imagine their shared starting point much farther back." Final_script rewords to "Look at the tips. Keep them where they are, and move the shared starting point farther back." PLAN must time pulses to final wording, not cut audio; voice52.wav (5.40s) is the wrong take for B052.
2. PICTURE (primary): notes.py '48' "Hold the same thirteen tips while the halo recedes"; retreat continues into '49' ("Let the halo finish its retreat") — recede spans B052 into B053, tips fixed. render.py:208,216 halo glow radius 124*(1-0.8*retreat), origin circle 3.6-1.25*retreat — recede is halo-shrink/dim only, confirming D4 invisible-recede defect from primary code, not just beat plan.
3. CONTINUITY (primary): entry from '47' registered speed-photograph pose, gentle orbit settled (notes.py:12); README.md:23 "Start the depth reveal in the registered speed photograph's pose and keep all thirteen shafts" — no camera move / fan held (N-116 claim 4) now primary-confirmed.

GAPS (plan_ready no): pulse onsets for final wording unmeasured (tips/origin); recede duration split B052/B053 unquantified in primary (retreat curve in render.py pose(), not extracted); purpose/on_screen draft; B052 not live (live ends B039).
HADI: none B052-specific in primary read; none invented.
STATS: N-195,B052,W,16:52,16:53,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y
