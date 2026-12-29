# Direction · Through Unit 9 · R6

[Read the revised passages and picture cues](editorial.md) · [Open the Unit 9 scene guide](release/README.md) · [Inspect the camera and translations](release/filmwork/unit9-build/spec/orbit.json) · [Read the scene measurements](release/checks/visual-story.json)

This is the source change from the Unit 9 R5 checkpoint. The Blender and media archives carry the complete working trees and licensed dependencies. The source here records the changed tools, the map and the handoff. The timed film uses the original 13 concept tips and an illustrative set of 27 language regions with 1,360 additional word arrows. The camera travels around the origin as nine translated pairs pull closer. A second pass of supporting links joins the examples.

## Source layout

The earlier shot repairs are in `open/`, `u56/`, `u7/` and `u8/recipe/`. Run tools against the matching media archive and the source revision in that archive. The Unit 7 migration scripts describe changes relative to its eighth source revision. The delivered Unit 7 archive already includes those changes. To reproduce the full shot from the release package start with its supplied scene. The complete picture and sound sources remain separate from this Git checkout.

The camera and frame audit in `release/continuity.py` checks every actual Unit 9 frame. The labels disappear before the translated phrases replace them. Each highlighted curve is tested against the two moving tips. The end pose, velocity and original 13 endpoints are preserved in `release/exit.json`. A camera looking directly down a cone can show its round base. The separate terminal pin is absent.

The first frame after this film is 24,153 and the next source-score sample is 25,937,862. The five-second continuity reference duplicates the last 150 pictures. Do not append it.

## Assembly

Use the assembled R6 master for continuation. The through-nine master contains 24,152 pictures, 1,280 × 720 progressive, 30 fps and 38,643,200 stereo samples per channel at 48 kHz. For the exact cut points read `proof/R6-Assembly.json`. The viewing file uses a lower video bitrate with the same audio packet sequence. The packaged sound is private.

## Recover one movie

Put all eleven R6 numbered ZIPs in a folder called `volumes`. Copy `volumes09.py` from the first archive or use the copy here. Keep the original numbered files intact. This check streams every member before accepting the assembled hash.

```bash
python3 volumes09.py verify volumes
python3 volumes09.py join volumes restored
sha256sum restored/Direction-Units-01-09-R6.mp4
```

Expected SHA-256 is `f907ae25d299382aade889a73cfd2f227646972f8888c2b36ca7dfd69f35b8d4`.

## Reassemble or edit

Use a new working directory under Linux with Blender 4.3.2, FFmpeg with libx264 and ffprobe, Python 3.12, NumPy and Pillow. Keep prior exports separate. The camera, lighting, linked libraries and audio for individual units are in the accompanying Blender packages.

1. Extract this assembly archive. Extract the Unit 9 picture cache beside it. Run `python3 -B assembly.py unit` to rebuild the standalone from the supplied 18 intervals and exact AAC monitor. To work on the scene, extract the Unit 9 Blender archive into `release/`. Use its README and separate working copy for new picture renders. The interval records in this assembly guard the delivered version.
2. Extract the 03–04 Blender archive beside `assembly.py` so that `open/` is present. Reassemble the prior 24,500-frame R5 master and place it at `audio/Original.mp4`. The full prior master supplies unchanged ranges. Its checksum is in `proof/pre09.json`. The R5 viewing file cannot substitute for that source.
3. Run `python3 -B prepare_rebuild.py check`. For a rebuild using the supplied sound, keep `audio/R6.m4a`. The revised silent segments for Units 5–8 are included. Unit 7 uses its own ninth source revision. The first 1,750 pictures of that unit remain from the prior movie.
4. Run `OPENBLAS_NUM_THREADS=1 python3 -B prepare_rebuild.py render` to render the earlier Cycles regions and verify the pre-09 assembly. This is the long step. The original endpoint shadows are disabled for the first 18 frames of Unit 4. The default replay already implements that fix. The first group of pictures is also checked against the supplied native references.
5. Run `python3 -B assembly.py album encode`. The final duration right before Unit 9 is aligned to the rounded absolute entrance in microseconds. Every packet is tested for timestamps, duration and identity. Picture and sound always start at zero. Then run `python3 -B recheck.py unit joined full` to compare the standalone against the full-quality master and measure the viewing compression.

## Voice work

The separate editorial note contains the spoken changes and matching visual cues. To rebuild the four updated unit mixes, extract the Unit 7 archive here and the Unit 8 archive under `eight/`. Run `OPENBLAS_NUM_THREADS=1 python3 -B prepare_rebuild.py sound`. This uses the private takes, approved material, the Unit 7 stereo bed, Unit 8 isolated narration and the matching local source for the Unit 6 score. The R5 source master must already be in `audio/Original.mp4`. The unit mixes and isolated 7 and 8 narration were regenerated byte-for-byte with this choice of inputs. In a separate scratch copy, `python3 -B dialogue.py` writes the full stereo assembly again. Its first 19,762 AAC packets, including priming, match the prior film. The cumulative film preserves the original continuous score transition into Unit 9.

## What was checked

The source packs include local tests and paths. The proof folder here records the exact render, opening and final joins, source checks, camera motion, audio timing, measured overlap corrections and decoded frame hashes. The separate five-second outgoing excerpt is a continuity reference. Adding it after the complete film would repeat the ending.
