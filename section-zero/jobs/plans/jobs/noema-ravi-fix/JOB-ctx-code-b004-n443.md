---
id: N-443
beat: B004
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:40 EST"
attempts: 1
report: JOB-ctx-code-b004-n443.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:36"
end: "17:40"
branch: muse/sz-jobs
plan_ready: no
---

# N-443 B004 CODE observe — sz-jobs B004.md + b001-005.json vs intended/ARC

PREFLIGHT PASS: primary reachable, plain-text read only, no code run: `sz-jobs/section-zero/jobs/plans/context/B004.md` and integrated `b001-005.json` (beats[B004] L184-217, voice-04 L12002-12019, card/pencil tracks ~L8974-9261, cues L11912). Deduped vs N-429 (W choreography/finished-nodes/beat-length — not repeated) and B004.md's own STANDARDS census (measurements not restated; this job audits their provenance and the doc↔JSON fit). ARC: invitation question before 1D assignment, ARC-1/ARC-2 boundary OPEN per N-429; concepts line (TEACHES C001-005-6 invitation) matches narration + writing-layer why in JSON. No 13-arrow view expected pre-dimension.

CLAIMS (3 load-bearing, 0 duplicates):
1. **B004.md breach provenance is mislabeled: there are no root cues.** The STANDARDS census attributes card-reveal 14.71 s / pencil-entry 14.82 s / fork-motion / junction-trace to "root cues on b001-005.json", but integrated JSON has `"cues": {}` (L11912) and `"tracks": {}`; card-reveal/pencil-entry exist only as named time anchors inside node `time` arrays, and 14.71/14.82 are keyframe values in card/pencil-flight tracks. The BREACH verdicts (entry_lead, event_spacing, stagger, settle) may still hold numerically, but their cited source does not exist as labeled — anyone re-deriving from cues finds nothing. Fix source labels to track keyframes before any plan cites them. src: b001-005.json L11912, L8974/L9155, L9003/L9173 vs B004.md std.sync.entry_lead / std.density.event_spacing / std.motion.stagger / std.motion.settle
2. **Intended state is self-contradictory in JSON; plan_ready=no is correct.** beats[B004].purpose = "draft: needs Hadi", on_screen_text_note = "draft: needs Hadi — … not frame-verified", yet status = "Doc verdict: Strong. Locked workshop beat… awaiting Hadi review". Draft-vs-locked cannot both govern a rebuild. Also visual.notes says "Introduce the paper path on the bench" but visual.layers names only the writing layer (card+pencil) — no paper-path layer exists to build/check against. Ravi/Hadi ruling needed on which status governs; worker does not resolve. src: b001-005.json L189, L197, L200-206, L217
3. **Voice identity is unaudited in B004.md despite the Ravi-only hard rule.** JSON voice-04 carries `voices: {hadi: voice-04, ravi: ravi-b004}` with default `asset: voice-04` (Hadi take) — Ravi-only correctness depends entirely on the mode switch selecting ravi-b004, and B004.md (sources_read: 0, every standard maturity: raw) contains no voice-identity check at all. A CODE verify pass must assert the selected clip per mode, not just timing; one Hadi clip in Ravi-only = hard FAIL. src: b001-005.json L12002-12019; B004.md frontmatter + STANDARDS (no voice standard)

GAPS: cue-label provenance unfixed; draft-vs-locked status unruled; paper-path layer unnamed; voice-mode selection unverified in player; all B004.md standards still maturity raw. gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-443,B004,CODE,17:36,17:40,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,0004`
