---
id: N-333
row: CTX-CODE-B073
beat: B073
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b073-n333.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-jobs
---

# N-333 CODE B073 observe (read-only text, no code run)

ARC intended: houseboat→homes recall, then cutter as next purpose case; question "Where does the cutter's step point?" held unanswered until B074 patrol. Src: `sz-jobs/section-zero/jobs/B071-075.md` §1 B073 row (470.345–477.945, grounded voice64 @470.645), §0.6/§4a.5–6, job 8; narration in `plans/context/B073.md`.

Preflight: PASS for text — `plans/context/B073.md` read (STABLE: not in live video; narration raw, gaps W/C/H); staged JSON text `hidden_files/p076-exec/stage/section-zero/muse-polish/system/scenes/section-zero/b073-077.json` reachable, read in B073 sections (beats, world-b073-077, cutter-step-dashed, label-cutter-b073, signals/cues). No b071-075/b073-077 scene JSON in sz-jobs tree; staged file is 2D-fallback rough, not live. No code/player run; picture claims text-only, not frame-verified.

3 load-bearing claims, 0 duplicates vs N-270 (W pass):
1. **Staged clock/voice cannot satisfy the plan's entry-timing gate.** Plan: B073 470.345–477.945, cutter group starts ≥0.20s before measured "CUTter's" onset, step landed by "step" (§0.6, §9.9). JSON beat is INFERRED 474.161–481.761 (+3.816s vs plan), `audio.voice: UNKNOWN_PLACED_CLIP_unmoved_shell`, readme "do-not-key: re-anchor to placed beats/voice verbatim at integrate", cues estimated char-proportional. Cutter label+step entry node 477.2277–477.4777 = film 479.361–479.611 is therefore unanchored to any placed onset. Decision: re-anchor beat/cues/entry to the placed Ravi clip and re-measure onsets before PLAN/VERIFY treats B073 timing as set; do not key new work off 474.161.
2. **Cutter step fades in whole; it does not draw on.** Plan job 8/§4a.6: dashed step avg-b062 mean tip → cutter tip *draws on* (decelerate) with label-cutter as one group. JSON `cutter-step-dashed` is a static path `M 328.5 473.4 L 644.2 323.6` (~349px) whose only track is opacity 0→1 over node 477.2277–477.4777 (250ms) — full step appears at once, no draw/progress track, so direction of the step (mean→cutter) is never shown being traced. Fix: add draw-on (dash-offset/clip) ending at cutter tip, or record fade-in as explicit deviation for Ravi; verify in player.
3. **No M3 reframe, and B073 pulses sit on a moving world.** Plan §0.6: M3 472.45–473.95 frames origin + boatness mean + cutter tip (house still title-safe), cutter group 1.00s after landing; pulses only on rested targets, none during camera (§5/§0.11). JSON has no such move: `world-b073-077` is continuous drift (x 0→2 node 472.0277–474.3667, then pan to −16/+7 by 476.5667, ±drift thereafter), while pulse cues say-houseboat-b073 474.231 and say-homes-b073 475.911 (film) fall inside those moving segments — contradicting the signals' own "none during camera/entry, ≥0.83s rest" mention. The question beat thus gets neither the planned focus on the cutter nor rested pulse targets. Decision: either key a settled M3-equivalent pose before the cutter group and freeze drift around pulses, or drop/re-time pulses per drop rule on measured onsets.

Gaps: live/sz-jobs b073 JSON sync, placed-clip onsets, player frames (title-safe, label keep-out, px/frame), draw-on support in 2D fallback, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-333,B073,CODE,17:19,17:21,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
