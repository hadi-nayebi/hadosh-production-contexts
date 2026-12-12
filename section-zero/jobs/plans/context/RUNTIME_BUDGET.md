# RUNTIME BUDGET — Section Zero (Hadi, 2026-12-11 22:01 EST)

"Video's max length is 20 minutes, so we have room to grow. Time is never a constraint up to 20 minutes. But expand very responsibly, not with garbage. Leave room as we iterate through versions; then maybe expand and serialize some of these A/B choices."

- HARD CAP 20:00. Supersedes the locked ~13:18 target (runtime question asked 17:40 is answered).
- Now: live 4:39 (B001–B039); staging skeleton 13:23 (124 beats). Ending expansion proposal (ENDING_MAP_PROPOSAL.md, ~+78 s, ~15:28) is ALLOWED within the cap, still built beat by beat on context.
- HEADROOM RULE: keep >= 3:00 unspent as reserve for serialized A/B choices (ALT-SEQUENCE) until the story is final. Working ceiling for new non-A/B material = 17:00.
- RESPONSIBLE GROWTH: a second may be added only by a beat that (1) serves a named ARC step, (2) teaches something no other beat teaches, (3) passes pace 4.8–5.4 syl/s with no padding. Every added second is logged below with beat, ARC step, reason.
- A/B: alternatives coexist without adding runtime (only the default plays in the final). ALT-SEQUENCE (keep both, one after the other) spends reserve and must log here.
- CHECK (ALT-FORK 2026-12-11 22:10): `tools/validate_scene.py` on muse/sz-next prints `RUNTIME default-only … | with ALT-SEQUENCE groups in full …` (groups marked `"sequence": true` add all their non-inline options); either past 17:00 = WARN, past 20:00 = ERROR. ALT-SEQUENCE rows (playbooks/ALT.md) append their ledger row below in the same job.
- Every TLDR (FILM lens) and PLAN job reports: current staging length, reserve left, seconds added this hour.

## Ledger
| time | beat | ARC | +s | reason |
|---|---|---|---|---|
| 2026-12-12 02:33 | B045 | ARC-4 | +0.779667 | SKEL-FIX-B045-GAPS (spool 1797060550843-SKEL-FIX-B045-GAPS): slower in-band B045 take 5.324083 s needs gaps 0.650/0.650; B046+ shifted uniformly; runtime 802.859 → 803.638667 s (13:23.639), reserve left 3:36.361 |
| 2026-12-12 03:28 | B075a | ARC-9 | +0.721052 | restore 0.650 gaps after pace re-take, redo of 5328 — SKEL-FIX-B075a-R row 6001 (spool 1797064106304-SKEL-FIX-B075a-R): B075a clip +0.360526, B076+ shifted uniformly; runtime 803.638667 → 804.359719 s (13:24.360), reserve left 3:35.640 |
| 2026-12-12 03:42 | B083+B084 | ARC-12 | -2.371980 | SKEL-FIX-B083+B084 rows 5340/5341 (spool 1797064947342-SKEL-FIX-B083): in-band Ravi re-takes B083 (6.279688 s, 4.89 syl/s) + B084 (5.083958 s, 4.86), gaps B082d→B083/B083→B084/B084→B085 0.650 (were 1.999/1.006/0.892); B085+ shifted uniformly; runtime 804.359719 → 801.987739 s (13:21.988), reserve left 3:38.012 |
| 2026-12-12 03:57 | B086a | ARC-12 | +0.022917 | SKEL-FIX-B086a-B086b-SMALL row 6020 (spool 1797065838132-SKEL-FIX-B086a-B086b-SMALL): gap B086→B086a 0.627083 → 0.650 (-35 dB d=0.05, never below); B086a+ shifted uniformly (6 later fragments, 16 alts, U06 end/U07/U08, duration); B086b caption boundary = voice start − 2.133333; runtime 801.987739 → 802.010656 s (13:22.011), reserve left 3:37.989 |
| 2026-12-12 04:05 | B088–B092 | ARC-12 | -1.187291 | SKEL-FIX-B088-B092-SHIFT row 5949 (spool 1797066120740-SKEL-FIX-B088-B092-SHIFT): gaps B087→B088 0.905958, B088→B089 1.307667, B089→B092 0.923666 → 0.650 (-35 dB d=0.05); B088 window −0.255958, B089 window −0.913625, B092+ shifted uniformly −1.187291 (5 later fragments, 13 alts, U07 end/U08, duration); no time-stretch; runtime 802.010656 → 800.823365 s (13:20.823), reserve left 3:39.177 |
| 2026-12-12 04:07 | B086c–B086e | ARC-12 | +0.123231 | SKEL-FIX-B086c-B087-GAPS row 6040 (spool 1797066396422-SKEL-FIX-B086c-B087-GAPS): gaps B086b→B086c 0.644999, B086c→B086d 0.591958, B086d→B086e 0.589812 → 0.650 (-35 dB d=0.05, never below); chain B086c+ +0.005001, B086d+ +0.058042, B086e+ +0.060188; B087+ shifted uniformly +0.123231 (5 later fragments, 14 alts, U06 end/U07/U08, duration); B086e→B087 0.753688 kept (in band); no time-stretch; runtime 800.823365 → 800.946596 s (13:20.947), reserve left 3:39.053 |
