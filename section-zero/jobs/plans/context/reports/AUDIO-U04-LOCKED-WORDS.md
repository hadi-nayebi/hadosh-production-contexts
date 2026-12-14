# AUDIO-U04-LOCKED-WORDS report (row 37677, 2026-12-14 04:13–04:18 EST)

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 json_writes=0 plan_ready=no
CLAIMS:
1. Staging sz-next head e85f4e4 already carries the locked B036 s2/B038/B044 wording in
   narration and takes: b036-040.json blob 4034a89b, b040-045.json 83fb1ed6,
   B036_ravi.wav sha256 41f592ed, B038 db8cebdd, B044 fb93ed81, all blob-equal to stage
   state.json rem — src: work/38037-render tree + state.json rem, this run.
2. ASR faster-whisper small.en AND base.en (beam 5) on the staging takes: WER 0 vs
   unit-04 TRANSCRIPT_LOCKED.md — B036 0/15 words, B038 0/18, B044 0/15, both models
   word-exact — src: work/37677/asr.json (asr_check.py), this run.
3. validate_compartments.py on the staging root: 0 errors, 15 warnings, 195 beats,
   duration 1200.783 s — src: work/37677/validate.out, this run.
4. Onset tables regenerated (base.en word timestamps + beat-local clip at):
   plans/context/audio/onsets/B036.json 15 words, B038.json 18, B044.json 15 with take
   sha256 now recorded.
5. No retake and no stage_writer enqueue (spool would equal base; TX-U04-LOCK row 9551
   retakes already landed), no clone voice, live untouched — live promotion remains
   Ravi's.
