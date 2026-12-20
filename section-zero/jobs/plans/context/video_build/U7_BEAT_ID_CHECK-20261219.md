# U7 beat-ID check — 2026-12-19 ~22:40 EST

Question: a G2 capture run (21:38–21:59 EST) reported B069, B070, B074, B075, B077 G1 FAIL ("absent from resolved film") and B080 as skeleton/no picture. Retired IDs or missing beats?

## Finding: retired, not missing (no build owed)
- Locked U7 transcript (Hadi 2026-12-13 01:00, `context/units/unit-07/TRANSCRIPT_LOCKED.md`) = 13 beats: B066 B067 B068 B068.1 B071 B076 B073 B075.1 B072 B078 B081 B082 B079. Locked B076 = old B076+B077; locked B073 = old B073–B075.
- Staging fragment note TX-U07-LOCK (row 10628), in b066-071.json and b081-082d.json: "B074/B075/B077/B082.3 retired from the runtime (B069/B070 already absent)".
- `CLOCK_TABLE.md`: "Staging beats with no place in the locked unit: B074, B075, B077, B079a, B080 (old order; cut or folded by the lock)."
- Staging `unit-07.json` beats[] = exactly the 13 locked beats, 5 scenes (build_gate PASS).
- The five job rows had no prior record (prev_status null): the G2 runner minted them itself on the G1 miss. Its U7 list was a hard-coded pre-lock list of 19 IDs (`g2/survey.py`).

## B080 = Unit 8 scope
Locked U8 line "Some neighborhoods up here, we can already read." (U8 TRANSCRIPT_LOCKED), job record unit U8 / scene U8-S3 / U8 v31 P14, minted by the U8 BEATMAP worker as map-only (status pending). TX-U07-LOCK keeps it as a retained Unit 8 beat. Its skeleton (G2 FAIL maturity=skeleton, G3 nodes=0, G6 flat frames) is unbuilt U8 work for the U8 build, not a U7 fail.

## Actions
- BEAT-B069/B070/B074/B075/B077: status gate_fail → `closed_retired`, with this evidence (local job records, recoverable; pre-edit copies kept).
- BEAT-B080: G2 gate_fail reverted → `pending` (gate moved to gate_history), noted as U8 scope.
- G2 runner: a beat found in no staging fragment is skipped (`skipped-absent`): no gate run, no job minted. A clean recapture no longer regresses review_pass → gate_pass. Planted test `g2/test_runner_retired.py`: PASS on new code, fails on old code.
- `g2/survey.py` U7 list is now read from staging unit-07.json beats[] (the 13 locked beats).
- vb_status recompute: U7 beats 13/13 built, 13/13 reviewed pass, scenes 5/5, unit_refined true.

## Recapture after the 22:12–22:13 fragment edits (fragments quiet since 22:13; B079 fix FIX-B079-ORBIT review_pass 22:27 by W21, B079 evidence 22:14 already newer than its fragment, so not recaptured)
All passed G1–G7 (exit 0), and frames are byte-identical to the pre-edit captures:
- B078: 16848/16900/16952 = 5f7866bf…/6558c9d6…/8f0b9ed8…
- B081: 16970/17083/17196 = af5ac7cc…/81cf7720…/ff9fe734…
- B082: 17214/17262/17309 = d73c28f7…/a712e61f…/e8cd6a94…
- B028: 05670/05767/05864 = 9f94d57e…/52946dd1…/c46780e9…
- B029: 05882/06013/06144 = 28baef31…/591a906c…/c4cec569…
- B030: 06162/06310/06459 = 753b5f28…/c7a907b2…/b69d8f88…

These SHAs match the SHAs cited in U7-B078/U7-B081/U7-B082 PASS verdicts, so those passes stay counted. B028–B030 are gate_pass with no U3 beat verdict files yet. They still owe a non-maker beat review, which belongs to the U3 beat-passing/fix line; this check does not review them.

There were no fragment writes from this check (capture is read-only on fragments), so it did not collide with the B079 or U3/U4 fix writers.
