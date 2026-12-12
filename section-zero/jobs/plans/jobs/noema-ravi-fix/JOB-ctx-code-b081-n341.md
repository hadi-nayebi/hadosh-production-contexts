---
id: N-341
row: CTX-CODE-B081
beat: B081
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b081-n341.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-341 CODE B081 observe (read-only text, no code run)

ARC intended: families of concepts inside concept/language space — natural / made / property groupings in B081, activity withheld to B082; six-branch seed (things people make, nature, things people do, qualities, people, time & places) per B081.md hadi_direction[0] ARC-LOCK. Src: `sz-jobs/section-zero/jobs/plans/context/B081.md`; `sz-jobs/section-zero/jobs/B081-086.md` §0.1/§0.4/§1/§4a-3; J0170 REPORT B081.

Preflight: PASS for text — B081.md read; scene JSON `sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b078-082.json` read as text (B081 beat/assets/audio_runs/nodes/cues). No code/player/generator run; picture claims are text-only, not frame-verified. This JSON copy is not shown to be live (B081.md STABLE: not in live video; J0170 build is branch `muse/sz-b078-082` @ f30b5ea, not integrated).

3 load-bearing claims, 0 duplicates vs B081.md/N-278:
1. **JSON has voice but no picture at all, and its visual note prescribes the rejected ray-swing.** `b078-082.json` B081: `nodes:{}`, `signals:{}`, `cues:{}`, `tracks:{}` for the whole stretch; only beats, `ravi-b081` asset and `voice-b081` audio_run exist. `written.on_screen_text: []`, so no family titles are inventoried. Worse, `visual.notes` says "rotate the existing rays into families" — B081-086 v2 §0.1 explicitly forbids that (families shown by pose, 0px ray-tip movement 525.212–539.20; cut swing D2 was 26–78px/frame) and §4a-3 wants bracket arc + title per sentence, no ray/camera keys. J0170's rough build instead tours clusters with a moving camera and captions nature/things people make/qualities, also not in this JSON. Decision for Ravi: pick one picture grammar (plan brackets/static pose vs J0170 camera tour) and delete the rotate note before any builder keys from it; integrating this fragment as-is plays narration over the previous stretch's leftovers.
2. **Three incompatible B081 clocks in reachable text; JSON clock matches none of the plan/final clocks.** JSON: beat 552.978–560.244 (7.266s), voice 553.078–559.448 (6.37s, Ravi placeholder, gain 0.861, P068 beat clock). B081-086 plan §1: scene 525.212–532.678, `voice68.wav` @525.462, and §0.10 tightens B081 7.47→6.5s. N-278 final_script: start 560.66, dur 6.5. A builder keying bracket/title entries from plan times (§4a-3: arcs 525.31/527.38/529.08) into this JSON would place every family event ~27.7s before the beat/voice; keying from final_script start puts them after JSON voice ends. Decision: name the authoritative clock (P068 measured vs final_script) in B081.md and re-derive all B081 entry times from placed Ravi onsets; do not copy plan absolute times.
3. **B081.md frontmatter/grouping/naming will mislead PLAN.** Frontmatter says `collection: b081-085`, `gaps_open: 0`, `sources_read: 0`, `passes_done: 1`, yet body lists gaps[0..2] + gaps[grounded] OPEN and two PASSES (H + CODE); B081-086 §0.13 regroups B081–B082 into `b078-082`, matching the JSON stretch id, not b081-085. Naming also conflicts across sources: plan titles "Found in nature / Things we make / Properties" (§0.4 neutral #F2EEF6 brackets, no family hues) vs J0170 captions "nature / things people make / qualities" vs ARC-LOCK branch words nature/things people make/qualities. One-name rule needs Ravi to fix the three B081 titles once, in B081.md, before plates are typeset — otherwise B082/P016 islands inherit a second name set. `plan_ready: no` is the only frontmatter field safe to trust.

Gaps: authoritative clock + placed Ravi word onsets, picture grammar ruling (brackets vs camera tour), family title ruling, live/sz-jobs JSON sync (J0170 fragment not in this tree), player frames (label keep-out/contrast/px-per-frame), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-341,B081,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
