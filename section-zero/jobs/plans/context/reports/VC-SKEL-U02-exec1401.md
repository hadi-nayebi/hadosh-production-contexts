# VC-SKEL-U02 exec1401-1214

Row 51154 VC-SKEL-U02, Execute, NOEMA_NEXT 2026-12-14 13:53 EST #2 (51101 done-unreviewed exec1351).
Mailbox blocker: drive_send_MAILBOX.py --selftest OK, --pull failed Drive connector_daily_requests terminal_for_attempt retry_after 171s; no Drive retry/post this attempt, exec1351 owed post + this wake post owed next Execute wake.
Sources: plans/context/units/unit-02/APPROVED.md (v5 100%), VISUAL_NARRATION_v5.md P4-P26, CHOREOGRAPHY_INTENT.md, VISUAL_COMPARTMENTS.md, onsets B010-B021, unit-01.visual.json pattern/carry_out.
Output: plans/context/visual/unit-02.visual.json 65696B sha256 8c1fbb9ce8c5ded0ad6f734f11af386277640cf7f293b848cdc0957cf700d9a2
Beats: 12 (B010-B021, U2 owns split B021 sentence 1), grep -c '"id": "B' = 12.
Background: workshop-table every beat, legacy_picture true. Camera hold locked overhead whole unit.
Twice token TARGET: element B013-B015 between 4 and 8, pulses word-anchored B013.w08, B014.w13, B015.w15; ink link 4-8 B015.
Carry: carry_in equals unit-01 carry_out (tray, dictionary-closed, crt-computer); carry_out tray/size-guide/era-tag/order-register/readout-chip-8.

Validator (with plans/context/audio/onsets/B010-B021.json):
```
plans/context/visual/unit-02.visual.json: 0 errors, 7 warnings
validator_rc=0
```
Warnings: schema visual-compartments/1 upgrade note; bare pulse offsets -0.02 (std name not in local TIMING_STANDARDS, naming it errored locally, reverted).

Gaps: workshop-table and twice-token asset sha256 explicitly unmeasured-legacy-picture, measured sha owed asset row (never typed);
some layer seconds are panel-frame skeleton values for T1 51366 to refine; crt-computer carry_in exits during B009 s2 push so no B010 layer.
Different-worker review owed, producer Execute excluded.
token exec1401-1214
