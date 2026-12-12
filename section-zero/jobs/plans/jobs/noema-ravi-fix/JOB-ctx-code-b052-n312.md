---
id: N-312
row: CTX-CODE-B052
beat: B052
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:18 EST"
attempts: 1
report: JOB-ctx-code-b052-n312.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:17"
end: "17:19"
branch: muse/sz-jobs
---

# N-312 CODE B052 — JSON text vs intended/ARC (observe only, no code run)

ARC: ARC-5 Computer·local space (B049–B05x) transitioning to ARC-6 Fan+4th dimension (B05x–B05x), before ARC-7 Boatness plant at B055, src: hadi-chat 2026-12-11 16:35 ARC-5/ARC-6/ARC-7 (plans/context/HADI_ARC_20261211-1635.md ARC table). 13-arrow rule in force, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. B052's origin-pullback is the setup move for the fan, not boatness itself.

Preflight (text only): sz-jobs plans/context/B052.md reachable (plan_ready: no, passes_done: 0, not in live video, narration src:none maturity:raw, gaps W/C unread); b051-055.json text reachable at sz-jobs jobs/J0118-values-merge/work128/sc/section-zero/b051-055.json (235 lines, merge-work copy — live status not asserted). Prior N-136 CODE B052 predicted events from brief with scripts absent; claims below are from the JSON text itself, 0 duplicates of N-136.

CLAIMS (3, 0 duplicates):
1. No render implementation in the JSON: `nodes`, `signals`, `cues`, `tracks` are all `{}` (b051-055.json, after beats array); B052 exists only as beat metadata + `ravi-b052` audio asset + `voice-b052` run (347.178–352.137, gain 0.861). The intended motion — tips hold, shared origin recedes — is prose in `visual.notes` only, status "cut only (polish scope)". PLAN/EXECUTE cannot inherit geometry, pulses, or camera from this fragment; they must be built, not wired.
2. Clock trap in `visual.notes`: it says "Begin the visible retreat of the shared starting point at about 5:35.35" (=335.35s), but the JSON beat clock is B052 347.078–352.934 — the note's absolute time is ~11.7s before beat start, i.e. a cut-clock value inside a film-clock file. Copied literally, the retreat fires during B051. Any PLAN timing must convert clocks explicitly, not paste 5:35.35.
3. 13-arrow / geometry unverifiable from JSON text: B052 entry has `motifs: []`, `on_screen_text: []`, purpose "draft: needs Hadi", and no arrow count, tip positions, origin, or shaft data anywhere in the fragment — so ARC-13ARROW compliance and tip-fixity cannot be checked CODE-side; B052.md likewise carries only generic hadi_direction entries, all maturity:raw. Verification must come from cut frames (C pass, still pending row 0300) or the computer/ primary, not this JSON.

Gaps: C frames unkeyed, W intake unread (B052.md gaps[0-1]); JSON copy provenance is a J0118 merge-work tree, not confirmed live; plan_ready=no, json_writes=0. Never self-reviewed — reviewer ravi pending-review.

STATS: `N-312,B052,CODE,17:17,17:19,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
