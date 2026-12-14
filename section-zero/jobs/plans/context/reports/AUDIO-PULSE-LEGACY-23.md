# AUDIO-PULSE-LEGACY-23 producer report (row 34740, 2026-12-14 02:55 EST)
STATS: new_items=20 sourced_items=20 gaps_closed=1 json_writes=8
CLAIMS:
1. Word tables words[] {id Bxxx.wNN, word, onset_s beat-local} added to the 20
   beats with legacy pulses (B007 B010 B012 B013 B014 B015 B017 B020 B021 B022
   B024 B025 B029 B030 B032 B035 B037 B039 B041 B042). Onsets regenerated
   per-file faster-whisper base.en on the playing take (ravi; B032 hadi
   sentences 1-4 + ravi sentence 5): onset_s = clip at - speech_s[0] + ASR
   word start, first word of each clip onset_s = clip at. ASR word counts ==
   narration tokens on all 20 beats. Old concat onset tables (~0.3 s late vs
   waveform-measured peaks) not used.
2. All 23 legacy pulse signals (24 firings; pulse-8-b012-15 = [B013.w06,
   B015.w13]) anchored at={beat, word_id, offset_s}; 16 unused say-* cues
   removed, w30-kayak kept (picture nodes use it). offset_s range
   -0.074..+0.233 (largest pulse-galleon-b022 +0.233), most <0.15.
3. Built on staging rem with row 34693 queued fragments as base for
   b006-010/b011-015/b016-020/b031-035 (B007 boundary move, B032 re-spacing
   included in tables). Enqueued stage_writer queue
   1797234884664-AUDIO-PULSE-LEGACY-23, 8 fragment files, --base-from
   work/34740-pristine, spool sha != base sha 8/8, spool == root 8/8.
   Live untouched, no GitHub calls.
4. Resolved at (src0 + onset_s + offset_s - attack) == old legacy at exactly,
   diff 0.0 s x24 firings; resolved peaks unchanged (done-when within 0.2 s).
5. consumer-check: cd work/34740-root && python3 tools/validate_compartments.py
   system/scenes/section-zero-b001-035.final.json -> exit 0, INFO
   anchored_pulses=30 legacy_pulses=0, 0 errors/15 warnings;
   validate_scene.py --no-smooth -> exit 0, SUMMARY 0 errors/50 warnings,
   195 beats. Proof section in plans/context/reports/AUDIO-BASE-100.md
   row 34740; onset files for the 20 beats stamped pulse_anchor ANCHORED.
6. Remainder: gate re-audit after staging lands + promotion to live;
   remaining gate blockers 34787 B103.4 ear/swap (main), 19720 music
   (main, ear), promotion (main).
