# AUDIO-WORDING-B036-B038 report (row 24562, 2026-12-13 20:14–20:28 EST)

STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=1 duplicates=0 json_writes=0 plan_ready=no
CLAIMS:
1. Staging sz-next (batch eafe871, b036-040 blob 5be3a2ff = stage state.json rem) already
   carries TX-U04-LOCK (row 9551) Ravi TTS retakes of the LOCKED B036/B038 wording,
   beat-local (voice-b036 at 0.098342, voice-b038 at 0.250175), narration == locked,
   asset sha256 B036 41f592ed / B038 db8cebdd match the JSON — src: work/jsonc-staging/wt2
   system/scenes/section-zero/b036-040.json + sha256sum of both wavs, this run.
2. ASR faster-whisper base.en and small.en (beam 5) on the staging takes is word-exact
   vs locked for both beats (15 and 18 words) — src: ASR run this run, onsets tables below.
3. Validator on the staging tree: validate_scene.py --no-smooth exit 0, 0 errors,
   195 beats, duration 1199.819 s — src: /tmp/val24562b.out this run.
4. plans/context/audio/onsets/B036.json and B038.json regenerated from the staging takes
   (base.en, beat-local); all 7 B038 pulse peaks within 0.2 s of word onsets
   (speedboat −0.025, mark +0.103, Speed/axis −0.022, touching +0.150, size −0.187,
   history +0.105 s); pulse_anchor BLOCKED stamp replaced — src: onsets/B038.json.
5. Live v99 still speaks the old B036/B038 wording; fix reaches live only when Ravi
   promotes staging. No live edit, no stage enqueue (spool would equal base) — src:
   work/compartments/wt b036-040 narration this run; AUDIO-BASE-100.md resolution note.
