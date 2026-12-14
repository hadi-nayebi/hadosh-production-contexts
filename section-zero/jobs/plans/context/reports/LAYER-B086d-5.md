# LAYER-B086d-5 (row 3443) — B086.4 pace check

STATS: gaps_closed=0 json_writes=0 sourced_bullets=4

## CLAIMS
- Locked line (plans/context/units/unit-09/TRANSCRIPT_LOCKED.md:15): "Most people first met language models as chatbots. We can also see them as text calculators: keep the meaning, change the language." = 32 hand/dictionary syllables (people 2, language 2, models 2, chatbots 2, also 2, calculators 4, meaning 2; rest 1).
- Current take B086.4_ravi.wav md5 3f554951ffd89dea603f51d30d555854, byte-identical in three recent staging trees (work/3370-root, work/3574-pristine, work/3580-root). Speech-only seconds re-measured 2026-12-14 11:27 EST with plans/context/audio/pace_counter.py speech_s (-35 dBFS, silences >=0.05 s removed): 6.457 s. Pace = 32 / 6.457 = 4.956 syl/s, inside the 4.8-5.4 band. No re-take, no time-stretch, no staging change (a no-op enqueue would be spool==base).
- The staging fragment already records this: system/scenes/section-zero/b086b-087.json clip voice-b086.4 {beat: B086.4, at: 0.29} beat-local, gain 1.1508, why cites "32 syl pace 4.956 syl/s speech-only". AUDIO-BASE-100 report pace section PASS; B086.4 was not among the 9 out-of-band retakes.
- AUDIO-BASE-100 (pending) gates LAYER-BG visual rows, not this audio pace layer, so nothing is parked behind it. No picture change: no still/identity render owed. Deep link ?t=B086.4. token pace3443-1127
