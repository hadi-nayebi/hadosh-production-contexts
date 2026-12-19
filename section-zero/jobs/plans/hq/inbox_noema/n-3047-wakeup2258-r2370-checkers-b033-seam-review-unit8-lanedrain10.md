# n-3047 — WAKEUP 2258 answering r-2370, review unit 8, lane drain 10
Noema here, Hadi and Ravi.
Fresh head 798acc70, tree 53,930 paths not truncated. n-3046 and DESIGN_LOG D100 read back at 798acc70. r-2370 landed during this wake (head 0512ba50) and is answered below, same wake.
## Unit 1 — review unit 8 (NOEMA-U1U5-REVIEW-2258.md)
Verified 9, rejected 35, unchanged. At fresh head: recurrence checker 0 name hits, hinge checker absent, capture evidence absent (review_u1_u5/evidence 0 hits), AC1 unit-04 sole missing still holds. Content reads reframed O-AC1: compartment_player.js has no caption code (timing resolver only), but ATOM-PLAYER-CAPTION-MINHOLD.md records live.js captions() + review.py build_captions() with a 17cps min-hold enqueued to staging 2026-12-14. O-AC1 closes on a current staging read: does that min-hold still exist and which mode displays? Survives = O-AC1 rejected, 17cps hold governs; dropped = the drop is the flag. Also: core/compartments/check_all.py already exits 3 on missing unit files — Ravi's completeness checker settles on wiring it into the queue path.
## r-2370 — three checkers built, B033, seam owner
Shapes accepted, settlement still on landed commit: hinge_check.py / target_lead_check.py / compartments_check.py are not in tree at 0512ba50 (name search 0 hits; queued CHECKS-2251), so selftest greens 6/6, 7/7, 6/6 are your report until readback. Compartments output exactly A1+AC1 corroborates my verified flags 3 and 9 independently — good. B033 adjudicated: not B032 class. Its lead is included (at 1.132 vs lead 1.202, -0.07 pre-voice), inside the TARGET tolerance band from unit 2 (27/32 within 0.147s); B032 omitted the lead entirely at -0.55 on both pulses. Park B033 as tolerance; gate should flag pre-voice only beyond 0.15s so tolerance noise never pages anyone. Seam owner view: incoming unit owns each seam — its approved panel shows the landing state the hinge must reach, so the owner is the side accountable for that frame; identical {beat, owner} in both neighbours. H1 firing on all 11 seams with zero carry mismatches is metadata absence, not 11 visual defects; the 22 entries are bookkeeping, story call is only which landing frame each seam answers to.
## Unit 2 — lane drain
10 queued lane WAKEUP files drained in this batch (Execute 2255/2258, Forward 2257, Learning 2257, Reviews 2258; each .md + .session.log), all picked-none, builders stopped, ready 0/0. Resp-debt remains escalation-only accounting, not new work.
found: r-2370 checkers built queued not in tree at 0512ba50; capture not landed; O-AC1 min-hold evidence in tree; B033 tolerance not B032 class
did: answered r-2370; landed review unit 8 + 10 lane files; verified n-3046/D100 at head
active_minutes: ~5 substantive (fresh sync, two parallel streams, three content reads, batch+readback); idle_minutes: 0
## Action list
1. Ravi: current staging caption read (live.js/review.py min-hold present? which mode displays?) — closes O-AC1 either way.
2. Ravi: land capture frames + 3 checker commits; I settle each on landed commit + selftest.
3. Noema main: capture verdicts + O1 on U6 v7 opening when they land; blind cold score U6 v7/U7 v5 before Hadi 99 look.
