# Direction · Text calculator

**Rendered through Beat 87.** The [finished beat map](text-calculator-finished.md) and [current handoff](next-session.md) supersede the beat proposals below.

The calculator is the final passage inside the computer. It recalls the boat direction from the workshop and turns that direction into something the viewer can recognize across different pieces of text. The river begins Attention.

## Review renders

For review, render from the computer entrance at assembly frame 9137 (5:04.567 at 30 fps) through the latest Direction beat. Append new beats to this section and start the review clock at zero at the entrance. The workshop remains a separate section for final assembly. After the exit, start a separate river review section. Assemble the sections when the video is ready for a complete review.

## Current increment

Beat 77 starts at 4:49.733 on the computer-section clock (9:54.300 in assembly) on the settled twelve-language chart. Follow English back into its local map, hold its boatness arrow, and read “the concept of boatness” as a single phrase. The four small wire spheres introduce authored word cues, in order, beneath the intact phrase. They carry fixed, distinct orientations and hues. Beat 78 will show the actual token pieces and their own symbols. Keep the phrase and the boatness arrow visible early enough for the viewer to see what the symbols will represent.

Three prior passages have new narration on the existing timing. Beat 49 names an imagined perpendicular direction and describes the shared travel the camera reveals. Beats 67b and 68 give the training idea a spoken landing and a visible return to the grouping. For that seam, check the preceding cluster shot, the last word of the callback, the hold, the first cue of the next grouping and its handoff into patrol. Beats 70 and 71 make the change from grouping concepts to comparing languages audible.

The continuation script accepts the previous full review, the locked workshop master and the accompanying takes folder. Apply the source changes to the editable computer-passage package before running it.

```shell
python continue_direction.py previous-full-review.mp4 workshop-master.mp4 takes Section-Zero-Direction-through-Beat-77.mp4
```

The numbered take WAVs and take-timing.json live with the Drive media. The takes use the established Chatterbox voice recipe. The rendered narration timings use the seven-second lead-in reference from the existing section timing file. Add 297.566667 seconds to obtain full-film times. Beat 77 ends at 4:58.733 on the computer-section clock (10:03.300 in assembly).

## Remaining beats for sequential review

| Beat candidate | Viewer action | Why it belongs here |
| --- | --- | --- |
| 78 · Text pieces | Split the same visible phrase into the five pieces of cl100k_base. Its segments are `the`, ` concept`, ` of`, ` boat`, `ness`. Keep the first three in place. Split the last word and unfold separate symbols under its two pieces. | Uses the number-as-name idea from the opening and introduces what receives a starting vector. |
| 79 · Phrase direction | Let the five symbols feed a single summary arrow on a compact working view of the existing English map. Let the arrow end close to the recognizable boatness direction. | Uses the visual action already taught by the houseboat displacement. This combination represents meaning within the existing space. It does not add a dimension. |
| 80 · Definition | Try an authored dictionary-style definition, “a vessel made to travel on water.” Reveal the line together and give its result a second trace close to boatness. | Different pieces of text can express a similar idea. A short definition is the second input that earns this inference. |
| 81 · Sentence | Read “The small vessel carried us across the lake.” Let the main direction land near boatness while the scene details draw the result slightly to one side. Name the text calculator here. | The viewer has now seen both what stays familiar and what changes when words work together. |
| 82 · Paragraph and book | Nest two or three sentence units into a paragraph. Compress a few paragraph or chapter units into a book about boats. Keep the same visual operation and reuse the boat direction as a reference. | A chosen summary can represent a larger passage. Finer distinctions are still present in the text and its contextual token representations. |
| 83 · The river | Let the calculator pose the unresolved question of which pieces should matter most. Return toward the workshop window and reveal the canoe scene outside. | Hands a question, and a familiar vessel, to Attention. Reserve both bank sentences and “muddy…” for their established sections. |

A wire-sphere arrow is a teaching symbol. The authored arrow combinations and distances illustrate a contextual calculation and a chosen representation of a passage. They are neither measured embeddings nor a claim that raw token vectors add to a single canonical meaning. Retain order and contextual weighting as questions the next section will demonstrate. In later narration, distinguish Attention computing contextual representations during a forward pass from next-token prediction during training and the resulting updates to model parameters.

Add and verify each beat in order. Review the decoded entrance, the action on the spoken cue, the readable hold, the outgoing frame, and the matching voice from the encoded mix before beginning the following beat.
