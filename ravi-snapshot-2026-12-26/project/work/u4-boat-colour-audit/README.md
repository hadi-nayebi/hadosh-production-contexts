# U4-BOAT-COLOUR-AUDIT — evidence

Read-only prep the first Unit 4 build consumes. No Blender, spec, pins or
delivery touched. Reproduce (cwd PROJ):
the audit script's known-bad mode → known-bad.log; its census mode
→ run.log + materials.csv (224 rows) + beats.csv (13 rows). Re-run
CSV diff-empty; log diff is the csv path line only (rerun.log).

## Sources (primary, re-derived)
- `unit4-build/dump/dump-v3.json` — every material and object.
- The dump channel file's look channels — animated Body node
  colour per material per frame (linear, converted to sRGB hex).
  Material diffuse is not the rendered colour (edge diffuse is
  orange-brown, Body is grey/honey) and object colour is white on
  every boat key: both named, not judged.
- Beat onsets `unit4-ravi-v2/work/audio/u4-v2.json`; discussed boats
  from the locked beat texts, basis words in beats.csv.
- Standard: section_zero_standards Labels (Hadi Dec 23 2026) +
  kit/style.py LABEL_ROLES. Focus honey #B16D19, context grey #857D70,
  ink #231A12, card cream #F5E7C9, reserved axes size #00595B,
  time #132B39, speed #5B2A86.
- Reference: locked Unit 3 GEN C1 dump settled canoe edge #857D70,
  ink #231A12, tablet #F5E7C9 (run.log U3-REFERENCE, 842 frames).

## Known-bad first
Planted discussed boat in size teal and in speed violet FAIL
(reserved axis colour); planted per-boat colour #00615D FAIL; case
variant classified boat-map; extra member and boat-object material
outside the anchored pattern refused by name; planted discussed boat
left in context and planted background boat in focus FAIL at beat
level; reference focus/context/ink/tablet rows PASS. KNOWN-BAD PASS.

## Census
Materials 224, rows 224, difference 0. Categories: boat-map 54,
fleet-model 12, other 158 (named unjudged: no boat-named object uses
them, no boat word; cross-checked both directions, boat-object
materials 66 = boat-map 54 + fleet-model 12). Boat-map verdicts
PASS 54, FAIL 0: no boat edge/line/ink/tablet ever carries a reserved
axis colour or an off-role colour on any frame; ink is #231A12 on
every frame; edge/line are only focus, context, or the linear
transition between them. Bounce node equals Body except the two glow
line materials, brighter on 11 frames f1061-1071 (glow pulse, named).

## Focus story (edge)
Only speedboat, houseboat and cutter ever take the focus colour;
the other ten boats are context on every frame. Speedboat focus
f1-521, houseboat f1-521 and f938-1962, cutter f938-1962, transition
f904-937. Beat verdicts PASS 4, FAIL 7, NAMED 2. The FAILs are one
mechanism: a focus pair persists while only one boat (or none) is
discussed — B036 houseboat+speedboat focus before either is named,
B038 houseboat stays focus while only the speedboat is discussed,
B044-B047 cutter stays focus while only the houseboat is discussed,
B048 both stay focus into the exit. B039 (every vessel) and B041
(which two arrows) have no focus boat: NAMED, not defects by
themselves. B042 discussed pair reaches focus only at f938, focus
fraction 0.519 of the beat.

## Tablet brightness does not follow focus
Full-cream card frames vs edge-focus frames mismatch on every boat:
background boats are full cream f1-20 and f564-903 (cream-not-focus
360 frames each), speedboat cream-not-focus 382, cutter 374,
houseboat 416 (full cream on every frame). Focus-not-cream is 0
everywhere. Card brightness is a second, unsynchronised emphasis
channel: decide in GEN whether tablet dimming follows the focus role
or is declared as its own cue.

## Fleet model paint near reserved axis colours
Fleet hull paint is not a role colour, named with proximity:
#152D44 (cutter, speedboat) dE-time 6.6 from time navy #132B39;
#107377 (houseboat) dE-size 10.6 from size teal #00595B;
#20556A dE-size 14.9. Kit role separation is dE 17 or more. Decide
in GEN: declare model paint exempt from the reserved-colour rule, or
repaint the near-axis hull colours.

## Named limits
Body node colour only: shader mix/emission weighting inside the
material is not judged, so rendered pixels can differ in brightness.
Tablet dimmed variants (#D0C4AB, #C3B8A0) judged only for role clash,
not for a settled dim value. Discussed-boat mapping for pronoun beats
(B045-B047, "it") read as the houseboat from B044 context, basis
words in beats.csv. Axis pill/grid colours themselves are the label
and grid audits' scope, not judged here.
