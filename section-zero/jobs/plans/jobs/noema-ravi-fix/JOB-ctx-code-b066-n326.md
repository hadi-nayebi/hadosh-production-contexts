---
id: N-326
row: CTX-CODE-B066
beat: B066
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:20 EST"
attempts: 1
report: JOB-ctx-code-b066-n326.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:18"
end: "17:20"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-326 CODE B066 observe (text only, no code run)

ARC: ARC-9 House tour (B06x–B077, house sequence duplicates boat sequence) + ARC-13ARROW (2D→3D local maps twice, boats then houses, always end at 13), src: `section-zero/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` rows 8–9 + THIRTEEN-ARROW notes.

Preflight PASS (not SKIP): `plans/context/B066.md` read; JSON text read at `jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json` (11,079 B); `jobs/jobs/P062-full-video/final_script.md` B066 row read. Prior N-151 audited a different staged p075-exec 161-node file — claims below are vs this sz-jobs fragment, 0 duplicates.

3 load-bearing claims:
1. **sz-jobs CODE picture is empty, so ARC-9/13-arrow unverifiable here.** Fragment declares `stretch.kind: space3d`, talking_point "Home local map: floor area, age, material", but `nodes:{}, signals:{}, cues:{}, tracks:{}` — no house fan, axes, labels, camera, or arrow count in text. B066.md agrees: STABLE "Not in the live video… Nothing stable yet", all rows PROPOSED/raw, gaps W/C/H open. Decision: do not count B066 CODE observed-effective until real nodes land/sync in sz-jobs; plan_ready stays no. (Distinct from N-151's staged-node defects.)
2. **Voice/clock in JSON contradict B066.md + final_script clocks.** JSON beat B066 450.251–457.428, `voice-b066` asset `ravi-b066` 450.351–456.631 gain 0.861, timing "measured: line 6.28 s + 0.90 s gap"; narration verbatim matches B066.md and final_script ("At the tip of the house arrow… floor area and age."). But final_script places B066 at 7:40.1 (=460.1 s), 7.0 s (cut) — ~9.85 s later than JSON start — and B066.md narration row still says `src: none`, maturity raw. Reconcile which clock is authoritative and cite JSON/final_script as narration src before PLAN times axes/pulses; Ravi-only holds in this fragment's text (voice_mode ravi, Hadi take only noted as existing, not placed).
3. **Stretch is silently missing B069/B070 and B066.md carries no ARC tag.** Fragment beats/audio_runs jump B066,B067,B068 → B071,B072 despite id `b066-072`; integrator reading the filename assumes full coverage. B066.md has no ARC-9/ARC-13ARROW tag though HADI_ARC requires PROPOSED rows to name their ARC step. Fix: rename/annotate fragment as partial or add B069/B070 shells, and tag B066.md ARC-9 before PLAN use.

Gaps: real picture nodes/camera/13-arrow count, authoritative clock, B069/B070 coverage, C cut frames, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-326,B066,CODE,17:18,17:20,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
