# ESC-LIVE-B066-PROMO (row 31682) — cue port to live + B066 pause fix

STATS: live commit 7e15b25d83432088520df0142b1af70851d7010d (parent bd6daae, 8 files, one curated commit);
B066 lead_s 0.559687 tail_s 0.549333; duration 1214.90588 -> 1215.5649; music segments 11 -> 12;
anchor errs: B030 0.0, B049 +0.669, B078 0.0 (cue), B087.1 0.0 (cue), B095.1 0.0 (cue), B103 -0.455, B106 +0.079;
min_fill_seam 0.264; planted test delta +0.500 exact; validators 0 structural/timing/music/cue/narration errors
(asset-file errors are the staging-asset symlink artifact: compartments 195, scene 293, same class as pre-push).

CLAIMS:
- Cue-anchor support merged into live compiler/tools keeping live-only capabilities (at/as_fill anchors,
  audio streaming, narration-overlap validation): tools/music_fill.py, tools/validate_compartments.py,
  tools/validate_scene.py, system/capture/scene_sequence.py, system/compiler/v2/player.js,
  system/compiler/v2/audio.js. Consumer check: merged music_fill --check PASS on unmodified live (11 segments,
  edits current) before any JSON change.
- JSON decisions only in unit-07.json (B066 lead/tail) + root (duration cache, B078/B087.1/B095.1 cue anchors,
  plan.cue, regenerated music.edits). B087.1/B095.1 cues added because B078-only grid restart misaligned
  downstream anchors (+1.5 s) and split the outro; with them all |err| <= 0.669 and outro 58-74 continuous.
- Live verified by GraphQL: head 7e15b25d, root blob 62073a929f, unit-07 blob a888be28a9.
- Ear check owed by main. Work tree work/cueport-live/ (planted_test.py, push_live.py, val_*.txt).
