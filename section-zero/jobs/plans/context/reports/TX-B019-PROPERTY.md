# TX-B019-PROPERTY producer report (row 10092, 2026-12-13)
STATS: files_queued 66 takes_new 1 asr_match 1/1 pace_in_band 1/1 validator_new_errors 0 (baseline 16 pre-existing)
CLAIMS: B019 "by one property" wording (plans/context/units/unit-02/TRANSCRIPT_v1.md B019, Hadi default fix 2026-12-12 23:02) queued to muse/sz-next as stage queue id 1797156713826-TX-B019-PROPERTY, 66 files based on pristine head 6fb8535, spool sha != base sha for all 66
- Narration string equality vs TRANSCRIPT_v1.md B019 verified in work/10092/edits.py
- Take voice-19.wav: Ravi TTS speed 90, 9.16475 s, 37 syl, pace 5.219 syl/s speech-only (-35 dB d=0.05), no time-stretch; ASR exact match (work/10092/asr_s90.json)
- Timing: voice 112.9677-122.13245, B019 end 120.6158->122.89315, everything >=120.6158 +2.27735 s, runtime 810.992->813.270 (work/10092/retime.py); later beats contiguous, no voice overlap
- Validator work/10092/validate_before.out vs validate_after.out: same 16 pre-existing errors, warnings 37->36, 0 new
- Open: identity x2 render (browser launch timed out twice) + ear/phone check; Hadi clone take owed; B019 visuals hold on recap-* cues during longer line
