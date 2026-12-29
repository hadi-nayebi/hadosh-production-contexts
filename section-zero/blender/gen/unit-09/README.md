# Direction · Unit 9 · Language space

R4 changes the language map in Unit 9. The [R3 checkpoint](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/9ad96b760e89d6ff4698e8490db583e6cd11ded3/section-zero/blender/gen/unit-09) is the base. Retain that release candidate and use a new working directory, cache and output folder. The moving shot and its source stay paired.

## Follow the boat

Unit 8's final optical pose, common origin, grid, thirteen concept tips, mean, font, 35 mm lens and arrow profiles open this shot. The inherited English label now travels on its original anchor. The four curves from the linked Unit 5 yacht remain on one physical carrier across all scales. The small pale step keeps its world-space direction. Only its thickness and the visibility of the wire drawing change. The calculator removes English, pauses over the actual step and adds Spanish. The word resolves before its sentence.

The language map and the concept sphere use the same common origin. Eight word populations have different positions and depths. Each group has five banks of nine narrow arrows. Some fade and return while others remain as spatial landmarks. The empty regions separate neighborhoods. A single spelling with the same meaning can fall between two populations. The examples are Spanish and Portuguese *barco* and English and Dutch *water*. This picture illustrates the lesson. The angles and group sizes are authored examples.

Books, laws, websites and subtitles arrive on their spoken cues under the map. Each curved link carries a translation and joins two example directions. These move closer while retaining their different language identities. The possible locations of the language means narrow as observations accumulate. English and Spanish supply the first example. A new observation shares English with the first and introduces French. The next shares French and introduces German. The first sentence moves into the calculator, and those same links return during the approach to English.

Speech controls each teaching action. A centered eleven-frame average on the retimed camera takes abrupt changes in speech rate out of the camera motion. It preserves the first two samples, final second and continuation sample. The Blender rail test measures the frame-to-frame change in projected velocity of both the fixed English mean and the common origin. The yacht's first trip is checked for backwards movement in the frame. A separate joint check keeps the shaft seated as the English head shrinks on the approach.

The outgoing picture is still approaching the English mean. Preserve the oblique shaft, boat, neighboring tips and following optical sample. Axis alignment, return to a local English grid and the sphere belong to the following unit.

## Rebuild or inspect R4

The portable R4 archive contains the matching scene, its linked resources, timing, sound, entry points and verification records. Start with its README. To reproduce from an existing verified R3 extraction, work in a disposable copy, preserving the original media, speech timing and render marks. Copy only the following generators and specifications from this directory, preserving relative paths.

- `continuity.py`
- `filmwork/kit/{atlas09,passage09,rail09,space09,training09}.py`
- `filmwork/unit9-build/spec/{map,camera}.json`

Run the commands below in that copy. Replace the last script path with the absolute path to the test from this checkout.

```sh
python3 -B run.py build
python3 -B run.py audit
python3 -B run.py export
python3 -B run.py handoff
blender -b --factory-startup --disable-autoexec filmwork/unit9-final/Picture-09-GEN.blend --python-exit-code 1 -P /path/to/r4pack/test_languages09.py
```

The language test checks projected lettering around evaluated curves, active arrow tips, changing word groups, shared bearings and the orbit. The full camera and text audit lives in `continuity.py`. For the R4 assembly use `r4tools/assemble_r4.py`. Use `r4pack/pack.py` for the offline package. A fresh edit needs its own measured range. The two edit ranges in the current example apply to this revision only. The previous end-to-end R3 setup below is retained for reproducing the baseline from its pinned revision.

## Checks before the full build

From this directory, run `python3 test_clock09.py --synthetic` for the timing cases. Run `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P test_rail09.py` for the actual camera rail on four clocks. These checks use no recordings or production artwork. Each camera is saved, reopened and evaluated through one frame beyond the end. Check the full scene with the measured performance before using its continuation.

From filmwork/audio, `python3 split_session09.py "$APPROVED" "$COMBINED" "$MARKS" --template` prepares one blank alignment for the recording and its trailing pickup. Verify the measured times, then use the split command with both edit ticks. The single-unit template in ingest09.py is for a separate take. Start each ingest from staging.json to avoid inheriting speech offsets from a prior edit.

The optional `test_scene09.py` integration test runs entirely in a temporary directory. Its argument is the shared grid fixture folder selected in the workflow. It uses the historical Unit 5 profile meshes and yacht, the GEN grid with test depth rulers, synthetic word timings and silence. It checks the saved scene and rendered pixel ranges. Keep all production dependencies pinned and verify the final scene separately with its actual assets and performance.

