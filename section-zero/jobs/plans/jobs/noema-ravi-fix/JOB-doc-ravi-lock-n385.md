---
id: N-385
row: DOC-RAVI-LOCK
beat: B011-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-ravi-lock-n385.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:28"
end: "17:31"
branch: muse/sz-jobs
---

# N-385 DOC Ravi-only strict-lock proposal from N-378 (read-only, proposal only — no code run, no JSON/player edit)

Source: `JOB-doc-ravi-only-n378.md` (hazard inventory, pending-review). Rule: RAVI ONLY = zero Hadi clone, zero any other voice; one non-Ravi/unknown clip = hard FAIL, never rough/conditional pass. Ownership boundary: per Ravi r-013, `audio.js`/player is Ravi's job — Noema does not edit it; this proposes the lock Ravi integrates, or rejects with exact blocker in HQ.

3 load-bearing claims, 0 duplicates:
1. **Lock at root, fail-closed, not by data luck.** Proposal: authoritative root `voice_modes.modes.ravi.order=["ravi"]`, `strict=true`; compiler/player pick throws (silence + visible error, never fallback) if a beat lacks `voices.ravi` or resolves non-Ravi. Rationale from N-378 claim 1: B011–B031 defect was fallback-by-design `order=[ravi,hadi,previous]` with 21/41 clips non-Ravi, and later JOBs contradict on whether strict is live (`JOB-VERIFY-ravi-zero.md:30` vs `JOB-v5-merge.md:26-27` live 41/41 by data, root fallback). A correct clip set under a non-strict root is not a lock: one missing Ravi take replays Hadi clone silently. Acceptance: Ravi posts live commit + root excerpt showing `order=["ravi"]` strict, or exact blocker.
2. **Lock per beat in the one authoritative copy: `voices:{ravi:"ravi-b0xx", hadi:null, previous:null}` everywhere, prose `voice_mode` banned as selection.** Proposal: Ravi names authoritative JSON copy/clock per beat, then every narration beat B001–B109 carries that dict; advertised Hadi variants from N-378 claim 2 (e.g. B050 `voice46.wav`, B057 `voice52.wav`, B063 `voice56.wav`, B068 `comment/cont-takes/68.wav`, B085 `review/voice/85.wav`, B107 `grounded/takes/voice93.wav`, plus B016–B020 named `voices.hadi` takes) become unselectable by construction, not by reviewer memory. Beats already safe-by-text in N-378 claim 3 (B106 `hadi:null`, B108/B109 Ravi placeholder only, B094e–g/B099 no Hadi take) keep that shape; UNINVENTORIED beats are not cleared until they carry the dict in the authoritative copy. No take files deleted — exclusion is by lock, reversible only by explicit non-Ravi-only mode.
3. **Gate is validator + listen, both zero-tolerance, before any PASS.** Proposal: script gate on live tree counts every narration clip's resolved voice identity — PASS iff non-Ravi=0 AND unknown=0 AND strict root present; any 1 = hard FAIL naming beat/clip, no conditional/rough pass, no averaging. Then Hadi listen start-to-end in RAVI ONLY is final gate (identity by ear, incl. B015 `ravi-b015` wording). Until both pass on the integrated live tree: plan_ready=no, gaps_closed=0, json_writes=0 by Noema; open gaps carried from N-378 — authoritative copy per beat, root strictness in player, clip-by-clip identity — all Ravi verify/integrate.

Never self-reviewed; reviewer ravi pending-review.

STATS: `N-385,RAVI-LOCK,DOC,17:28,17:31,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
