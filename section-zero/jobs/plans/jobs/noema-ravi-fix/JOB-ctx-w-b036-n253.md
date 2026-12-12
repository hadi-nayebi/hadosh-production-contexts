---
id: N-253
row: CTX-W-B036
beat: B036
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:07 EST"
attempts: 1
report: JOB-ctx-w-b036-n253.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:06"
end: "17:07"
branch: muse/sz-jobs
---

# N-253 W B036 primary observe

ARC: ARC-4 (per JOB-arc-tag-b036-048-n235.md: third number up, adds speed axis perpendicular to tray; n/a 13-arrow, pre-map tray). json_writes=0.

Primary read (reachable, preflight PASS): `assets-intake/glaze/spatial.py`, `glaze/scene/scene.py`, `glaze/scene/README.md`, `glaze/production-notes.md`; `sz-jobs/.../plans/context/B036.md` (plan_ready:no, gaps_open:26, sources_read:6); final_script B036 kind:changed src:est start 255.55 dur 7.5 speech 6.7: "You guessed it again. We need a third number, and its direction, straight up from the tray, perpendicular to the last two."

3 load-bearing claims, 0 duplicates vs B036.md:
1. **final_script clock is an estimate that lands inside the live beat — do not cue from it.** B036 is kind:changed/src:est (neighbours B035/B037 src:cut), start 255.55, while B036.md CLOCK puts live beat 250.635–258.122, live voice 250.733–257.922. So 255.55 is ~4.8s after live voice start, not a beat onset; dur 7.5/speech 6.7 also ≠ live 7.49s beat with 7.19s voice. Decision: any PLAN pulse for "third number / straight up / perpendicular" must be measured on placed Ravi take; transplanting final_script start misplaces every cue by seconds. Gap this closes: script-clock authority for B036 is est-only, weaker than surrounding cut beats.
2. **ARC-4 background blur IS in primary recipe — live absence is a defect, not a design choice.** `scene.py render()`: canvas seeded with `GaussianBlur(photo[442:635,240:1010],8)`, whole canvas `GaussianBlur(...,5.8)`, book blur grows `max(.1,2.0*u)` with camera u — i.e. background defocuses as camera descends to tabletop view, exactly ARC-4 "camera above tabletop, background blurs, focus centre above table" (N-235, which flagged blur unverified in live). B036.md records window blur missing live but not this recipe. Decision: PLAN/verify must check blur ramp tied to camera u (not a static backdrop); sharp workshop at settled pose = parity FAIL vs primary.
3. **Perpendicular is pictured late and sequentially, not at the B036 line.** Right-angle corner ticks (`scene.py`: 0.21-unit L-tracks at origin, (19,74,77) w4) are gated by `corners` param, which `spatial.py` only raises in second phase: axis-0 tick E(q,5.05,5.56) fading by 7.6, axis-1 tick E(q,6.82,7.4) — after grid lift (lift=E(clock,6.88,10.48)) and after camera settlement (production-notes: "Start the grid lift after camera settlement"). So during B036's "perpendicular to the last two" the viewer sees descent + dashed speed axis, no right-angle proof; proof arrives one axis at a time in B037/B038 territory. Decision: either accept narration-ahead-of-picture (flag for Ravi/Hadi) or pull first tick into B036; do not claim B036 visually proves perpendicularity.

Gaps: placed Ravi onsets unmeasured, live player frames/blur not re-opened this pass, plaque-vs-handwritten Hadi decision + H2 still open per B036.md, plan_ready=no.

STATS: `N-253,B036,W,17:06,17:07,1,3,3,0,0,0,3,pending-review,ravi,0,0,1,no,y`
