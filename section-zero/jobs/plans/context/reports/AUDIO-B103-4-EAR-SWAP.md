# AUDIO-B103-4-EAR-SWAP — B103.4 guess/gas verdict + swap (row 34787)

Producer report, 2026-12-14 08:47 EST, main worker. Deadline 07:10 EST missed (reader cap + live head moved twice); named, not hidden.

## What changed
- Verdict: candidate work/19800/k_caps_comma116.wav (sha256 cc3cde74, 4.641625 s, pace 5.252) is word-exact "the guess shows" in faster-whisper base.en AND small.en; live take then (bed006fe) heard "gas" in both, staging take then (72ce460f) base.en "gas" / small.en "guess". Locked words unchanged.
- Live swap: curated commit c9f1fa377108c5e5d2a1439dc1999a2bb996f9d8 on muse/section-zero-polish (parent d4f951dc, non-force, live_promote.py check PASS): unit-13.json asset meta + clip gain 1.014 peak-capped (adj -23.73 LUFS, adj TP -1.00), root duration 1210.465837 -> 1209.917045 + music re-anchored (13 edits, min seam 0.35), B103.4_ravi.wav candidate bytes.
- Staging swap enqueued: stage_writer queue 1797255951687-AUDIO-B103-4-EAR-SWAP, 3 files based 3/3 on sz-next 0d241fc5 (b102-109 src out 1065.790901, root 1200.95869, music 10 edits anchors err 0.0).
- B062 boatness: ASR exact (small.en "boat-ness", base.en "boatness"), identical staging/live take d2894b36, no swap.
- Evidence appended to plans/context/reports/AUDIO-BASE-100.md section Row 34787.

## CHECK results
- ASR base.en+small.en candidate word-exact vs locked line (plans/context/units/unit-13/TRANSCRIPT_LOCKED.md:18); previous live take "gas" both models.
- validate_compartments live tree 0 errors / 0 warnings, 195 beats, duration 1209.917045; staging tree 0 errors / 15 held-take warnings.
- music_fill --check current both trees; joins B103.3->B103.4 0.458 s, B103.4->B103.5 0.452 s, no overlap.
- Live head readback after PATCH = c9f1fa37 (later promotions 8a6857ee/1922d0af kept it; machine checks clear per AUDIO-BASE-100).
- Human ear ?t=B103.4 still owed; staging landing readback still owed.

## STATS
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=2 plan_ready=no

## CLAIMS
1. Candidate ASR both-models word-exact "guess", previous live take "gas" both models: src plans/context/reports/AUDIO-BASE-100.md section Row 34787, plans/context/units/unit-13/TRANSCRIPT_LOCKED.md:18
2. Live swap landed c9f1fa37 parent d4f951dc, validator 0/0: src plans/context/reports/AUDIO-BASE-100.md section Row 34787
3. Staging swap enqueued 1797255951687 based 3/3: src plans/context/reports/AUDIO-BASE-100.md section Row 34787
4. B062 boatness exact, no swap: src plans/context/reports/AUDIO-BASE-100.md section Row 34787
