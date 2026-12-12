---
id: N-555
beat: B062
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:57 EST"
branch: muse/sz-jobs
---
# B062 W primary recheck N-555

Primary read (text/grep only, no project code run): `assets-intake/computer/` purpose_return.py, concept_map.py, shot_clock.py, notes.py, Direction-review.ass; `sz-jobs/section-zero/jobs/plans/context/B062.md`. Dedup vs JOB-ctx-w-b062-n205 (mapping/wording, dashed-step intent, mean-of-14 formula): none repeated below. ARC: B062.md hadi_direction entries are general, no B062-specific ARC step sourced — not tagged.

CLAIMS (3, 0 duplicates):
1. POSE-CLOCK QUANTIFIED (closes N-205 gap "pose-clock conversion unquantified"): shot_clock.py:15 poses '55':85.8→'56':94.6 (8.8 pose-s); purpose_return.py u=t-68.8, so B062 spans u 17.0–25.8. Step draw diff=ease(u,17.95,20.45) (:170) = starts 0.95 pose-s into beat, 2.5 pose-s draw; transfer=ease(u,25.8,34.75) (:172) starts exactly at B063 pose boundary — no parallel copy inside B062.
2. NOT A STATIC LOCAL POSE: wide=ease(u,16.9,34.75) and retreat=ease(u,16.65,23.5) (purpose_return.py:52-54) both start just before B062 and run through the step draw — camera retreat/open-out is concurrent with reading the step, qualifying notes.py '55' "see both endpoints in the local pose before beginning the larger turn". PLAN must not stage B062 as a frozen hold then turn; only the transfer waits for B063.
3. LABEL + DASH SPEC: houseboat and boatness labels both fade ease(u,17.12,17.65) (:129,:168), i.e. before the step starts drawing at 17.95; houseboat label exits u 26.2–27.2 (inside B063), boatness persists to u 34.8–36.5. Dashed step via concept_map.py:20-30 difference(solid=0): gap 5.5, pitch min(14,max(4,(len-head)/3)), head min(12,len*.27), ink (235,245,244), dash width 3 / head width 5 — endpoint labels precede, not follow, the draw.

GAPS: placed Ravi-take onsets unmeasured (N-205 stands); avg-tip recompute vs primary targets not done; caption wording is cut-only (Direction-review.ass:43-45); plan_ready no. Reviewer ravi, pending-review; never self-reviewed.
STATS: N-555,B062,W,17:56,17:57,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y
