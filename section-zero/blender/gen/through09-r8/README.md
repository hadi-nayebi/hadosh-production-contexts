# Direction · Unit 9 · Closing invitation

The narrator ends with “Let’s see what else we can calculate in English.” The camera is already returning to the English word for boat. Keeping the invitation in the first person gives the viewer a part in the next calculation.

This revision follows [the R7 orbit and original picture source](../through09-r7/). It preserves the 79.80-second shot, the music, every earlier word and all 24,152 pictures of the joined film. Unit 9 occupies frames 21,759–24,152. The camera continues moving at the boundary. The next shot starts on frame 24,153, after 38,643,200 stereo samples at 48 kHz.

## Editable source

The files in `release` record the R8 changes in the corresponding Unit 9 production tree. The synced Blender scene, linked libraries and sound assets travel in the separate production package. Use that complete tree for a rebuild. The approved text, timing, script for the closing take, caption break, mix automation and camera anchor all change together. The caption file is optional. There is no burned-in narration.

In the unpacked R8 scene directory, run the following checks with Blender 4.3.2, Python 3.11 or later, NumPy and FFmpeg. The comparison command also needs the previous unpacked scene directory.

```sh
python3 -B filmwork/audio/test_pacing09.py --r7 ../R7
python3 -B filmwork/audio/mix09.py --verify --film ../Direction-Unit-09-R8.mp4
python3 -B run.py audit
python3 -B run.py handoff
```

The camera now keys off “Let’s” at frame 2,296. Updating this word leaves every timing knot in place. The musical release stays on the picture clock. The pacing check rejects changes to the first 28 caption blocks, earlier words or recordings, preceding mix samples and score automation. The scene checks continue to test one bilingual example at a time and the outgoing poses.

## Check a film

Run these commands from this source folder with the relevant films available. The identity check compares the entire movie digest and probes both track clocks. The compact delivery archives carry the material used by the separate picture and assembly restore scripts.

```sh
python3 verify.py --film Direction-Unit-09-R8.mp4 --kind solo
python3 verify.py --film Direction-Units-01-09-R8-Review.mp4 --kind review
python3 verify.py --film Direction-Units-01-09-R8.mp4 --kind master
```

The independent picture restore script goes beside the 18 intervals and matching AAC track in the picture kit. The scripts in `post` go beside the assembly manifest, audio and movie updates in the assembly kit. Keep the R7 master volumes available for recovery. The new full-quality master was restored and compared byte for byte. No subsequent unit is part of this cut.