For continuous motion checks set `RUN_MOTION_09=1` when running the disposable scene test. It times the first transfer, source list, training observations, calculator and final approach separately at 1280 × 720, 30 fps, glow enabled and four Cycles samples. Each window crosses an interval boundary. The test checks decoded pictures before and after concatenation, restart behavior, two-pass phone encoding, AAC packet identity and extraction of the last 150 pictures. It reports numeric measurements only. The temporary signals, historical library versions and simulated reading cannot establish final playback quality or the cost of the complete film.

The integration test also compresses a temporary scene, extracts it elsewhere and makes the original folder unavailable. It reopens the scene, verifies the outgoing motion, tests a reversible title edit and renders the first frame. A one-byte change to the external mix must fail even when the WAV duration and file size stay correct. Timing files from this study cannot pass the production checks.

## Earlier baseline workflow

The rest of this guide documents the previous sound and media pipeline. For that whole process use the pinned R3 checkout.

## Host and media verification

Set BLENDER to the Blender executable. Run `python3 preflight09.py --destination "$INTERVALS"` on the intended host. Read the free space and memory figures before allocating render batches. These readings describe the machine running the command. Host checks alone do not validate any production files. From this source snapshot, add `--assets "$R2/filmwork"` to verify the original 41 files and their manifest before staging sound. Keep the verified source copy intact. For the two earlier units run `export PATH="$(dirname "$BLENDER"):$PATH"` in the working shell and verify `blender --version` also reports 4.3.2. Those launchers use the plain executable name. Check that `flock` is installed.

From the clean working directory after the split, ingest, stage and mix, run `python3 preflight09.py --destination "$INTERVALS" --inputs "$APPROVED" "$SESSION" "$STAGE09/private"`. SESSION is the split output, and STAGE09 is the separate ingest output. This checks the master, word alignments, pickup, dialogue, linked files, mix and measured frame count. Listen to the recording and both splice points. Retain all private evidence outside the viewer package.

## Optional local listening aid

Use the reviewed versions of auto_marks.py and sound_r3.py from section-zero/blender/gen/unit-10/filmwork/r3 at e7e3fdf654fefb9f93d307f4070f198d3bbe7408. Copy only these two files into a clean helper directory. Their Git blob IDs are checked by listen09.py. Include them with the private tools for a reproducible rebuild. They are never used by Blender or the released film.

Before staging private material, use the isolated CPU environment from the listening job (Python 3.12, NumPy, torch and torchaudio 2.7.1 CPU, FFmpeg). From filmwork/audio, prepare the verified checkpoint once.

```sh
python3 -c 'from listen09 import helpers, Path, sys; helpers(Path(sys.argv[1])).fetch(Path(sys.argv[2]))' "$HELPERS" "$CACHE"
```

On the private host, listen for the year in the combined take. Set HEARD_YEAR to the words actually spoken. Keep the script unchanged. With the network off, run the following.

```sh
python3 listen09.py "$HELPERS" "$APPROVED" "$COMBINED" "$PRIVATE/listening.json" "$CACHE" --year "$HEARD_YEAR"
```

Compare the independent decoding to the recording and listen through the final word of the second section. A forced alignment can assign times to absent words. A tail mismatch can also be a recognition error. Inspect the beginning, both sections, every flagged position, foreign words and the two pickup boundaries. Use the measured template for the edit. The listening file is deliberately incompatible with the edit and cannot approve it. If the year is missing or differently pronounced, skip this aid and use the measured template directly. Do not synthesize a new take based on flags alone.

## Working copy and clock

Use Blender 4.3.2, Python 3.12, NumPy, SciPy for the Unit 7 pickup, Pillow, FFmpeg and ffprobe. Verify the original R2 production package with its own verifier first. Use its directory as R2 and a separate clean source snapshot as the current working directory. Set SOURCE09 to the absolute path of that generator directory. The regression fixtures stay there. Set REVISION to the exact 40-character commit ID checked against the source on GitHub. The staging tool records that ID and hashes the copied files for later comparison. It does not contact GitHub. Keep the originals intact and use absolute paths for inputs and outputs. Keep one separate directory for each build and its render cache.

The editable staging rail remains in filmwork/unit9-build/spec/staging.json and camera.json. The output frame count follows timing.json. A timing guide can produce a working picture only. The release verifier refuses that guide.

