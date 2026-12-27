# REV-DAILY-U3-C6-CHUNK — verdict: right way

Reviewed 2026-12-26 ~06:27 EST. No must-fix. DAILY-U3-C6-CHUNK stays
code-done for Ravi to close, send to Hadi and log dailies.json.

## Critical list covered

- Derived re-run identical: from PROJ
  `render-slot/cpulock --job REV-DAILY-U3-C6-CHUNK -- nice -n 15 python3 work/daily-u3-c6-chunk/verify.py`
  rc 0, output byte-identical to builder verify.log modulo the cpulock
  wait line. Delivered MP4 623 counted frames, 512x288, 20.766667 s,
  SHA-256 2093c8fb… == report out_sha256; still f3960 1280x720
  c19ebb42…; audio_s == video_s.
- Film checks PASS on the current manifest/pin, bindings re-derived live:
  manifest.json SHA 9716008d… == film-checks manifest_sha256;
  compare.json pin SHA 2aa5d504… == recorded pin_sha256;
  compare_gen_u3.py SHA 31661ee2… == recorded script_sha256;
  Picture-03-GEN-c06.blend SHA fdbc8d35… == recorded blend_sha256 ==
  dump-gen-c06 header sha256_before/after. draft-frames,
  every-frame-compare (fails 0, frames 3432-4084, bead judged 26) and
  unit-gate (G11 clear, 12 covers x 24 points, 276 pairs) all PASS.
  Delivery went only through film_gate deliver (deliver-c06.log:
  FILM GATE OK, 1 chunk, copied sha256 2093c8fb8342).
- Audio is the exact chunk window: live u3-gen.wav SHA 0afb0d8d… ==
  report wav_sha256; decoded MP4 audio vs wav window from
  (3462-1)/30 s, 996800 samples each, best lag 0, correlation
  0.9999946 (AAC loss only). Music/voice untouched inside the chunk.
- Story order on the real dump (dump-gen-c06 presence, frames
  3432-4084): no GridZ/spindle object drawn on any frame (Z first
  introduced in Unit 4); leader threads exactly carrack + houseboat,
  drawn the whole chunk at the 12-word-label stage visible in the
  f3960 still (many-label stage, Hadi 01:05 rule); Fleet
  Houseboat/Speedboat shapes drawn to f3643, gone f3644, threads and
  labels stay — keep/drop carried openly for Hadi in the builder
  README, not decided. Still viewed: tray map, 12 boat word cards,
  [6, 2], EARLIER/RECENT/SIZE/SMALLER, no Z spindle.
- Boundary held: ~/workspace/your_files/unit3-c6/ holds exactly the
  chunk MP4 + still (joined film not built; stays DAILY-U3-C6 after
  rebinds); delivered C5 SHAs unchanged (chunk b31cc73c…, joined
  e3131006…, still bd0e7da9…); c01-c05 pins/manifests untouched by
  this job; nothing sent to Hadi.
- Own plants (plants.py/plants.log, real copies, inode asserted,
  scratch deleted): bogus report (out_sha256 zeroed) refused rc 4
  "not the picture its report judged", nothing copied; stale blend
  binding refused rc 4 "assembled from blend 111111111111 but its
  frames were drawn from fdbc8d35bdf1", nothing copied; missing
  assembled draft refused rc 4 by name, nothing copied. 3/3.

## Archive

None. verify.py reads check verdicts without manifest currency, but
film_gate deliver is the real guard and its binding was re-derived
above; no consumer reads verify.py as a gate.

## Named limits

- Fleet-thread keep/drop, Q4 (C5) and C4 card 19B+5C judgments remain
  Hadi's; nothing in C6 decides them. C6 cards clear.
- Joined film not in this delivery by design (Hadi Dec 25 21:46:
  chunk sent once its checks pass, joined follows).
