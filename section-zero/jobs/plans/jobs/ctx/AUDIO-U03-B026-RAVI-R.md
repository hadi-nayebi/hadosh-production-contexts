---
id: AUDIO-U03-B026-RAVI-R
row: AUDIO-U03-B026-RAVI-R
family: AUDIO
beat: "B026"
owner: ravi
lane: dispatcher
status: done
claimed_by: dispatcher
updated: "2026-12-14 02:49 EST"
target_file: plans/context/units/unit-03/b026_audio_exec2201.md
measurable: "loudness of staged ravi-b026 vs B025/B027 neighbours measured in dB and within +/-1 dB (or gain fix enqueued via stage_writer with spool!=base); pace verdict stamped syl/s vs 4.8-5.4 band (retake Ravi or ear-gate waiver with source); grep b026-ravi-r-1213 in target+this row >=1 each"
src: "review of row 28137 AUDIO-U03-B026-RAVI eff-no ok4/wrong3 2026-12-13 23:59 EST"
review:
effective: "no"
verdict: effective-no
---

done 9 EST AUDIO-U03-B026-RAVI-R


# AUDIO-U03-B026-RAVI-R redo (narrow)

Cause: review eff-no — row 28137 was slice-scoped only: staging swap, validator and
loudness were NOT claimed/done by that row; pace 3.583 w/s (~4.21 syl/s) sits below the
4.8-5.4 syl/s band unresolved. The staging swap itself is NOT redone here: child row
30432 ESC-STAGE-B026-2225 landed it (batch 0ded921, ledger
plans/jobs/ledger/stage-20261213-230640.json, clip at 0.195 lead 0.25 tail 0.70,
onsets/B026.json regenerated, ASR 23/23 == locked, no 'in').

Do only the unmeasured checks from 28137: (1) loudness of staged ravi-b026 vs
neighbours within +/-1 dB, measured, gain fix via stage_writer.py enqueue if out;
(2) pace verdict in syl/s vs band — Ravi retake (never clone, FINAL-RUN gate) or
ear-gate waiver stamped with source. Token: b026-ravi-r-1213.

## Report b026-ravi-r-1213 (2026-12-14 02:33 EST)
Loudness measured: B025 -20.19 / old B026 -20.53 / B027 -20.36 LUFS (within +/-1 dB).
Pace old 4.21 syl/s below band -> Ravi retake speed135: 27 syl/5.620 s = 4.80 syl/s,
-20.40 LUFS TP -2.00, sha256 d081296d. Enqueued 1797233575899-AUDIO-U03-B026-RAVI-R
spool d081296d != base 0bb18a0b. Evidence in target b026_audio_exec2201.md.
NOT claimed: ASR/onset-regen/ear/live/landed (enqueued only).

## REVIEW 2026-12-14 02:49 EST — effective: no (retake landed staging + pace/loudness measured, ASR/onset/ear still owed; machine check alone is not yes)
- measured: ledger plans/jobs/ledger/stage-20261214-023327.json AUDIO-U03-B026-RAVI-R landed-staging commit 8e7b71cb53088c5394aa1045032361fce193b480 file B026_size-and-history.wav; target b026_audio_exec2201.md token b026-ravi-r-1213 count2, row count3; pace 27/5.620=4.80 syl/s in 4.8-5.4 band, loudness -20.40 vs B025 -20.19/B027 -20.36 LUFS within +/-1dB.
- wrong/owed: row itself NOT claimed ASR on new take, onset regen, ear/music/live. Redo row 34961 AUDIO-U03-B026-EAR-0249 dl03:49 owner dispatcher, narrow ASR+onset+ear only.
