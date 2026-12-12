---
id: N-340
row: CTX-CODE-B080
beat: B080
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b080-n340.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
---

# N-340 CODE B080 observe (read-only, no code run)

Preflight PASS: primary reachable as text — `sz-jobs/.../jobs/plans/context/B080.md`, scene fragment `jobs/J0118-values-merge/work128/sc/section-zero/b078-082.json` (+ `sc_rb/` twin), `jobs/P062-full-video/final_script.json:793`. ARC: sphere B079a → B080 English-examples/training-text bridge → B081 regroup (per B080.md/N-277; not repeated as claims).

3 load-bearing claims, 0 duplicates vs B080.md + N-277:
1. **No picture exists in the code.** Fragment `nodes/signals/cues/tracks` are all `{}` (b078-082.json, after beats) — B080 (545.236–552.978, "cut only", `on_screen_text: []` draft/not frame-verified) has metadata + voice only. The intended settled English map / property labels / 13 arrows / sphere drop-back have zero render backing in this fragment; if a root scene supplies them, that include is not evidenced here. Decision: PLAN/build must author or explicitly inherit nodes+cues; do not call B080 built or plan_ready.
2. **Two clocks, ~7.9 s apart.** Code beat clock (P068 measured): B080 545.236–552.978, voice-b080 545.336–552.181, Ravi placeholder 6.845 s, gain 0.861. `final_script.json` B080: start 553.16, dur 7.5, src cut. Narration text matches exactly in both. Decision: place cues on the P068 measured clock only; final_script times are estimates and would misplace B080 by ~8 s.
3. **Voice provenance conflict = ravi-only hazard.** Code says Hadi take of same wording at `assets-intake/grounded/takes/voice167.wav` and `voice_mode: ravi (…P063 adds the hadi variant)`; `sc_rb` twin instead sets `voices:{hadi:null, ravi:ravi-b080}`. But B080.md grounded pass maps voice167 to the vessel/container line, and that path is absent on this machine. Decision: never wire voice167 as B080 Hadi variant without re-verifying content; sc_rb `hadi:null` is the safe state; in RAVI ONLY mode the placed clip must stay ravi-b080 only.

Gaps: root-scene include/inheritance unverified, C cut frames unkeyed, sphere→local transition undesigned, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi.

STATS: `N-340,B080,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
