# Direction · Computer story review

Build the computer cut from the established computer entrance. The accepted workshop ending remains the origin for the corresponding full-film clock. The new work begins after the twelve-language overview at source frame 8,029 of the computer review. The audio boundary moves five frames earlier into the instrumental gap so the first syllable of the replaced analogy does not enter the new edit. Its visual prefix and earlier language-map narration remain intact.

Read [story-review.md](story-review.md) for the editorial diagnosis and [beat-purpose.json](beat-purpose.json) for the question, action or object each beat passes to its successor. The narrator-ready file contains spoken words only. The source JSON and production guide contain visual cues, checks and performance intentions.

## Registered assets and timing

- Use the previously delivered [computer base through Beat 77](https://drive.google.com/file/d/1exbPCvK-n2CUTQetYknk1HQ6OmHqqqc1/view) for preserved packets and the exact final map frame before the new approach.
- Use the [original workshop master](https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view) for the established score alignment and narration-level reference.
- Unpack the [computer source and score](https://drive.google.com/file/d/1zk5O3uMqicmELlXWhKzVHZHH4N9HS9LD/view) with the [Beat 77 source overlays](https://drive.google.com/file/d/1y_NWLKmOJSdRHycd2TqpwpweOBcjKU9a/view). This supplies the original language layout, base renderer, score and approved geometry.
- The editable package supplies the selected dry narration, prior independent window and river plates, river ambience, CRT mesh, and small workshop photograph. The dictionary and story cards are geometric layers in the scene source. The apex of the original English boat branch carries into the drawing of the dictionary test.
- Native wave samples are tracked in native-voice-samples.json. Use ordinary punctuation. The specified words stay separate from audio directions. For the GPT-3 width line, the first sentence reuses the clearly recorded number from the preceding cut. The second sentence uses the new take. Both are native rate, joined in the pause after the number sentence.

The GPT-2 tokenizer used by GPT-3 was checked on the complete spoken phrase. For “the concept of boatness,” the token IDs are 1169, 3721, 286, 8848, and 1108. The corresponding pieces are “the”, “ concept”, “ of”, “ boat”, and “ness”. The display removes the leading spaces from the individual labels while keeping the token boundaries. The visible angular relationships are authored teaching geometry. The comparison of similar directions and the longer-text output illustrate representation and meaning. They are a teaching model for a text calculator, with the real representation width from [Language Models are Few-Shot Learners, Table 2.1](https://arxiv.org/pdf/2005.14165#page=8).

## Rebuild and verify

Use FFmpeg, FFprobe, GCC, Python, NumPy, SciPy, Pillow, OpenCV, ReportLab and Open Sans fonts. Set PYTHONPATH to the unpacked earlier computer source after applying the Beat 77 overlay. In the archive directory, use absolute paths for the input films.

```sh
for beat in $(seq 74 96); do
  python render_revision.py COMPUTER_BEAT_77.mp4 --beat "$beat" || exit
done
python render_revision.py COMPUTER_BEAT_77.mp4 --master WORKSHOP_ORIGINAL.mp4 --output COMPUTER_STORY_REVIEW.mp4
python verify_story.py COMPUTER_BEAT_77.mp4 COMPUTER_STORY_REVIEW.mp4 Section-Zero-Computer-Story-Narration.txt
python voice_report.py COMPUTER_STORY_REVIEW.timing.json
python audit_mix.py COMPUTER_STORY_REVIEW.mp4 WORKSHOP_ORIGINAL.mp4
```

Rerender the successor when a changed beat leaves any visible actor on the last frame. Check retained audio and video packets independently. Verify the word at both sides of each trim and confirm no stray TTS tail entered the release. Then read the encoded narration as one continuous passage. Each new sentence must pick up something the audience has already seen or answer a question it has a reason to ask. Mark the editorial review open whenever a human listening pass remains pending.
