# Direction · Unit 9 · Language space

R3 is a Blender source candidate. The previous film and portable archive match [the R2 checkpoint](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/4f26979df857ea69b89b15162397ef8dbc6dc750/section-zero/blender/gen/unit-09). Retain both. The new picture, recorded sound, assembly and viewer package require verification before release.

## Follow the boat

Unit 8's final optical pose, common origin, grid, thirteen concept tips, mean, font, 35 mm lens and arrow profiles open this shot. The inherited English label now travels on its original anchor. The four curves from the linked Unit 5 yacht remain on one physical carrier across all scales. The small pale step keeps its world-space direction. Only its thickness and the visibility of the wire drawing change. The calculator removes English, pauses over the actual step and adds Spanish. The word resolves before its sentence.

The source panel holds the English and Spanish lines in one place. Only the top edge changes with each source. Its colored underlines correspond to pins on the map. The first direction pair moves while its difference remains fixed. Faint samples reveal the range of possible positions. A new observation shares English with the first and introduces French. The next shares French and introduces German. Each additional observation contracts the range. The examples illustrate a simplified representation. Their angles are authored, not measured language distances. The original English line becomes the calculator input. Only previously established links return when the map opens again.

The outgoing picture is still approaching the English mean. Preserve the oblique shaft, boat, neighboring tips and following optical sample. Axis alignment, return to a local English grid and the sphere belong to the following unit.

## Working copy and clock

Use Blender 4.3.2, Python 3.12, NumPy, FFmpeg and ffprobe. Start from a fresh duplicate of the verified R2 production package. Run its verification first. Overlay this folder on the duplicate, keeping all linked assets, local fonts, the common grid, original recordings and music intact. Work outside the protected package. Keep one separate directory for each build and its render cache.

The editable staging rail remains in filmwork/unit9-build/spec/staging.json and camera.json. The output frame count follows timing.json. A timing guide can produce a working picture only. The release verifier refuses that guide.

1. Record one continuous narration. Preserve the raw master privately. For a combined recording, use filmwork/audio/split_session09.py with the measured words and a checked Unit 7 splice. This preserves the original, isolates the Unit 7 pickup at the end and verifies the decoded samples. Keep the original and both lossless parts private.
2. Use filmwork/audio/ingest09.py with the approved cue file, a lossless Unit 9 performance and measured word intervals. Its header describes the inputs. Run filmwork/audio/test_ingest09.py and filmwork/audio/test_session09.py first. Check all foreign terms by ear. Keep B085.1 silent.
3. Overlay the staged filmwork on the working copy. Keep the stage's private folder outside the viewer tree. Run remix.py to check every sample. Rebuild the bed and mix with mix09.py using the original score at its existing offset. Verify the mix again. The recorded clock controls the timing of the source examples and arithmetic. The clock09 module applies a monotone curve to the animation keys. Finish with the original approach speed.
4. Run the scene checks below. Inspect at native size and phone width. Follow the yacht with sound off. Listen across both ends at normal speed. Check sources, name positions, reading time and motion through each handoff. Inspect the full sequence during the trial rotations and word operations.
5. Rebuild the 360-frame bridge with bridge09.py from Unit 8 R7. Supply the independently verified prefix and bridge digests to cumulative_audio.py with --source-sha and --bridge-sha. Use the revised through-8 film with unchanged total frame count and the verified protected segments. Compare the decoded video, AAC prefix and mixed bridge. Reissue the receipts, hashes and archives from the actual outputs.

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

For both joins pass --previous, --joined-sound, --lead and --lead-sound to the assembly command. Use an empty output directory. Test the joined movies with test_join.py, passing --reference with the original verified full-quality through-8 film. The test compares all decoded pictures of Units 1–5 and Unit 8 against their originals and checks that both revised units actually changed. Run the package verifier on a fresh extraction with the matching movie and require a different movie to fail. Keep all review and release receipts specific to that cut.
