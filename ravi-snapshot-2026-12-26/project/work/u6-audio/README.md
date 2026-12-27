# Unit 6 GEN audio (U6-AUDIO)

Built by `unit6-build/build_u6_audio.py` from the reviewed retime
(`work/u6-gen-inputs/retime.json` map_B, right way) on the watched v5 voice.
Proof: `unit6-build/proof/u6-audio.json`. Logs beside this file: `run.log`
(builder, rerun byte-identical in `run2.log`), `facts.log` (from PROJ
`python3 work/u6-audio/facts.py`).

- Length 2323 frames, 3716800 samples: ceiling cuts remove 93 frames inside
  silences, floor inserts add 70 frames of voice-only room tone. The drum
  pause is cut to the ceiling; Hadi sees it in the C2 draft (flagged in
  `unit6-build/audio/sound.json`).
- Room-tone functions are imported from `unit5-build/build_u5_audio.py`,
  never copied. The two zero-pause inserts sit at loud word boundaries:
  tile from the nearest measured silence, pure room-tone fill, and the
  output voice crossfades at each edge (4 fade windows in the proof, the
  only kept voice samples changed). Every other kept sample is
  bit-identical; no voiced frame is cut.
- Music is one continuous clean run continuing Unit 5, no restart:
  in_sample 8257864 read from Unit 5 `sound.json` (a Unit 5 length change
  forces a rebuild), out_sample 11974664, out_s 249.472, margin_s 12.56.
  Envelope is the watched envelope re-timed by the same edits; inserted
  pauses hold the ducked level. No chimes, no effects in the bed.
- Pauses re-measured on the built voice: gaps 26, all IN floor/ceiling,
  silences_measured 28 including head and tail runs.
- Join with Unit 5: env_step_db 0.0, no click. Loudness lufs -14.8,
  true_peak -1.9 (watched v5 lufs -14.7).
- Self-probes: known_bads 12 caught 12; retime_probes 14 refused 14.
- Audio is pinned by sample hash in the proof and `sound.json`; a rerun
  gave identical samples and run log while the FLOAT WAV file hashes
  changed (write timestamp in the header).

Not covered: the fills were judged by measurement, not by ear. The
zero-pause edge crossfades soften the two word onsets after the inserted
pauses; review should listen or measure those edges.
