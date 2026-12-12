---
id: N-656
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-656 DOC audit: pulse-defects packet by beat

Read-only grep of `ravi-fix/JOB*.md` only (555 files, `pulse` in 216 at snapshot; concurrent writes); no project code run, no JSON writes. Standard: one pulse per spoken mention of a visible thing, one at a time, spacing ≥0.5s, peak onset−20ms (gate −40..0ms), amount 0.10, attack .15/release .20, no colour change. ARC-tag: cross-cutting mention-sync. Packet only — no defect closed, never self-review, reviewer ravi pending-review. Deduped vs N-643 census (counts/method debt not repeated as claims); this packet sorts the defects into per-beat fix queues.

## CLAIMS (3, 0 duplicates)
1. **Early beats B007–B039 need three different fix types, not one retime pass.** (a) *Retime/shape:* B007 numbers pulse +210ms late/off-spec (`JOB-ctx-w-b007.md`); B038 pulses amount 0.3–0.4/attack .08/release .35 vs standard 0.10/.15/.20, while B039 correctly has none (`JOB-review-b039.md`). (b) *Missing nodes:* B009 canoe/yacht/galleon, B022 galleon, B026 boats/size/history, B027 arrow/boat, B028 canoe/kayak/arrows, B031 vessel words, B035 speedboat (`JOB-pulses-b001-035.md` missing-pulse list; B009/B035 still known FAIL, B028 kayak unmeasured on placed Ravi take). (c) *Ruling owed, not exact-fixable:* B012 numerals 2/4/8 pulse simultaneously on "numbers" (one-at-a-time violation — pick numeral or rule group-as-one-event); B032 kayak disabled (amount 0) for 0.36s spacing <0.5s floor; B030 rings disabled. Guard: v4 B011–B031 pulse times must NOT be re-applied over Ravi's live retimed takes — only still-missing exact fixes.
2. **Mid beats B053–B068 fail mainly on estimated onsets + unpulsed load-bearing mentions.** Missing: no B053 pulse (fleet also invisible most of beat), no B055 pulse for "boatness" itself (average/share pulses shape-correct, spacing 3.35s), no B056 boatness/photograph pulse, B058 home/patrol unpulsed (only pulse-axes-b058, ESTIMATED onset 386.25), B060 purpose/directions unpulsed, B062 houseboat/little-step unpulsed, B064 "house" unpulsed, B068 wood/brick/stone/price none (wood–brick spacing 0.45s <0.5s floor — choose/drop rule needed, same class as B032). Estimated-onset (shape correct, peak=onset−0.02 unproven, clips not local): B060 uses, B061 goods/sport/patrol, B062 boatness/direction, B063 origin/same (plus origin-halo gain 0.8 = +8% not +10%), B064 step/houseboat/live, B065 average, B066 house, B067 homes (also 4 targets double-counted: wire-cabin/manor-house + material nodes). B062 additionally has a +10.490s clock conflict between fragments, so its estimated onsets would land in B061 under the other clock — pin canonical clock before any B062 pulse work.
3. **Acceptance packet for Ravi (sequencing, not closure):** Queue A ruling-first (B012 simultaneity, B032/B068 spacing choose/drop, B055 boatness-pulse decision) — execute jobs cannot start these. Queue B missing-node creates (B009/B022/B026/B027/B028/B031/B035, B053/B056/B058/B060/B068 mentions) — each needs measured onset on the placed Ravi take at creation, never estimated. Queue C re-measure-only (B007, B038 shape, B058 axes, B060–B067 estimated set, B063 gain) — no new nodes, replace ESTIMATED onsets with measured ones and re-check peak Δ/spacing. No beat in any queue closes on grep evidence: closure requires placed-take onset table (beat, mention, onset, peak, Δ, amount, spacing) plus listen/see in player; until Ravi reviews, gaps_closed=0, plan_ready=no, effective=pending-review.

STATS: `N-656,ALL,DOC,18:15,18:16,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
