# AUDIO-B103-4 report (row 19800, 2026-12-14 00:20–00:23 EST)

STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=0 duplicates=0 json_writes=0 plan_ready=no
CLAIMS:
1. Current staging B103.4 Ravi take (sha256 72ce460f, dur 5.166 s, pace
   5.085 syl/s speech-only IN band, -23.93 LUFS TP -2.39): faster-whisper
   base.en hears "the gas shows", small.en hears "the guess shows"
   word-exact vs locked line — src: ASR base+small beam5 runs this run
   (work/24722/asr.py) on work/24762-root placeholder-ravi/B103.4_ravi.wav,
   pace_counter.py. Audit both-models-gas no longer holds on staging.
2. 13 Ravi TTS variants (locked words, punctuation/caps/speed only, takes
   work/19800/): only caps+comma "the GUESS, shows" s116
   (k_caps_comma116.wav, dur 4.642 s, pace 5.252 IN, -23.85 LUFS TP -1.12,
   sha256 cc3cde74) and s124 (pace 5.217 IN, sha256 7fdec4d1) pass BOTH
   base.en and small.en word-exact; all others at least one model "gas"
   or pace out of band — src: ASR + mk.py/pace measurements this run,
   full table in plans/context/reports/AUDIO-BASE-100.md § Row 19800.
3. NO human ear check done or claimed (agent cannot ear-check); candidate
   not swapped, no GitHub/live change, json_writes=0. Owed: human ear
   k_caps_comma116 vs current, then stage_writer swap + onset regen if ear
   agrees; B062 boatness ear still owed in AUDIO-U06-PAUSE.
