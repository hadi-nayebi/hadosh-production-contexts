# Direction • Unit 9 R5 • Language space

Open `filmwork/unit9-final/Picture-09-GEN.blend` in Blender 4.3.2. Start on frame 1 with audio enabled. Keep the two directories above the Blender file intact. The scene carries a synced, packed stereo mix. It uses a single perspective camera and links the shared grid, concept profiles and wire yacht by relative paths. Each language, sentence pair and named boat part has its own object or collection.

This is the private editable source for the 2,394-frame cut. Keep the recordings, manifests and interim renders private. Use the separate viewer snapshot for a clean editable picture with the synced mix. Publication and redistribution remain subject to the author’s approval and existing asset licenses.

## Check this copy

Use Python 3.11 or newer, NumPy, SciPy, Pillow, Blender 4.3.2, FFmpeg and ffprobe with libx264. The release used FFmpeg 7.1.6. Use a fresh directory for each output. Run from the folder containing this file.

```bash
sha256sum -c SHA256SUMS
python3 -B verify.py --film ../Direction-Unit-09-R5.mp4
python3 -B verify.py --film ../Direction-Units-01-09-R5.mp4 --cache ../cache
python3 -B run.py audit
python3 -B run.py handoff
python3 -B run.py edit-test ../isolated-title
python3 -B filmwork/audio/remix.py
python3 -B filmwork/audio/test_pacing09.py
```

The second movie command takes the restored master. The other viewing file is `Direction-Units-01-09-R5-Review.mp4`. The first part of the split master includes `volumes09.py`, also available here. Put every part of one matching set in a single directory. Leave the individual ZIP files intact. Use the master SHA-256 from the delivery manifest.

```bash
python3 -B volumes09.py join ../parts ../restored --sha256 "$MASTER_SHA256"
```

## Find a change

Times are local to this unit. A one-based picture starts at (frame − 1) / 30 seconds. The unit starts at joined frame 22,107. Cues and words in `filmwork/unit9-build/spec/timing.json` give the measured performance. `render.json` carries the matching frame markers. `staging.json` and the authored seconds in the rig files are the original 2,700-frame design clock, mapped onto 2,394 pictures once by `clock09.py`. Do not trim the design clock to the output duration.

| Local picture | Action | Source in filmwork |
| --- | --- | --- |
| 1–288 | Follow the pale meaning step through the common origin into Spanish | kit/arrival09.py, kit/passage09.py |
| 465–789 | Expand the English group, shared spelling and named regions | kit/atlas09.py, unit9-build/spec/map.json |
| 873–914 | First two sentence tips close | kit/training09.py, unit9-build/spec/examples.json |
| 1,283–1,376 | Add French, then German | kit/training09.py |
| 1,724–1,900 | Remove English, keep the meaning and add Spanish | kit/calculator09.py |
| 2,080–2,394 | Return to the original 13 and the yacht | kit/traveller09.py, unit9-build/spec/camera.json |

Edit the smallest relevant rig or specification in a working copy. A direct Blender edit remains in that file when saved under a new name. A scene rebuild regenerates the Blender file from its scripts. Incorporate durable changes into those scripts or data before rebuilding. A changed timing, score, camera or shot invalidates the affected receipts. The release verifier is deliberately pinned to the exact delivered R5. Retain it for regression tests.

## Render and rebuild

Run these in a disposable copy. Keep the untouched release available. The first command rebuilds the scene. Export verifies the optical path, the three constraints, letter clearance, anchors and calculator, and writes the exit record. A quick proof can render a single frame with the same renderer. A clean release uses all 18 intervals in order.

```bash
export SIZE=100 SAMPLES=4 GLOW=1 THREADS=8 OPENBLAS_NUM_THREADS=1
python3 -B run.py build
python3 -B run.py audit
python3 -B run.py export
python3 -B run.py render ../poses 873 914 1320 1376 2296 2394
python3 -B batch09.py ../fresh-cache 1 2394
```

To inspect the exact delivered version without changing the editorial content, `python3 -B verify.py --prove` exercises a separate build and compares native decoded RGB samples. Run proof in a work copy because it writes fresh reports. The language tests run via Blender.

```bash
B=filmwork/unit9-final/Picture-09-GEN.blend
blender -b --factory-startup --disable-autoexec "$B" --python-exit-code 1 -P test_languages09.py
blender -b --factory-startup --disable-autoexec "$B" --python-exit-code 1 -P inspect09.py -- ../motion.json
```

## Reassemble the complete cut

The full-quality source through Unit 8 is a 22,106-frame stream copy. Its SHA-256 is `8ff4b507ab0f74128203fec4700d986ac9305ad982140ca9a4960980b844dfcc`. Recover it from the preserved R4 production master with the private R5 input kit. Use the original Unit 8 R7 audio directory for the 360-frame score bridge. The old compressed review supplies only the untouched review prefix. The master always uses the protected full-quality source. Rendering settings, input digests and every interval hash must match. `assemble_r4.py` supplies the existing packet readers and compression utilities. Use the R5 entry point below for assembly.

```bash
python3 -B assemble_r5.py --reels ../cache --prefix ../Through08.mp4 \
  --audio08 ../unit08/filmwork/audio --phone04 ../Direction-Units-01-09-R4-Review.mp4 \
  --out ../assembled
python3 -B test_join.py --r5 ../Through08.mp4 ../assembled ../join-audit
python3 -B export_r5.py --films ../assembled --out ../next
python3 -B export_r5.py --films ../assembled --out ../next --verify
```

Use `--unit ../Direction-Unit-09-R5.mp4` in place of `--reels ../cache` to reassemble from the delivered standalone. Keep the 150-frame lead for transition review only. The final 24,500-frame film already contains those pictures. Continue on frame 24,501 and score sample 25,937,862 (zero based, 48 kHz). The final camera approaches English obliquely. Preserve that velocity on the next frame.

## Reproduce the lettering checks

The outgoing Azerbaijani name clears before the Turkish name appears. This fade change affects frames 613–634. A separate set of adjustments keeps the lettering outside moving tips. In `filmwork/unit9-build/spec/map.json`, each `optical_trims` row gives a recorded picture number followed by horizontal and downward offsets in native pixels. The builder applies these last to the named text and its shade. Change the rows in the working copy if the performance clock changes. Never move a language to fix a label.

The checks compare the edges of fading names down to 4.5 percent opacity. They also project the actual vertices of visible word heads against the reading bounds of the named languages, shared terms and local examples. This catches a moving tip that passes through a word while every other word is clear.

For ordinary reconstruction, use the complete 18-interval cache or render all 2,394 pictures from the final scene. No R4 pictures enter the new unit. For the interval audit, the separate evidence kit includes the trial map, builder, native scene and earlier interval records. The final pass rendered all of frames 406–1,350 and 2,161–2,394 again. The remaining nine streams came from the same R5 shot after checking the input signatures, verified clock, all unaffected animation curves, geometry, first and last pictures of every retained interval and hashes of the retained streams. See `reuse09.py` and the inspection kit.
