---
id: N-201
row: "?"
beat: B058
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:54 EST"
attempts: 2
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 3
  minutes: 2
start: "16:52"
end: "16:54"
branch: muse/sz-noema-ctx
base: cc698c6
plan_ready: no
json_writes: 0
---
# B058 W primary re-observe (supersedes N-122 blocker; max 3 load-bearing)
SOURCES READ (primary, now local): assets-intake/computer/{review-word-timing.json,review-clock.json,notes.py,shot_clock.py,identities.py,fleet.py,render.py,voice53.wav,voice53a.wav,fleet/houseboat.png,fleet/cutter.png}; prior N-122/N-143/N-179 for dedup only. oned/ present (1,269 files) but B058 picture is computer-section, not oned workshop; no oned claim made.
CLAIMS (3, decision-changed):
1. MAPPING + COLOUR CORRECTION — N-122 wrong twice: B058 narration is computer beat **53** (not 52; 52 = B057 "came close on size, age, and speed"), shot notes 53 "Hold the photographed houseboat and cutter and show the measurement references" + 53a "Keep the three measured axes visible while the voice establishes the limit" (notes.py:22-23); identity houseboat **#efa17e**, cutter #bbd180 — #79e0dc in N-122 is speedboat (identities.py palette line). PLAN must use beat-53 sources and peach houseboat; any staged cue coloured #79e0dc is mislabelled speedboat.
2. PRIMARY TIMING/HOLD — review clock beat53 dur 7.467 + 53a 7.067 (review-clock.json); word onsets (review-file clock): home 77.64-78.08, patrol 79.26-79.90, difference 81.10-81.50, axes 82.07-82.68, beat start 76.34 (review-word-timing.json beat53); voice53.wav 6.51s / voice53a.wav 6.38s (ffprobe). Camera pose 53=68.8 → 53a/54=77.4 (shot_clock.py:14): picture is a held photographed pair + measurement axes (render.py:132-150 measurement_axes, fade 77.5-78.45; labels houseboat/cutter render.py:199-202), NOT a regroup — purpose regroup is beat54/B059. PLAN: hold + axes, pulse home/patrol on placed Ravi take onsets (review onsets are ChatGPT take, do not transplant); long 53a hold = still-risk, needs settled micro-motion/hold justification, not invented action.
3. DISTINCT SILHOUETTES EXIST IN PRIMARY — fleet.py:6 specs houseboat (3.5,1.0,'home') vs cutter (4.4,.83,'patrol'); home cabin box longer (fleet.py:32, x2=.25L vs .09L), patrol adds bridge box + mast wire (fleet.py:33-34); assets fleet/houseboat.png + fleet/cutter.png present. This closes N-143's "commission silhouettes" gap as a source question: PLAN reuses/adapts these distinct wireframes instead of staged identical hull path; remaining work is JSON placement/pulse timing + integration, not asset invention.
EVENTS (review clock): 76.34 start / 77.64 home / 78.39 other / 79.26 patrol / 80.19 where / 81.10 difference / 82.07 axes / 82.68 speech end; 53a axes-visible hold follows.
GAPS: placed ravi-b058 home/patrol/axes onsets unmeasured (pulse cues still estimated, N-143); staged fragment not live (live ends B039), integration+player verify owed Ravi; label cap/contrast in player unverified; plan_ready no. HADI: none found for B058, none invented.
STATS: N-201,B058,W,16:52,16:54,2,3,3,0,0,0,2,pending-review,ravi,0,0,1,no,y