1. Reuse the existing continuous performance. Preserve the raw master privately. For a combined recording, use filmwork/audio/split_session09.py with the measured words and a checked Unit 7 splice. This preserves the original, isolates the Unit 7 pickup at the end and verifies the decoded samples. Keep the original and both lossless parts private.
2. Use filmwork/audio/ingest09.py with the approved cue file, a lossless Unit 9 performance and measured word intervals. Its header describes the inputs. Run filmwork/audio/test_ingest09.py and filmwork/audio/test_session09.py first. Check all foreign terms by ear. Keep B085.1 silent.
3. Run `python3 release09.py stage "$R2" "$STAGE09" "$WORK09" --revision "$REVISION"`. This copies the pinned libraries, verified scripts, selected takes, subtitle file and current clock into an unused work directory. The dialogue must reconstruct exactly. Keep the original take, private notes and alignment evidence outside this tree. Change to WORK09. Run `python3 filmwork/audio/mix09.py --source "$SCORE"` to create the new mix from the original score at its existing offset. SCORE can point to the original MP3 or the saved offline Section Zero player HTML. The mixer reads only that player’s embedded score, checks the original SHA-256 and uses a temporary private copy. No player code runs. Run `python3 filmwork/audio/mix09.py --verify` and after encoding repeat with `--film "$OUT/Direction-Unit-09-R3.mp4"`. The recorded clock controls the timing of the source examples and arithmetic. The clock09 module applies a monotone curve to the animation keys. Finish with the original approach speed.
4. Run the scene checks below. Inspect at native size and phone width. Follow the yacht with sound off. Listen across both ends at normal speed. Check sources, name positions, reading time and motion through each handoff. Inspect the full sequence during the trial rotations and word operations.
5. Prepare the revised through-8 master as described below. Rebuild the 360-frame bridge with bridge09.py from Unit 8 R7. Supply the independently verified prefix and bridge digests to cumulative_audio.py with --source-sha and --bridge-sha. Use the revised through-8 film with unchanged total frame count and the verified protected segments. Compare the decoded video, AAC prefix and mixed bridge. Reissue the receipts, hashes and archives from the actual outputs.

```sh
python3 run.py build
python3 run.py audit
python3 run.py export
python3 run.py handoff
python3 run.py edit-test /path/to/unused-edit-test
python3 run.py render /path/to/new-stills 1 2 3
python3 batch09.py /path/to/new-intervals 1 "$(python3 -c "import json; print(json.load(open('filmwork/unit9-build/spec/timing.json'))['frames'])")"
python3 assemble09.py /path/to/new-intervals /path/to/new-output
```

## Word timing and render checks

Run `python3 "$SOURCE09/test_clock09.py" "$APPROVED"` with the approved cue file. It simulates uneven speech and long pauses without generating audio. Inspect the actual take separately. Subtraction begins on “calculate”. The boat direction remains visible on “keep”, and “change” begins the Spanish leg. The last syllable of “language” completes the sum. Let the Spanish sentence remain fully visible for at least 42 frames before the paper appears. Inspect the 2017 date, Google credit and second transfer at their measured words. Follow the same physical idea through both operations at phone width.

A fresh batch records its scene, source, linked assets, mix, timing and render settings. Resume only with the same inputs. Keep render-inputs.json and the interval receipts with their numbered movie segments. The assembler checks the source and each interval again. Use the same GLOW, SIZE and SAMPLES values for rendering and assembly. Each completed still has a matching pose receipt. A restart redraws only missing or mismatched poses and sets aside any interrupted, unpaired interval. A complete pair with a wrong digest stops the job. For a changed scene or performance, rebuild in a separate directory and keep the earlier cache intact.

Set BLENDER to the absolute Blender 4.3.2 executable and run `python3 "$SOURCE09/test_batch09.py"` to check recovery and muxing with three temporary frames. Run `python3 run.py encode` only on a full set of individually verified, full-resolution frames from the same build.

## Revised through-8 master

Use the original 22,106-frame R7 review as the reference. It is a compact encode. Its decoded pictures are the reference for Units 1–5 and Unit 8. Keep the earlier Unit 6 and 7 assembly validators with their original pins. They intentionally reject a new performance. Inspect the new Blender scenes and their boundary poses first. Use the two audited standalone renders as the replacements. Each must start at zero and retain its exact 30 fps clock.

