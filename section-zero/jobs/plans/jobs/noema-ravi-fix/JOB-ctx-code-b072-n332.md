---
id: N-332
row: CTX-CODE-B072
beat: B072
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:22 EST"
attempts: 1
report: JOB-ctx-code-b072-n332.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:20"
end: "17:22"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-332 CODE B072 observe (text only, no code run)

ARC: ARC-9 House tour (B06x–B077, house sequence duplicates boat sequence; B072 = exit hinge tracing shared house direction back to boats' origin), src: `section-zero/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` row 9.

Preflight PASS (not SKIP): `plans/context/B072.md` read; JSON text read at `jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json`; `jobs/jobs/P062-full-video/final_script.md` B072 row read (kind:same, 8:06.2, 8.3 est>cut); prior W job N-269 read to avoid duplicates. Claims below are CODE-vs-intended only, 0 duplicates vs B072.md/N-269.

3 load-bearing claims:
1. **sz-jobs CODE picture for B072 is empty — ARC-9 exit unverifiable here.** Fragment declares `stretch.kind: space3d`, talking_point "…pull back to shared direction", B072 visual note "Continue pulling back until house and boatness can be traced toward the shared origin in one view", but `nodes:{}, signals:{}, cues:{}, tracks:{}` — no camera move, house/boatness arrows, origin marker, labels, or arrow count in text. B072.md agrees: STABLE "Not in the live video… Nothing stable yet", all rows PROPOSED/raw, gaps W/C/H open. Decision: do not count B072 CODE observed-effective until real nodes land/sync in sz-jobs; plan_ready stays no.
2. **Clock/gap anomaly vs final_script, with unassigned trailing silence.** JSON B072 475.769–485.369 (9.60 s), `voice-b072` asset `ravi-b072` 475.869–483.269 gain 0.861, timing "measured: line 7.40 s + 2.20 s gap" — gap is ~2.4× the 0.90 s gap on every other beat in this fragment, leaving 2.10 s after voice end with no cue/track to fill the pull-back. final_script places B072 at 8:06.2 (=486.2 s), 8.3 s — JSON starts 10.43 s earlier and runs 1.30 s longer. Narration matches verbatim across JSON/B072.md/final_script, but B072.md still cites `src: none`, maturity raw. Reconcile authoritative clock and cite JSON/final_script as narration src before PLAN times the trace; Ravi-only holds in this fragment's text (asset note "Ravi TTS placeholder (not Hadi's voice)", Hadi `voice63a.wav` only noted as existing, not placed).
3. **Labels/metadata needed for the intended read are absent or draft-flagged.** B072 `on_screen_text: []` with note "labels… not inventoried", `motifs: []`, `purpose` "draft: needs Hadi", status "cut only (polish scope). Doc verdict: Mixed. Open for review." — so the house + boatness labels the shared-origin trace depends on (per N-269 primary) have no CODE representation or inventory, and B072.md carries no ARC-9 tag, only generic hadi_direction rows (ARC-LOCK/LOOK/CUT-FLOOR/LADDER). Fix: inventory on-screen labels, resolve draft purpose, and tag B072.md ARC-9 before PLAN use.

Gaps: real picture nodes/camera/labels/arrow count, authoritative clock + 2.20 s gap intent, C cut frames, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-332,B072,CODE,17:20,17:22,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
