# TX-U06-LOCK producer report (row 10372, 2026-12-13)
STATS: files_queued 45 takes_new 2 asr_match 2/2 pace_in_band 2/2 validator_new_errors 0 (baseline 9 pre-existing) effective yes (pending ear check)
CLAIMS: Unit 6 locked wording (plans/context/units/unit-06/TRANSCRIPT_LOCKED.md) new B059.1 + B060 queued to muse/sz-next as stage queue id 1797151888557-TX-U06-LOCK
- ASR (faster-whisper small.en): B059.1 "So let's choose a different three." MATCH; B060 price/carrying/time-on-board MATCH — work/10372/asr_out.json, asr_out3.json
- Pace speech-only (-35 dB d=0.05): B059.1 8 syl 5.281 syl/s (speed 142, 1.697 s); B060 37 syl 4.935 syl/s (speed 109, 8.273 s); Ravi TTS, no time-stretch, never clone
- Beats: B059.1 385.652333-389.349041 (+2.0 s silent slot-machine roll, fan/void held); B060 389.349041-398.098228; B057-B059/B061-B065 verbatim verified
- Retime: B060 internal +3.696708; B061+ all later fragments/alt/root +5.740041 (work/10372/apply.py); music_fill re-run
- Validator: work/10372/validate_before.out vs validate_after.out — same 9 pre-existing errors, 0 new
- Identity render x2: B059.1 md5 1efedbdae7dea9a6333c986168e2593c a==b; B060 md5 f69574d4378aad2ae7e80c0cb3b93b36 a==b (work/10372/ident/)
- Spool hash check: 45 files, spool sha != base sha for all 43 based files, 2 new (B059.1_ravi.wav, B059.1.png)
- Open: ear/phone check; slot-machine roll animation + B060 axis relabel = later LAYER jobs; alt-b060 option B stale pre-lock wording
