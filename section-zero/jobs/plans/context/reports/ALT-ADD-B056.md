# ALT-ADD-B056 — LOCAL PREP ready-to-land (2026-12-11 22:41 EST)

Hub read first (plans/CONTEXT_HUB.md local). Zero GitHub/gh.py calls in this job.
Nothing landed on `muse/sz-next` (ONE WRITER): the staging writer lands the three
prepared files below in one git-data commit, then validator + identity.
OLD stays default; runtime added = 0 s (default-only, ALT not sequenced).

## Prepared files (local, mirrored to landing paths)
Prep root: `~/workspace/section-zero/polish/work/alt-prep-b056/` (+ `LANDING.md`)
- `system/scenes/section-zero/alt-b056.json` — sha256 a4aee369effe38c213dc2fd7df4d29eb0397425051b905f4e7539ab3e8d5420f, JSON valid
- `assets/audio/voice/alt/B056-b_ravi.wav` — sha256 b8316260de4a47769eb6429ef47be4eb7e2c38f5a4f8947ea342af4a4f28a6c4
  (lands at `system/scenes/assets/audio/voice/alt/B056-b_ravi.wav`; raw takes kept at prep root `raw120/123/126/132.wav`)
- `assets/alt/captions/B056-b.png` — sha256 c9ae47e38f6f1747f4bd70a0b1ab38cec5a422eb02fb173fef6ae4eec3dadb54
  (lands at `system/scenes/assets/alt/captions/B056-b.png`, 1280x720, header "B056 · ARC-8 · version B", card text == NEW verbatim, viewed)

## Variants spec (in alt-b056.json)
- Group `alt-b056`, fork_beat B056 (fork 368.063), rejoin_beat B057 (rejoin 374.658)
  — read from local alt-wt fragment b056-060.json (B056 368.063–374.658, B057 start
  374.658, OLD clip fork+0.25..fork+6.145); writer re-reads head and re-pins
  fork/rejoin to B056.start / B057.start before landing.
- Option `a` "A · now": inline, default, beats [B056] — OLD verbatim:
  "Look back along boatness. As the shafts line up, the pattern from our second workshop photograph comes back into view."
- Option `b` "B · “all the arrows”": picture own, length 6.595 (= beat window
  rejoin−fork, picking B shifts nothing after rejoin), beats/nodes 0..6.595
  contiguous [black, caption], audio [0.25, 6.32] gain 0.891,
  voices {hadi: null, ravi: alt-b056-b-voice}. Narration NEW verbatim:
  "Look back along boatness. As all the arrows line up, the pattern from our second workshop photograph comes back into view."
  Caption 122 chars / 6.595 s = 18.5 CPS.
- Root landing edits: add `"section-zero/alt-b056.json#/variants"` to root
  `variants.$include` and `"section-zero/alt-b056.json#/assets"` to root `assets.$include`.
- UI (Hadi 22:23): small A/B circles in corner/control row, never covering video,
  5→1 countdown on default A, no pop-up cards; circles reappear briefly at rejoin.

## Ravi TTS take + pace recount (measured)
- `/opt/hatch/bin/tts speak --text-stdin --format wav --speed 132`, NEW verbatim,
  draft Ravi voice only, never fal/clone, never time-stretched.
  (Speed 120: 4.90 syl/s in band but trimmed clip would end past the 6.595 s window;
  123: 4.79 below band; 126: 5.42 above band — all rejected, raws kept.)
- Syllable recount NEW = 30 (6 + 24; along 2, boatness 2, arrows 2, pattern 2,
  second 2, workshop 2, photograph 3, into 2) — TX row said 31, corrected here;
  OLD recount 28 (TX said 29), TX pace basis 6.3 s → 4.44 syl/s (below band).
  Final file speech span at −35 dBFS level scan (10 ms RMS windows, calibrated
  against B020/B051 finals within 0.02 syl/s) = 0.20–5.92 = 5.72 s
  (sentence pause 2.78–3.13 inside span; raw132 silencedetect −35 dB 2.641–2.990, +0.14 s trim/pad offset)
  → 30/5.72 = **5.24 syl/s, band 4.8–5.4 ✓**, target ≈5.9 s at 5.1.
- File: 48 kHz mono 24-bit, 0.2 s lead pad + speech + 0.15 s tail = 6.070 s,
  speech RMS −21.8 dBFS, peak −2.0 dBFS, mean −22.1 dBFS whole file
  (peak cap binds before ~−19.5 speech-RMS target — writer checks level vs OLD
  at landing, do not re-limit). Clone swap later = `B056-b_hadi.wav`,
  only if Hadi approves the wording.
- Words == NEW rests on verbatim TTS input + narration/caption text; no ASR/ear
  check this job — owed at landing/SELECT listening.

## Landing checklist for the single sz-next writer
1. Re-read ref/head; copy the 3 files to the landing paths above; root $include edits;
   re-pin fork/rejoin; confirm field spelling vs `system/compiler/v2/VARIANTS.md` + alt-b040.json.
2. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors (report both
   runtime numbers); `tools/music_fill.py ROOT --check` current.
3. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
4. Create `ALT-SELECT-alt-b056` (status waiting-hadi) if none exists.
5. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B056&alt=alt-b056:b&full=1

src: jobs/ctx/5260.md ALT-ADD-B056 (from TX-B056 row 5180); context/B056.md ## TX;
playbooks/ALT.md; hadi-chat 2026-12-11 21:10 TX + 21:29 ALT-ADD + 22:23 A/B circles.
