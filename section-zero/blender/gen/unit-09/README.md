# Direction • Unit 9 • Language space

The camera starts at the English boat in the preceding unit, takes the pale step to Spanish and pulls back into a sphere of languages. Thirteen bearings have 700 outer word directions. Six independently animated banks per language follow irregular footprints, with small groups beyond the main population. The bearings illustrate a way of thinking about language. Their angles and populations carry no statistical or geographic meaning.

## Follow a word

The English group keeps the incoming thirteen tips, including their original colors and neighbors. The supporting banks grow around those same objects. Spanish and Portuguese share a ray for *barco*. English and Dutch share one for *water*. Their neighbors take turns tracing an arc to the same point. A sequence of labels lets the other regions appear as the camera moves.

For each sentence pair, a bend connects two physical arrowheads. The label rides the middle of the strand. Both ends move inward relative to their traces. With only one pair, the language directions can still move together. The next examples connect English to French and French to German, progressively reducing that freedom.

The calculator removes English, keeps the pale step and adds Spanish. Once the sentence is complete, the camera returns through the same field to the yacht. The camera remains oblique at the final picture.

## Work from R5

Use the [R5 build and verification guide](r5pack/README.md) with the matching editable package. The standalone runs for 2,394 frames at 30 fps. The cumulative clock is 24,500 frames. The next picture is frame 24,501. The 48 kHz score continues at sample 25,937,862. The separate five-second lead is a review duplicate of the ending.

The working picture and shared input signatures live under `filmwork/`. The R5 package places the files in `r5pack/` beside `run.py` and uses the packet utilities from `r4tools/assemble_r4.py` in that same directory. Run `python3 -B r5pack/check_source.py /path/to/extracted-package` to compare an extracted release with this checkout before editing. Keep the numbered packages separate. The [R4 source checkpoint](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/7705fc84479c4aecc9c9ca859ec03566ab29a31f/section-zero/blender/gen/unit-09) preserves the earlier clock and its own tests.

## Check the change

The animation is authored independently of the measured speech clock. `test_clock09.py --synthetic` tests 120 alternate timing patterns, including the spacing between the spoken examples and the sentence break before the camera returns. `test_rail09.py` reopens the camera in Blender and checks velocity, angular steps and the outgoing samples at four timings.

The actual shot needs additional checks. The motion probe measures both angle and screen distance at 420 pixels wide. A change that closes the angle but spreads the tips on screen fails the test. The return probe counts all thirteen inherited arrowheads at every sampled frame. The release verifier compares evaluated curve endpoints, original active transforms, score clock, native RGB rebuilds and film digests. Run the original synthetic and delivery tests in the matching checkout for each version.

The branch carries source and tests. Recordings, production media and private review material remain separate.

Two reading checks measure the dim ends of label fades and project animated arrowheads against the actual type. The Azerbaijani name leaves before the Turkish name enters. The English and Spanish labels move clear of their growing banks. The [interval verifier](r5pack/reuse09.py) compares the two R5 builds, unaffected animation, geometry, the first and last picture of every retained interval and the retained movie hashes. The separate package verifier checks reconstructed pictures, audio and all 18 ordered reels.
