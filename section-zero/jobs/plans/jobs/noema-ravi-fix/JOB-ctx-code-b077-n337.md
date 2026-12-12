---
id: N-337
row: CTX-CODE-B077
beat: B077
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b077-n337.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:21"
end: "17:23"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-337 CODE B077 observe (read-only text, no code run)

ARC: ARC-9 house tour (B06x–B077, materials/bricks second tour duplicating boat sequence) + ARC-13ARROW always-13, src: `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md:32`. B077 is the ARC-9 endpoint: material directions out of house neighbourhood, before properties/concept-space B078+.

Preflight PASS (not SKIP): `sz-jobs/section-zero/jobs/plans/context/B077.md` read (plan_ready no, sources_read 0, STABLE not in live video, narration raw/src none, grounded-line mismatch open); JSON text read at `sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b073-077.json` (B077 L143-167, asset L197-202, voice L262-275); intended `sz-jobs/section-zero/jobs/B076-080.md` §0.4/§0.6/§0.7c read. Claims are CODE-vs-intended, 0 duplicates vs B077.md grounded rows.

3 load-bearing claims:
1. **CODE picture is empty — wood/brick/stone directions exist only as prose.** Fragment `stretch.kind: space3d`, talking_point ends "house map materials", B077 visual note "Trace the separate material directions for wood, brick and stone out of the house neighborhood in a stagger", but `nodes:{}, signals:{}, cues:{}, tracks:{}` and `on_screen_text:[]` (note "draft: needs Hadi — … not frame-verified"). Intended (B076-080 §0.4/§0.7c): re-apply INK tokens wood #EDC588 / brick #E392AA / stone #94C7CC with R21 track on "maTErials", rays = origin + L·unit(house-mean→material-group-mean step), labels/homes re-entered as same b066-070 nodes (lock b066-070). None of colours, rays, labels, stagger, camera, or 13-arrow count is in JSON text. Decision: not plan-ready; do not infer material split from note.
2. **JSON clock is ~20 s off intended scene clock, so word-synced recolour cannot land.** JSON B077 516.367–524.707, `voice-b077` 516.467–522.607 (0.10 s after start; "line 6.14 s + 2.20 s gap"). Intended scene clock: recolour on "maTErials" 496.10–496.45, house-map exit 502.20–502.395 (B076-080 §0.4). Narration text matches B077.md verbatim, but B077.md grounded line (tokens/boat-ending, 7.7 vs 9.5 s disagree) remains an open mismatch needing C pass. Decision: reconcile authoritative clock + settle grounded-vs-written narration before timing recolour/stagger; current JSON would pulse ~20 s late.
3. **Ravi-only placed but not strict — Hadi-variant trap.** Only placed asset `ravi-b077` (`assets/audio/voice/placeholder-ravi/B077_voice.wav`, 6.140 s, gain 0.861) is Ravi, but explicitly "Ravi TTS placeholder", `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"`, Hadi take `assets-intake/computer/voice66a.wav` named in beat, status "cut only… Open for review", purpose "draft: needs Hadi", `_readme` mislabels fragment as "section-zero-b001-035.final.json" for B073–B077. Decision: never swap in P063 Hadi variant in Ravi-only mode (one non-Ravi clip = hard FAIL); placeholder ≠ final take; fix readme/purpose/status before PLAN cites as settled.

Gaps: real picture nodes/camera/labels/colours/13-arrow count, authoritative clock, grounded narration mismatch, final Ravi take onsets, C cut frames, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-337,B077,CODE,17:21,17:23,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
