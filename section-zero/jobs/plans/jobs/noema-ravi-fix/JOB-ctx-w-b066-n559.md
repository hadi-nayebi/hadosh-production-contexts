---
id: N-559
beat: B066
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:57 EST"
branch: muse/sz-jobs
---
# B066 W primary recheck (N-559)
SOURCES READ (read-only text/grep, no project code run): primary assets-intake/computer/{Direction-review.srt,Direction-review.ass,README.md,revision-review.md}; sz-jobs plans/context/B066.md (narration raw, not in live video, gaps W/C/H); dedup vs JOB-ctx-w-b066-n210.md (mapping beat59, flat-2D/material withheld, axis-label timing — none repeated below).
CLAIMS (3 load-bearing, 0 duplicates vs N-210):
1. Caption spec is two cues, not one: SRT cues 43-44 / ASS lines 52-53 split at the sentence boundary — 2:14.193-2:17.213 "At the tip of the house arrow, / we have a local map again." then 2:17.463-2:20.413 "We can compare homes by floor area and age." (0.25s inter-cue gap, computer clock incl. lead-in). Film captions must preserve this two-cue split/line-break and re-time to the placed Ravi take, not merge into one 6.2s cue. src Direction-review.srt:190-200 + Direction-review.ass:52-53
2. Provenance boundary: byte-identical/registered-source rules (pins.json, world.json, workshop poses, no screen-space endpoint tables) do NOT cover B066 — "later purpose and house coordinates are a separate explicitly illustrative teaching arrangement", model data in home_space.py, material nominal. So B066 home positions are authored teaching geometry: do not audit them against pins/world provenance, and do not present coordinates as measured data. src README.md:8 (Geometry provenance)
3. Quality-reference directives governing this passage (Hadi-selected cut, revision-review.md:3-5,25): give each discovery a recognizable starting pose, time to read, complete spoken thought; labels clear of moving shafts; words cued to movement; house passage specifically: name measure directly as floor area, introduce the local home origin, and check no camera move puts a name across a shaft. B066 plan must show the local origin explicitly (not just axes) and pass label/shaft clearance through the whole camera path, not only at rest pose. src revision-review.md:3-5,25
ARC: none sourced for B066 in primary read; none invented.
GAPS: placed Ravi onsets/caption re-timing unmeasured, plan_ready=no, reviewer ravi pending-review (never self-review).
STATS: N-559,B066,W,17:56,17:57,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y
