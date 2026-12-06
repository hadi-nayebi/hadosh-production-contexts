"""Build the applied, time-indexed review ledger from the actual opening and scene data."""
import argparse
import csv
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent
FIXES={
78:[
("The original sequence started by explaining tokenization.","Open with the alternative definition and let the audience guess its direction."),
("The reference meant little before the new phrase appeared.","Hold the established English boatness ray during the question."),
("The fan crossed the input strip on the first review.","Shade the lower shaft behind the definition, then raise the word and symbol contrast."),
("The whole phrase appeared without a direction glyph for each word.","Place seven registered wire spheres under the seven definition words."),
("The question ended without a visual place to wait.","Hold on the unanswered endpoint with a restrained pulse.")],
79:[
("The narration did not clearly return from the definition to the original phrase.","Name the original phrase in the spoken transition and preserve the full release on “direction.”"),
("The map was repeated as a second floating image.","Settle into the same registered boatness ray on the right of the working diagram."),
("The input symbols were too quiet at phone size.","Scale the four original symbols up and align them to separate word glyphs."),
("The initial direction idea could be read as a line of decoration.","Sweep the light across the existing symbols on the wire-sphere explanation.")],
80:[
("The suffix reveal could be mistaken for a change of example.","Keep the first three words and their adjacent symbols attached while the last word opens."),
("The two token arcs arrived together.","Phase the boat split and the four-letter suffix in two quick motions."),
("The crossfade produced doubled letters.","Fade the original boatness glyph before the boat token reaches full opacity."),
("The split lost its relationship to the written word.","Keep a bracket around exactly the boat and ness pieces."),
("The two resulting pieces lacked stable identities.","Use different sphere arrows and reuse those orientations at the next scale.")],
81:[
("The previous film went from tokens to phrase with no composite-word step.","Add a full spoken and animated boat + ness worked example."),
("The input tokens vanished as soon as their output appeared.","Keep both tokens and both symbols present through the transfer."),
("The symbol beneath a combined word could disagree with the result ray.","Set the result sphere orientation and tint from the visible phrase direction."),
("The single combined word appeared without an explanation of order.","Keep the two input locations fixed left to right and release their two light paths in that order.")],
82:[
("The text calculator was named before the phrase calculation had settled.","Give all five tokens a complete phrase-sized calculation before introducing the name."),
("The input pieces were hard to track during combination.","Assign each token its own motion path and source color, then converge those paths at a shared origin."),
("The phrase's visual outcome could look like a separate example.","Keep the whole phrase directly below its source pieces after the result grows."),
("The phrase summary symbol looked unrelated to its output.","Make the wire-sphere arrow match the angle and color of the visible result.")],
83:[
("The definition originally appeared as largely independent plain text.","Bring the question back with the same seven words and their original seven symbols."),
("The previous result was cleared before the second expression arrived.","Keep the phrase, its direction sphere, and its reference ray visible above the definition."),
("A line seemed to appear before its constituent words had contributed.","Delay the direction result into the next answer beat after the source paths arrive."),
("The visual transfer was difficult to follow.","Stage the seven colored route starts and pulse the common destination at arrival.")],
84:[
("The prior definition arrow looked arbitrarily offset.","Use neighboring endpoints off the same origin for phrase, definition and the boatness reference."),
("The comparison could imply exact vector equality.","Show the two separately colored tips and use narration about nearly the same direction."),
("The new definition's wire sphere did not align with the map.","Derive its arrow orientation from the definition ray."),
("There was little time to read why the example mattered.","Resolve the question in its own beat and hold the aligned comparison after the sentence.")],
85:[
("The old cut tested only one pair of related forms.","Introduce the nearby wording that changes the meaning to a container."),
("Similar spelling could be confused with similar meaning.","Keep vessel and water lit on successive spoken cues while the result turns away."),
("The alternative result might look like a camera movement.","Keep the boatness ray fixed and aim a new color toward container."),
("The counterexample could reuse symbols inconsistently.","Re-use the same initial direction glyphs for the unchanged pieces.")],
86:[
("Training appeared earlier as a brief callback and then disappeared.","Add a dedicated spoken connection between patterns in training text and related directions."),
("The animation could be read as selecting the next word.","Use only two complete expressions and direction trajectories in this lesson."),
("The geometry did not show similar language settling near a common idea.","Ease three explanatory trajectories toward the already established neighborhood."),
("The source strings lost their direction symbols when shown together.","Preserve all four phrase-piece symbols and all seven definition-piece symbols during the example.")],
87:[
("The sentence originally entered as plain typeset copy.","Stage each word with its own reusable direction sphere across two readable rows."),
("The action detail did not have enough room.","Reveal the across-the-lake row separately on the crossing clause."),
("The result looked unrelated to the preceding definition.","Hold the definition ray faintly while the crossing result arrives from the same origin."),
("The underlying event might be skipped by a quick viewer.","Use a distinct second transfer color for the crossing words and a settling hold for their result.")],
88:[
("A paragraph was presented as three sentences with little visual continuity.","Keep the same crossing sentence as its middle unit and use departure and arrival on either side."),
("There were no direction symbols for the sentences being combined.","Give each sentence its own sphere underneath the line."),
("The long text needed more room to read.","Separate all three rows vertically and reserve their route lanes on the right."),
("The paragraph result looked preassigned.","Wait until the third sentence's light reaches the origin before growing the paragraph ray.")],
89:[
("The original jump from paragraph to book omitted chapters.","Add a separate chapter beat between paragraph and book."),
("Paragraphs were hard to distinguish as independent input objects.","Give dock, crossing and shore separate layered page objects."),
("The new scale lacked an input and output direction comparison.","Attach a symbol to each paragraph and a direction-aligned result sphere beneath their bracket."),
("The page pile did not visually combine into a summary.","Link the three objects to the map in sequence before growing the chapter ray.")],
90:[
("Chapters did not get their own symbols in the previous book beat.","Show three distinct chapters with their own directions."),
("The book example could be mistaken for a duplicate of the paragraph.","Use lake, coastal and river chapter subjects to widen the shared boat theme."),
("The overall book direction looked unconnected to its chapters.","Keep the chapter ray faintly and show a color-coded book result after three transfers."),
("The direction glyph was lost once a book appeared.","Keep a combined book sphere under the group, aligned with the visible book ray.")],
91:[
("The old label arrived before enough demonstrated outcomes.","Name the text calculator after the token through book sequence."),
("The summary omitted the composite word and chapter scales.","Show seven named scales with independent input symbols and seven results."),
("The first review packed four long labels into the same row.","Use two rows so Sentence, Paragraph and Chapter have room."),
("The summary directions could look like one automatic sum.","Give each scale a color-matched transfer, visible sphere and its own result angle."),
("The story needed a settled conclusion before turning toward model width.","Let “together” finish cleanly, then hold the full seven-scale comparison before recalling the tray.")],
92:[
("The physical workshop axes were not recalled at the dimensionality reveal.","Bring back the verified second workshop photograph."),
("A different local origin could be understood as a new dimension.","Move from an old origin marker to a new viewing origin while keeping the same three directions."),
("The axis explanation had no visible independent anchors.","Use a separate orientation and cue for size, history and speed."),
("The move from the old view to the numerical example was abrupt.","Keep the three-axis frame long enough to survive into the next reveal.")],
93:[
("The earlier narration omitted the scale of GPT-3.","Name the largest GPT-3 and explicitly say twelve thousand two hundred eighty-eight dimensions."),
("The number could be confused with parameter count or model count.","Pair it with numbers per text position in narration and label it dimensions."),
("A number on its own offered little physical sense of quantity.","Draw 128 by 96 individually placed coordinate marks, exactly 12,288."),
("The first revision went to black before the count appeared.","Hold the preceding axes until the number and marks begin to appear together.")],
94:[
("The coordinate grid was not linked back to the arrows.","Keep the valid grid beside the boatness neighborhood as one view of a larger space."),
("The first exit review clipped the number while baking the whole plate into a zoom.","Move numerals, labels, marks and concept rays as independent layers."),
("The previous draft briefly duplicated the number during the transition.","Use one live number throughout the repositioning."),
("The count was beginning to read as decorative particles.","Name each mark as a coordinate slot and maintain a regular, inspectable field.")],
95:[
("The previous CRT retreat shrank the entire screen into a dot with no map left.","Keep both the 12,288 field and the direction map as a registered glass texture."),
("The first new exit clipped the texture on entry.","Match the opening camera distance to the screen's measured width and let the glass fill the frame."),
("The room stayed soft with the tabletop dominating the shot.","Use a sharp workshop wall and open window from the moment the CRT housing comes into view."),
("The camera change could make the cabinet appear detached.","Retain the evaluated CRT and keyboard geometry and a contact shadow."),
("The map needed one reminder of the next question.","Close the calculator with the role of nearby words and defer the full Attention lesson.")],
96:[
("The older film zoomed toward a blurry wall and then cut to an exterior.","Place the same live river inside the open aperture on both sides of the crossing."),
("The window aperture did not have an independent trajectory.","Project the shutter frame and open aperture with a separate near-plane camera transform."),
("The exterior seemed glued to the moving workshop backdrop.","Use far-plane parallax so the river advances differently from the sill."),
("The window graphic could linger over the river after the crossing.","Carry its edges past the frame before finishing outdoors."),
("Water was visually static or risked moving the canoe with it.","Deform only the open-water reflection mask while the canoe and earth stay fixed."),
("The room-to-river sound needed a physical transition.","Fade down the score as the river ambience becomes audible across the open window."),
("The cut risked running into the first Attention explanation.","Hold on the river and leave the word bank as the upcoming example.")]
}


