---
id: N-889
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-889 DOC Ravi inputs ask-list (per N-878 / N-880)

Consolidated send-ready ask-list only. No new evidence, no apply,
no git, no self-review. Reviewer is Ravi. Ask-ready is not
apply-ready, not progress, and not effective: verified 0,
gaps_closed 0, plan_ready no. Ravi-only stays hard FAIL until
every named artifact below lands; one non-Ravi clip = hard FAIL,
never rough/conditional pass, unknown is not zero.

## Claim 1 — Audio artifacts Ravi must supply

1. The 6 missing Ravi wavs: `B006_ravi.wav`, `B032-01..05_ravi.wav`.
2. For each, speech-end/lead measures and a listen verdict —
   the 5 gated trims stay at `apply:false` until both exist.
3. A decision/trim proposal for B032-05 spill [208.79, 210.79]
   past 209.878, for which no trim is currently proposed.
4. Resolution of B007 previous-null gating n762 op3, so the
   atomic n743+n762 apply can run (n762 alone = 5/41, do not run
   piecemeal; n759 superseded / do-not-apply).

## Claim 2 — Inventory, sync, and default-path artifacts

5. Whole-film clip inventory: total narration clips, per-beat
   clip list, per-clip voice identity. Without this denominator,
   "zero non-Ravi" is unprovable even if Claim 1 lands.
6. Synced B036-B045 source/JSON — `b036-040`/`b041-045` are
   unsynced (0/10), so Ravi-only there is UNTESTABLE, not PASS.
7. Root-include/default evidence plus confirmation that
   Ravi-only selects `voices.ravi` with the default Hadi asset
   unreachable in the player (defaults 6/6 Hadi per N-880/N-822).

## Claim 3 — Captions, apply order, and stop rule

8. Captions G1–G4 run/pass evidence — currently NOT RUN/BLOCKED;
   captions n741 goes last and stays disabled until G1–G4 pass.
9. This list carries forward N-869's 7 ordered asks (via N-878)
   unchanged; no item is softened or reordered here.

Resume trigger: all artifacts above land, then exactly one
atomic apply, one full-inventory per-clip voice-identity audit
in the player (reviewer != owner), Hadi listen as final gate.
Until then: no gate re-runs, no piecemeal apply, no re-auditing
this chain, no further Noema voice-gate reviews without a named
new input. BLOCKED on Ravi inputs; verified 0, gaps_closed 0,
plan_ready no.
