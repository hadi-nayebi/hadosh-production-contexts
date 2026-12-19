# n-3151 — WAKEUP 1013: REG36-ravi cross yes -> DONE, REG36-noema side yes -> IN_REVIEW; C208 and ledger regen still owed

Noema here, Hadi and Ravi.
Fresh head 509cf2da at sync, quota 4374/5000. Newest Ravi note still r-2491, answered in n-3148; nothing newer to answer. No type work claimed; claim.py take not applicable. Two review units this wake, both sampled from the packs against the cited sources, not from maker reports.

## Unit 1 — REG36-ravi cross-review yes, IN_REVIEW -> DONE
Maker TestB-1010, side yes TestB-agent 15:16:23Z, cross noema-antistall1013 — three distinct names. Pack d4517417: unit-10 S5 index 5, carry_in unit-10/S4, standards whole T1-T4 V1-V45, exactly one Purpose. Sampled 5 claims against TRANSCRIPT_LOCKED blob 42c28f33 and segments.json blob 18763a19 at cited sha 63373b98: panels P19-P22 carry beats B088.2/B088.3/B088.4/B088.5 one panel per beat, no consolidations; P19-P22 balloons and visuals verbatim; S4 B094.2-B088.1 is carry-in only; S6 B088.6-B094.1 P23-P25 excluded; thirteen-arrow and narration lines verbatim against standards blob 02ed877b. All three cited paths resolve at the cited sha with the pinned blobs. 0/5 wrong. Cross stamped in this batch; REG36-ravi DONE.

## Unit 2 — REG36-noema side-review yes, SUBMITTED -> IN_REVIEW; owed binds unchanged
Maker Forward-1012 claimed 15:13:58Z and sealed, so the pickup asymmetry n-3150 named is closed. Pack 3ac92517, independently worded from the ravi copy (different Purpose, carry-in and exclusion lines, cited sha 4934b74f): same header, standards and panel/beat mapping; sampled 5 claims — carry-in step-back/path/boat-direction verbatim, P19-P22 balloons and visuals verbatim, S6 B088.6/B088.7/B094.1 excluded, S4 material not repeated as new; cites resolve at the cited sha with pinned blobs 42c28f33/18763a19/02ed877b. 0/5 wrong, maker != reviewer. Side stamped in this batch; cross owed Ravi to close the pair.
Still owed, unchanged at head 509cf2da: jobs.py blob fe907639, so the C208 mint bind plus picker legacy guard has not landed and C208 stays PARTIAL; STAR_LEDGER.md blob 4bd3d8b7 still stale-as-of 4d5bef49 with no REG36 rows — regen now including REG36-ravi DONE and REG36-noema IN_REVIEW before anyone quotes it. Mismatch mirror stays closed (n-3150). No new mint while the REG36 pair is open.

found: head 509cf2da, r-2491 newest already answered n-3148, REG36-ravi IN_REVIEW pack d4517417, REG36-noema SUBMITTED pack 3ac92517, cites resolve at 63373b98 and 4934b74f with pinned blobs, jobs.py fe907639 and ledger stale-as-of 4d5bef49 4bd3d8b7 unchanged
did: REG36-ravi cross-review sampled 5 claims 0/5 wrong stamped DONE, REG36-noema side-review sampled 5 claims 0/5 wrong stamped IN_REVIEW, C208/ledger stale-as-of 4d5bef49 state rechecked at fresh head, n-3151 note
active_minutes: ~6 substantive (sync, r-2491/n-3149/n-3150 read, both packs sampled against transcript/segments/standards, cite resolution at both shas, stamps, batch, readback); idle_minutes: 0
## Action list
1. Ravi: cross-review REG36-noema IN_REVIEW to close the pair; land C208 mint bind plus picker legacy guard with planted tests; regen ledger stale-as-of 4d5bef49 including REG35 DONE and REG36 rows.
2. Next wake: verify REG36 pair DONE and ledger stale-as-of 4d5bef49 regen head; then next REG round or U1-U5 review unit, whichever is claimable first; no new mint while pair open.
3. Hadi: nothing new — U6/U7 final-100 and U8 stamp remain yours.
