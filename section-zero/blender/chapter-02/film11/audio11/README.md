# Chapter 2 · Continuous soundtrack

The Blender sequence plays **final11/sound/Chapter.flac** from frame 1. The lossless stereo music and mono narration beside it are **Bed.flac** and **Voice.flac**. One picture frame at 30 fps spans 1,600 stereo sample frames at 48 kHz. The complete chapter has 12,470 pictures and 19,952,000 stereo sample frames. The first sample is at zero, and endpoints in the source receipts are exclusive.

The reading is in **Chapter-2.txt**. **Narration.txt** has one paragraph per cue. The 91 entries in **cues.json** give spoken onsets and ends in chapter seconds. Older estimates can differ slightly from the first and last phoneme. The waveform includes head and tail room.

## Change one level

Run from the unpacked package root with Python 3.12, NumPy, SciPy and FFmpeg 7.1 including FFprobe. All operations are offline. The following commands first show the exact interval for the estimate of brick, then save a new mix with that line of narration reduced by 1 dB.

```sh
python audio11/level.py --cue U7.09 --db -1
python audio11/level.py --cue U7.09 --db -1 --out edits/Chapter.flac
```

Use `--track music` or `--track mix` for those targets. The editor reads the original master, extracts only the needed region of each stem and computes its change between the neighboring cues. Up to 80 ms of smooth gain transition falls within each available gap. It writes a full-length lossless copy, decodes it and checks every sample. A JSON receipt beside the copy identifies the edited range. Select a new output name for each test.

The cue editor always starts from the delivered stems. For several narration adjustments, make a copy of **levels.json**. Its voice and bed fields control the respective global gains in dB, and its cues field takes narration gains by ID. For example, the following changes two lines together.

```json
{
  "voice": 0,
  "bed": 0,
  "cues": {"U7.09": -1, "U7.11": -0.5}
}
```

```sh
python audio11/rebuild.py --levels edits/levels.json --out edits/rebuild
```

Audition the chosen mix, check its true peak, and point the existing Blender sound strip at the new Chapter.flac in a working copy. Reload the sound if its filename has stayed the same. Encode the soundtrack once across the whole film. Level changes alone need no new pictures.

## Reproduce the delivered audio

```sh
python voice11/assemble.py
python audio11/rebuild.py --out audio-render
python audio11/verify.py --rebuild
```

The first command regenerates all 22 Unit 7 performances from the selected private working takes. The second creates the three lossless tracks, the full text, the timing sheet and the production receipts. The third checks the delivered chapter against an independent temporary rebuild and prints the results. Omit `--rebuild` for a faster check. Verification does not update the package. Use `--movie PATH` to inspect an MP4 and `--out PATH.json` to save a separate receipt.

Keep the original files and receipts together. The mixer locates the earlier cue sheet and the supplied Workshop.mp3 and Narration.flac under **sound** or **r2/sound**, the previous voice and cues under **final6**, the final listening text under **study11**, and the selected speech files and timing manifest under **voice11**. Source digests are checked before mixing. Alternate encoders and numerical library versions can change low bits. Preserve the original files for archival comparison.

## What the clock preserves

The score is one consecutive interval of the supplied Workshop recording, from sample 2,155,462 through 22,107,462 exclusive. The opening eases in over 180 ms. There is no loop, jump to another position, or restart between units. The release near 3 minutes 33 seconds retains the prior studio room return while the recording continues. The last two seconds follow the original outgoing gain and position. Music and voice are added exactly once, with no clipping.

The original recording supplies all B059–B065 lines, including the pause after “Look at the houseboat.” Some early narration was originally recovered from a combined mix. A few quiet sounds from that older score survived in the voice stem. Seven local frequency masks and five quiet-gap fades reduce those traces without shifting any spoken cue. The source before this treatment remains in the package. The **qa/conform.json** receipt records each treatment and compares each affected line against its source.

The new Unit 7 starts at 172.300 seconds. The question about the mansion leaves 1.600 seconds for a guess. The first words of Unit 8 start at 306.296667 seconds. Its narration is sample-identical to the R6 voice from the preceding quiet gap onward, moved earlier by 554 frames. For a changed performance, refer to **voice11/README.md** and recheck the corresponding visual cues.

## Checks

The separate stem sum matches the lossless master at every sample. The music check decodes the recording independently from sample zero and compares it with the stem in quarter-second windows. It excludes the startup gain, room return and exit gain from that phase test. A complete fresh render checks those sections too.

A 256 kbps AAC encode of the complete master was reviewed in overlapping listening segments including the former seams. The integrated reading was −15.0 LUFS with a true peak of −1.4 dBTP on both the lossless mix and that encode. The narrowest measured margin between active speech and the music under its cue was 24.27 dB. The listening check covered the full program and the soloed transitions. Actual loudspeaker and phone playback can differ.
