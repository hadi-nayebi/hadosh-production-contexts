# B025 audio slice — exec2151-1213 (21:51 EST, row 28097 AUDIO-U03-B025-RAVI, dl22:15)

Defect-diff first (n-1083): APPLY_WAVE.md order-4 says generate Ravi take of locked wording now;
APPROVED.md:9 defect = live clone drops 'And'. Finding: a Ravi take ALREADY EXISTS —
plans/context/audio/onsets/B025.json clip voice-025 voices.ravi asset ravi-b025
src assets/voice/lines/placeholder-ravi/B025_where-would-you-put-a-runabout.wav.
Generating a second TTS take would duplicate it; the remaining step is the staging swap
clone->ravi-b025 in system/scenes/section-zero/b021-025.json (absent on muse/sz-jobs at
head 537c281c, lives on staging muse/sz-next via stage_writer.py enqueue; no stage spool
on Noema VM: hidden_files/stage absent, checked 21:55 EST).

Code-computed from onset table (s137): words=26, ASR word sequence == locked text modulo
commas (TRANSCRIPT_LOCKED_ALL.md:42, onset locked_text identical), incl. leading 'And'
w01 onset 0.15s p=0.916 — the word the clone drops is present. Span 0.15->7.13s dur=6.98s
pace=26/6.98=3.725 w/s (below B106 slice band 4.8-5.4, named not judged: question+list
beat, ear gate decides). Beat dur 7.467s lead=0.15 tail=0.337 join-to-next needs B026 lead.
min word p=0.57. Voices: ravi only in onset table, zero clone in this take.
NOT claimed: staging swap landed, validator 0, loudness vs neighbours, ear/music/live —
owner ravi-stage enqueue dl22:15, live proof dl23:00. Clone re-take parked FINAL-RUN row 28177.
Check: grep exec2151-1213 plans/context/units/unit-03/b025_audio_exec2151.md plans/jobs/ctx/28097.md >=1 each AT POST-COMMIT HEAD.
