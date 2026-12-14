# ESC-B005-WAV-LIVE-0834 (row 47136) — 2026-12-14 08:45 EST

## STATS
- 1 live commit 1922d0af (1 file, blob ed2c5d04→4e3a47d2, readback tree 97ac7020 confirms); ASR word-exact 13/13 words vs locked B005.
- live_promote.py --selftest 12/12 PASS (3 new load cases: planted unresolved word anchor REFUSED, 07:40 player REFUSED, live tree PASS; plus missing load_tree REFUSED).
- scene_load on new live head: OK duration 1209.917045 pulses 17.

## CLAIMS
- Live B005_ravi.wav now = the 3.603 s retake the JSON describes (check: tree readback blob 4e3a47d2).
- No future live push can pass live_promote check if the player fails to load the full tree (check: `python3 plans/context/live_promote.py --selftest`).

## 1. B005 Ravi take on live
- Live commit **1922d0af7d39937dea6c2fe7c866c9d64d33eed0** (parent 8a6857ee, non-force fast-forward PATCH 200), one file:
  `section-zero/muse-polish/system/scenes/assets/audio/voice/placeholder-ravi/B005_ravi.wav`
- Old live blob ed2c5d04 (3.176 s) → new blob **4e3a47d255d0ea19cf74752b9eaa9f2fcc592efb** (3.603125 s, sha256 52830ced… = live JSON ravi-b005).
- Readback: tree 97ac7020 (2798 entries, not truncated) shows B005_ravi.wav = 4e3a47d2.
- ASR (faster-whisper small.en): "At a few points, we will stop just where that idea runs into trouble." = locked B005 (unit-01 TRANSCRIPT_LOCKED.md:14) word-exact.
- Human ear owed: https://hadi-nayebi.github.io/section-zero/?t=B005 in RAVI ONLY mode (mixed mode plays Hadi's take here).

## 2. Player load gate
- plans/context/scene_load.js (copy of work/ag46314-live/test/scene_load.js): node runs the player's own resolveIncludes + resolveSequence + Scene constructor.
- live_promote.py check now requires `load_tree` for every non-empty manifest, checks each changed system/ file is byte-identical in load_tree, runs scene_load and REFUSES on any load error.
- --selftest 12 cases PASS: current live tree + curated file → pass; planted unresolved word-anchor cue (pulse-speed-b038 word_id B038.w12→B038.w99) → REFUSED ("word_id B038.w99 not in beat B038 word table"); planted 07:40 state (player 0f3aff83, no resolver) → REFUSED ("unresolved cue [object Object]"); missing load_tree → REFUSED.
- This push went through the gate: PASS, "player load: OK duration 1209.917045 pulses 17".

## 3. Load test on new live head 1922d0af
- All 21 load files (player.js, root section-zero-b001-035.final.json, 19 fragments) read back from tree 97ac7020 are blob-identical to the local tree; scene_load on it: **OK duration 1209.917045 pulses 17**.
- Not checked: assets other than B005 are not reloaded by this test (it loads JSON + player, not media).
