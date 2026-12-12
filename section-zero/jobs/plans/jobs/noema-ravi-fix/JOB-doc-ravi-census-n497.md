---
id: N-497
kind: DOC
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
---

# N-497 DOC — Ravi-only hazard census, CODE B001–B048

Read-only grep census of `JOB-ctx-code-b001-n440.md` … `JOB-ctx-code-b048-n487.md`
(48 beats, one CODE JOB each) in ravi-fix. No code run. Buckets are mutually
exclusive, classified by the strongest voice evidence each JOB records for the
copy it audited. Rule: Ravi-only = zero non-Ravi clips; one = hard FAIL, never
conditional.

## Claims (max 3)

1. **Only 2/48 strict-provable from fragment text: B007, B015.** B007
   `voices:{hadi:null, ravi:ravi-b007}` (N-446); B015 the only strict clip, no
   fallback asset (N-454). Every other beat needs root/player clip audit —
   text-clean grep cannot pass Ravi-only for 46/48 beats.

2. **12/48 hard-FAIL as written in the audited copy** — only a Hadi voice is
   encoded, no placed Ravi clip/selector: B002 ("Hadi cloned-voice take",
   N-441), B010 sz-jobs copy `ravi:null` (live 3f47149 has ravi-b010 — sync
   hazard, N-449), and B036–B045 local J0118 shells (`audio.voice` = "Hadi
   cloned-voice take as recorded in the cut", N-475…N-484). Integrating any
   of these copies in Ravi-only mode ships Hadi voice = total failure of the
   comparison, not a rough pass.

3. **34/48 unprovable / root-dependent:** Hadi default asset with Ravi only as
   alternate and no structured `voice_mode` (e.g. B001, B004, B011–B014,
   B016, B018–B020, B023, B024, B028, B032, B034, B035), Ravi-default but
   prose-only lock (B046–B048), identity unstated in beat record (B009, B022,
   B025–B027, B029–B031, B033), or voice not audited / primary SKIP (B003,
   B005, B006, B008, B017, B021). Fallback behaviour of the root selector
   decides all 34; until a fail-closed strict lock + clip-level player audit
   exists, Ravi-only zero is unproven for the whole B001–B048 stretch except
   B007/B015.

Gaps: live-head copies for B036–B045, root selector behaviour, placeholder
take identity (B011 etc.), player clip audit. gaps_closed=0,
decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi.

STATS: `N-497,-,DOC,17:46,17:48,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,ravi-fix CODE JOBs B001-B048`
