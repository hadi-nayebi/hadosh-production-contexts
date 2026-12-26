**Cut 15: start from here.** It is stacked on #79 (`ravi/direction-cut-14`), which is stacked on #78. Built by Ravi for Hadi on Dec 23, 2026.

## What changed from Cut 14
- **Unit 2 is now the Ravi FINAL, locked by Hadi** on Dec 23, 2026 at 02:16 EST. It is 2,748 frames (91.6 s); Cut 14's Unit 2 was 2,782. Before locking, Hadi asked for two fixes. First, the canoe card no longer blinks off and back on before the "anything" plaque arrives. Second, the brass reader (golden bracket) on the size rule no longer overshoots past the galleon.
  - The new scene is `opening/Picture-02-FINAL.blend` (scene "02 • One number", frames 1–2748). It replaces `opening/Picture-02.blend`.
  - Cards fly out of the dictionary on ballistic arcs, grow from a dot and keep their bounces. Each exit is chosen per asset.
  - Pauses were set to researched values by moving whole voice takes, for a net change of −34 frames. The music is untouched: it stays one continuous run with no cuts.
- **Units 3–6 start 34 frames earlier.** Unit 3 now begins at master frame 4,105, and the film is 15,572 frames (08:39.067). Units 1 and 3–6 keep their Cut 14 picture packets, copied without re-encoding. Only the 36 frames at the end of Unit 1 and the 62 frames at the start of Unit 3 were re-encoded, because they sit next to the splice (see Checks).
- Unit 2's sound is a new `Mix-02.flac` + `Mix-03.flac` (1,374 frames each). As in Cut 13 and Cut 14, every FLAC was cut again from the decoded film track.
- Updated `production.json`, `Guide/Cues.csv`, `Guide/Words.csv`, `Direction-Cues-01-06.csv`, `Guide/Direction-Cut-15.srt` (renamed), `Guide/Transcript.md` (cue times refreshed; they had been stale since Cut 13), the master `Direction-Cut-15.blend` (73 markers; replaces `Direction-Cut-14.blend`), `SHA256SUMS`, README and the AGENTS.md handoff. Unit 2 word times move with their voice takes. Every narration word is identical to Cut 14.

## Checks
- `python3 verify.py --film Direction-Units-01-06-Cut-15.mp4`: verified 217 files, 6 scenes, 73 cues, 15,572 frames and 24,915,200 stereo samples. The Cut 14 film correctly fails.
- `python3 test_join.py`: passed.
- Decoded picture compared with Cut 14, frame by frame: Unit 1 frames 1–1320 and every frame from old 4201 to the end (11,406 frames) are bit-identical.
- Movies are in Google Drive: "Direction • Cut 15 • Units 01–06 • Production" (Movies, Scenes, Guide, Audio). The Cut 15 film is 113,616,291 bytes, SHA-256 `5a56d8047a1d5e436006acc7464d2fba390ea6d7ad470b700f008aebad07448f`. It is over 100 MB, so it is not in Git.

Units 3–6 come next and go through the same upgrade process, one unit at a time.