Run the following from this directory. The two audio directories are the original R7 and revised R8 Unit 7 audio-work folders. Keep the new stage outside both. The first command uses only synthetic fixtures.

```sh
python3 "$SOURCE09/test_through08.py"
python3 prepare_through08.py "$REFERENCE" "$SIX" "$SEVEN" "$ORIGINAL" "$REVISED" "$STAGE"
```

The script verifies the original WAVs, cue sheet and score. It checks the retained words, changed lines, unchanged stereo PCM outside those lines and the music underneath. It replaces just the AAC packets covering the changed samples and short guard intervals. It verifies all other packets and the decoded audio on both sides. Listen across each edge of the edit. Check the sequence from patrol to sport and transport, then size, age and speed, before the water example.

The measured Unit 7 R8 pickup uses two AAC encodes of the same guarded PCM, joined at the quiet 72.400-second boundary between the two lines. With a single 320 kb/s patch the original AAC packets survived, but their decoded samples diverged about 0.83 seconds after the edit. The matched rates are specific to this mix and FFmpeg 7.1.6. Both protected samples and packet data must still match exactly. If an encoder change breaks that check, keep the original tracks and reproduce this version before adjusting the encode.

The working file Through08.mp4 and through08.json are created together. Verify the recorded output hash independently, then pass it to cumulative_audio.py. Build and check the new Unit 8 to 9 bridge as above. For the combined picture, use a fresh assembly folder. Pass the unchanged Unit 8 R7 standalone as the lead and the 360-frame bridge WAV including Unit 9 as the lead sound. Use the verified cumulative M4A as the joined sound.

```sh
python3 assemble09.py "$INTERVALS" "$OUT" --previous "$STAGE/Through08.mp4" \
  --joined-sound "$JOINED_SOUND" --lead "$EIGHT" --lead-sound "$BRIDGE"
python3 test_join.py "$STAGE/Through08.mp4" "$OUT/Direction-Unit-09-R3.mp4" \
  "$OUT/Direction-Units-01-09-R3.mp4" "$OUT/Direction-08-into-09-R3.mp4" "$EVIDENCE" \
  --reference "$REFERENCE" --six "$SIX" --seven "$SEVEN" \
  --original "$ORIGINAL" --revised "$REVISED" --lead "$EIGHT"
```

The joined lossless working pictures use one H.264 configuration and retain the decoded 4:2:0 samples. The original standalone Unit 8 hash is checked separately. Review each five-frame strip and the continuous moves at full speed. Compare the inspected renders with the original at the reported defects. A different compression alone will also change pixel hashes.

Use the through-8 and 360-frame bridge hashes from the verified inputs. Run the cumulative audio audit again on the actual full master. A distribution encode requires both audit reports for that same master.

```sh
MASTER="$OUT/Direction-Units-01-09-R3.mp4"
python3 cumulative_audio.py "$STAGE/Through08.mp4" "$BRIDGE" "$MASTER" --verify \
  --source-sha "$THROUGH_SHA" --bridge-sha "$BRIDGE_SHA" > "$EVIDENCE/audio.json"
python3 review09.py "$MASTER" "$EVIDENCE/pictures.json" "$EVIDENCE/audio.json" "$PHONE"
```

The phone copy uses two passes and retains the master AAC. The receipt identifies the twelve lowest luma similarity measurements for visual inspection. Check those frames in motion as well as all marked passages on the final phone copy. Listen through the full movie. Keep master and distribution hashes distinct. Reopen a fresh archive and run the package verifier with its matching film. Require a different film to fail.

## Private source package

Run the following from WORK09 after checking the review. Keep the film folder, evidence directory, phone output directory and fresh ZIP destination outside WORK09.

```sh
python3 release09.py package "$OUT" "$EVIDENCE" "$PHONE" "$ARCHIVE"
```

The packager compares the scene and current inputs with the exact assembly, the checked pictures and packet measurements with the master, and the phone copy with its report. It copies only the listed files, creates a new receipt, hashes every member and opens a separate extraction. It rebuilds the dialogue and checks the mix, reopens the scene, checks the handoff, edits a temporary title, renders frame one and verifies all four films against the receipt. The completed archive remains private. It includes editable voice takes and the matched musical excerpt. Preserve the working documents, raw combined performance and source recording separately. Before delivery, compare the destination bytes and checksums against the inspected files. The technical receipt records the inputs and checks. Human viewing and listening are separate review steps.
