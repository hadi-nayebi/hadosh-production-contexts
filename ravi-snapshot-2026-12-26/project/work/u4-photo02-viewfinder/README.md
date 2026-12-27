# U4-PHOTO02-VIEWFINDER — photo 02 moment already correct; guard fill

Fill: `unit4-build/spec-rows-photo02-fill.json`. Live spec untouched
(build.log and proof.log hash it before and after).

## Census: current state

The moment already exists in the live spec and in the built C2 GEN dump.
Family members 8, corners 4: root B040, counter Tag | 02 with
02 | enamel and Ink | 02 (body 02, DM Mono Regular), and the four
Viewfinder corner curves. Every member runs [[692, 701]], drawn 10
frames, nothing before the B040 words and nothing after the window.
That is the SO-2 story-order fix already applied; no asset is missing
and no new counter is invented. The counter is the existing readout
tag grammar, the same family as the Unit 3 counter (ink body 01,
runs [[2951, 2970]] against flash [[2965, 2976]]).

## Window derivation

B040 words start the window at 692. B040 scale grows from tiny at
f691 through f692 to full 1.0 at f696, the flash frame, held full
through f701 and tiny again at f702. Capture is at 697, the shutter
sample 1115243 lands at shutter_frame 697.026875, and the print
follows the window. Corners and counter therefore read at the frame
edges with 02 top-left through capture and blade close, exactly the
ChatGPT R2 still, and leave before the print.

Grammar: declared camera-relative overlay, Unit 3 precedent. B040
rides the camera as the declared photo apparatus (a viewfinder
belongs to the lens); the print is the world object. No placement
was invented or camera-fitted in this job.

## Fill and proof

Entries 11: guard entries asserting was/was_keys and re-applying the
same runs and B040 scale channels, plus the declaration in
values.photo02_existing. Application on the spec copy changes
0 paths; a drifted base refuses by name instead of silently losing
the moment in the all-Unit-4 build.

From PROJ `python3 work/u4-photo02-viewfinder/build_fill.py` (log
build.log) and from PROJ `python3 work/u4-photo02-viewfinder/proof.py`
(log proof.log), heavy runs under cpulock. Judge problems 0 before
and after apply, per-frame presence exact for every member, built
dump presence [692, 701, 10] for every member, known-bads caught
6 / 6 (early corner, counter held late, missing corner, wrong body,
full scale late, empty fill), hostile refused 4 / 4. PROOF PASS.
Stills at application; no Blender in this job.
