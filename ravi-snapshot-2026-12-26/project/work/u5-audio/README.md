# U5-AUDIO — Unit 5 GEN audio (evidence)

Builder: `unit5-build/build_u5_audio.py`. From PROJ `render-slot/cpulock --job U5-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit5-build/build_u5_audio.py` → `build.log`; probes from PROJ `~/workspace/tools/audioenv/bin/python3 work/u5-audio/probes.py` → `probes.log`; facts from PROJ `python3 work/u5-audio/facts.py` → `facts.log`.

## Outputs (`unit5-build/audio/`)
`u5-gen-voice.wav`, `u5-gen-music-bed.wav`, `u5-gen.wav` (mix = voice + bed), the per-sample envelope (.npy), `sound.json` (spec layer 7: strips empty, mix block with paths, SHA-256, music run, line-take flag). Proof: `unit5-build/proof/u5-audio.json`, verdict PASS.

## What was built (facts.log, build.log)
- Length 3380 f: the v7A voice (the Unit 5 Hadi watched) plus 17 room-tone inserts, plus_frames 144, from the reviewed `work/u5-gen-inputs/retime.json`. Voice only moves: all 176 word blocks are bit-identical at their new place.
- Music: one continuous run of the clean recording from in_sample 2849864 to out_sample 8257864; only its end extends, by 4.8 s. The v7A envelope was reproduced and proven against the shipped v7A bed (0.998 LSB24), then re-timed with the same inserts by `kit/audio.remap_envelope`, so the duck stays under the moved voice.
- Restart at the 4→5 join (plan P2): 1 s equal-power crossfade from the CURRENT Unit 4 run end, sample 11694735 (Unit 4 retimed, 1950 frames), not the plan's 11713935 (Unit 4 at its old length). No click at the join.
- No sound effects in Unit 5 (no photo taken on screen); none in the bed.
- Loudness -14.7 LUFS, true peak -1.9 dBTP (same as v7A).

## Pause check (build.log)
Every one of the 42 silences was re-measured on the BUILT voice with the pauses.py method and mapped to its v7A row: 30 IN, 10 n/a (head, tail, mid-sentence, the A/B/C slot gaps), 2 KEPT-OVER, each named in the reviewed retime (B049.1 silent lift; "Look closer." beat). The two section turns sit in the idea range.

## Known-bads and probes
8 of 8 known-bads caught by the judge (one sample short, bed edit, music cut, word block moved, wrong in-point, bed not extended, effect in bed, effect in mix). Probes: 21 of 21 PASS (hostile retime shapes each refused by name; insert outside its silence refused; music has no run of 0.5 s blocks below -55 dB longer than one block).

## Flags (not decided here)
- HADI'S CALL: the added line is take A (build-recommended). B/C stay his pick after watching.
- Unit 4 length dependency: the crossfade source is read from `unit4-build/audio/u4-gen-retimed.json` and its SHA is in the proof inputs; if Unit 4's length changes, rerun this builder.
- Unit 6 knock-on (owner: Unit 6 build): Unit 6 music in-point becomes 8257864; with unit6_frames 2346 its run ends at 250.239 s, inside the recording (262.032 s, its own fade starts near the end), slightly past the old plan target.

## Named limits
- Room-tone functions are restated from `unit5-ravi-v2/scripts/build_u5_v7_audio.py` (that script runs at import, so it cannot be imported); same arithmetic, minimum tile lowered to 2 frames because some silences are 9 frames long. Disposition: a kit room-tone function is a between-units job (kit edits would stale Unit 4 audio pins mid-unit).
