---
id: N-531
beat: B036
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:53 EST"
branch: muse/sz-jobs
---

# N-531 W B036 primary recheck (observe only)

ARC: ARC-4 (src: hadi-chat 2026-12-11 16:35 ARC-4, via JOB-arc-tag-b036-048-n235.md). Primary reachable, preflight PASS: `~/workspace/section-zero/assets-intake/glaze/{spatial.py,checkpoint.json,scene/scene.py,scene/README.md}` + `sz-jobs/section-zero/jobs/plans/context/B036.md` (plan_ready:no). Read-only text/grep; no project code run. Dedup vs JOB-ctx-w-b036-n253.md: its 3 claims (final_script est clock, blur recipe, late corner ticks) not repeated.

3 load-bearing claims, 0 duplicates:
1. **B036's vertical is a solid preview arrow that must crossfade out — there are two distinct vertical axes, not one.** `spatial.py` phase 1: overlay arrow (36,97,96) w5, alpha=E(q,3.55,4.7), base=`gn`, top=base+.85; phase 2 alpha=1-E(lift,.05,.75) while base rises 2.07977·lift and top extends +.85+.25·lift. Separately `scene.py:148-153` draws the dashed neutral axis only when lift>.02, spanning z-1.25·lift to z+.85+.25·lift with 'Speed'/'Reference speed' plaques. Decision: PLAN/verify must check the solid→dashed handoff for double-axis overlap or a pop; a persistent solid green arrow into the lift, or dashed axis during B036's line, is a parity defect. B036.md `code.axis_overlay` records only the fade-in, not this fade-out.
2. **glaze checkpoint verification does not verify B036.** `checkpoint.json`: status "editorial review", end_beat 37, 7298 frames @30fps; `verified` = encoded_take_correlation 0.999907…, flat_rim_sample_mean_error_max 0.006255…, master_sha256 — encode/rim fidelity of that older master only, no B036 narration, perpendicularity, blur, or axis-handoff check. Decision: never cite checkpoint `verified` as B036 acceptance evidence; B036 still needs player/frame verification. Gap closed: provenance/authority of checkpoint metrics for B036.
3. **Primary test invariants are quarter-pose + registration based, endpoint-only check is insufficient.** `scene/README.md`: inspect quarter-pose frames as well as endpoint; separate projected layers (workshop/table/book/tray/grid); grid in physical world coordinates throughout orbit; test final camera against registered window, fixed tray, opposite signed arrow heights, hull-to-tip registration; tabletop ~31% of frame, tray rim y=477–697, floating grid centred y=241 (720p); keep film through frame 6408 intact. Decision: B036 verify checklist must include mid-descent poses and these invariants, not just settled framing.

Gaps: live player frames, placed Ravi onsets, plaque-vs-handwritten decision still open per B036.md; plan_ready=no; reviewer ravi pending-review, not self-reviewed.

STATS: `N-531,B036,W,17:51,17:53,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
