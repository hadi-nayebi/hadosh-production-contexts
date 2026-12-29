# Direction Units 1–8 picture conform

The Unit 9 entrance follows 21,758 frames at 30 fps. The file `pre09.ffconcat` holds 22 source cuts, including references to 9,240 packets from the approved R5 master. Its absolute paths are specific to the machine where it was created. Regenerate the listing after moving the files. Use only its first video stream when adding the new score and narration.

## Inputs

Work in a fresh copy. Put the six Python files in `reels/` and place the following inputs next to that folder.

- `audio/Original.mp4` is the lossless 24,500-frame R5 programme.
- `conform.py`, `open/jobs3.json`, `open/jobs4.json` and `open/Chapter-1/inputs/cadence/unit-03-R5.json` and `unit-04-R5.json` describe the revised poses. Keep the Blender render logs `open/work3.log` and `open/work4.log` and the associated PNG tiles and JSON files in `open/render3/` and `open/render4/`.
- `open/reference/render4/` in the source package, or `u34/fixes/render4/` in the live workspace, holds the 18 corrected PNG and JSON pairs with the hidden endpoint shadows disabled, including enlarged render bounds.
- `u56/Picture-05.mp4` and `u56/Picture-06.mp4` have 2,808 and 2,346 frames respectively.
- `u7/Picture-07-f1751-f3160.mp4` and `u7/final-join.json` cover the replacement from Unit 7 frame 1,751 through 3,160.
- `u8/out/` contains the four MP4 replacements named `00179-00315`, `00821-00914`, `02396-02470` and `02982-03086`. Include each matching `.review.json` receipt.

## Rebuild and verify

Use Python 3.12 with NumPy and Pillow, FFmpeg with libx264 and ffprobe. Start with an empty output directory containing only the scripts. Run the commands from that directory. The encoder waits for all poses and a successful Blender exit for Units 3 and 4.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B reelplan.py
python3 -B validate.py
python3 -B patch04.py
python3 -B validate.py --fixed
python3 -B validate.py --release
python3 -B seams.py
python3 -B splice.py
```

`reelplan.py` uses the helpers in `build.py` to encode the 15 changed or partially retained ranges at lossless QP 0. A retained range beginning inside a GOP is decoded up to the next usable keyframe and stored losslessly. Input ranges in that script use zero-based frame numbers with the end excluded. The original master starts Unit 7 at frame 15,652. The shortened Unit 5 puts the revised Unit 7 at frame 15,304.

`patch04.py` replaces frames 1 through 18 of Unit 4 using the corrected Cycles renders, verifies the YUV values through the first keyframe interval and retains the following 1,712 packets unchanged. The listing selects `unit-04-fixed.mp4`.

`validate.py` decodes each replacement and checks the YUV SHA-256 against the values recorded before encoding. `seams.py` measures luma and chroma on each side of the 21 cuts. Its numeric keys identify the first frame after a cut, counted from zero. `splice.py` checks source identity, timestamps, frame order and the SHA-256 of every video packet against its source. It regenerates both `pre09.ffconcat` and `pre09.json`. Use global `-copyts`, open the listing with `-f concat -safe 0 -auto_convert 0` and select `-map 0:v:0`. The retained R5 AAC primer starts 1,024 samples before frame zero. The default input time shift would move the new picture 1,920 ticks late at 90 kHz. The short mux test confirms both video and an independent 48 kHz audio input start at zero. These scripts leave the sound assembly and the Unit 9 picture to the final programme conform.
