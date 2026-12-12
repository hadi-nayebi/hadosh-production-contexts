---
id: N-331
row: CTX-CODE-B071
beat: B071
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b071-n331.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:20"
end: "17:21"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-331 CODE B071 observe (text only, no code run)

ARC: ARC-9 House tour (B06x–B077, house sequence duplicates boat sequence) closing move — pull back from house local map to shared direction, feeding B072 shared origin; ARC-13ARROW (houses 2D→3D local map, always end at 13). Src: `section-zero/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` row 9 + THIRTEEN-ARROW notes.

Preflight PASS (not SKIP): `plans/context/B071.md` read; JSON text read at `jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json` (11,079 B, B071 lines 90–113, voice 207–216); `jobs/jobs/P062-full-video/final_script.md` B071 row (line 71) read. 0 duplicates vs prior CODE rows (B066 N-326 covered empty-picture/clock/missing B069-B070 generically; claims below are B071-specific).

3 load-bearing claims:
1. **B071's defining move exists only as prose — no CODE can execute or verify it.** JSON visual.notes: "Restore the house fan's prior orientation and pull back. Its many local directions contract around their shared mean", but fragment `nodes:{}, signals:{}, cues:{}, tracks:{}` — no fan, mean-direction arrow, camera pull-back, contraction cue, or 13-arrow count in text. B071.md agrees: STABLE "Not in the live video… Nothing stable yet", narration PROPOSED/raw. Decision: ARC-9 exit / shared-direction reveal is unverifiable in sz-jobs; do not PLAN B072 origin-trace timing off this fragment until nodes/cues land; plan_ready stays no.
2. **Clock conflict + uncited narration, Ravi-only holds in fragment text.** JSON beat B071 469.182–475.769 (6.587 s), `voice-b071` asset `ravi-b071` 469.282–474.973 gain 0.861, timing "measured: line 5.69 s + 0.90 s gap"; narration verbatim matches B071.md and final_script ("Pull back from the homes… comes back into view."). But final_script places B071 at 7:59.3 (=479.3 s), 6.9 s (est>cut) — ~10.12 s later than JSON start — and B071.md narration row still `src: none`, maturity raw. Hadi take (`assets-intake/computer/voice63.wav`) noted as existing, not placed; placed voice is Ravi placeholder only. Reconcile authoritative clock and cite JSON/final_script as narration src before PLAN.
3. **B071.md frontmatter contradicts its own body — dashboard will miscount.** Frontmatter: `passes_done: 0, gaps_open: 0, sources_read: 0, plan_ready: no`; body lists 3 open gaps (W intake unread, C cut frames unkeyed, H memory-only) and 1 H pass (CTX-H-later, 4 Hadi decisions). No ARC-9/ARC-13ARROW tag on any PROPOSED row though HADI_ARC requires naming the ARC step. Fix counts (gaps_open 3, passes_done 1) and add ARC tag, or script dashboard reports B071 cleaner than it is.

Gaps: real picture nodes/camera/contraction cue/13-arrow count, authoritative clock, C cut frames, W intake, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-331,B071,CODE,17:20,17:21,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