def stamp(sec):
    ms=round(sec*1000)
    return f"{ms//60000}:{ms%60000/1000:06.3f}"


def rows(timing):
    output=[]
    for line in json.loads((BASE/"opening-cues.json").read_text()):
        subject=line["name"].replace("-"," ")
        issue=f"{subject.capitalize()} needed a clearer visual cue in the original shot."
        change=(f"Applied a localized {line['treatment']} envelope around the existing subject "
                f"at x {line['center'][0]}, y {line['center'][1]}, with a {line['rise']:.2f}s rise "
                f"and {line['release']:.2f}s release.")
        output.append([line["id"],"Workshop",stamp(line["peak"]),issue,change,"opening-cues.json"])
    for line in json.loads((BASE/"opening-camera-cues.json").read_text()):
        issue=f"{line['name']} needed a less compressed transition."
        a,b=line["anchors"][0][0],line["anchors"][-1][0]
        change=f"Eased only the original camera footage within {stamp(a)}–{stamp(b)} and kept the sound, boundary and frame count."
        output.append([line["id"],"Workshop",stamp(a),issue,change,"opening-camera-cues.json"])
    for ident,t,kind in (("WF01",205.30,"plane photograph"),("WF02",261.77,"speed photograph")):
        output.append([ident,"Workshop",stamp(t),"The flash shoulder was broad and bright.",
                       f"Softened the near-white peaks around the {kind} shutter while retaining the existing flash and sound.",
                       "workshop_polish.py"])
    for line in json.loads((BASE/"opening-audio-cues.json").read_text()):
        output.append([line["id"],"Workshop",stamp(line["start"]),
                       f"The stereo bed crowded this passage. {line['name']}.",
                       f"Reduced stereo side energy by up to {round(line['attenuation']*100)} percent until "
                       f"{stamp(line['end'])}, with the original centered waveform and cadence intact before encode.",
                       "opening-audio-cues.json"])
    for beat,notes in FIXES.items():
        for i,(problem,change) in enumerate(notes,1):
            output.append([f"D{beat}.{i}","Computer",stamp(8962/30+timing[str(beat)]["offset"]),
                           problem,change,"conceptual_scenes.py" if beat<95 else "open_window.py"])
    for beat,row in timing.items():
        if "earlier_seconds" in row:
            cut=row["earlier_seconds"]-row["seconds"]
            output.append([f"DP{beat}","Computer",stamp(8962/30+row["offset"]),
                           "The first revised render held after the animation and speech had settled.",
                           f"Shortened the first revised hold by {cut:.2f} seconds and kept the full take and completed result.",
                           "calculator-revision-timeline.json"])
    return output


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("timing",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    timing=json.loads(args.timing.read_text())
    data=rows(timing)
    with args.output.open("w",newline="",encoding="utf-8") as handle:
        out=csv.writer(handle)
        out.writerow(["Change ID","Section","Time","Problem or opportunity","Applied change","Source"])
        out.writerows(data)
    print(len(data),"individually indexed changes")


if __name__=="__main__":
    main()
