# U4-LABEL-STANDARD-AUDIT (Dec 26, 2026)

Read-only prep. Evidence: audit.py, labels.csv (193 rows),
known-bad.log, run.log, rerun.log (re-run CSV diff-empty).

## Known-bad first
Planted lowercase axis 'speed' FAIL (case), planted 12 px boat FAIL
(floor 18), planted CAPS boat and pale boat ink FAIL; style-B
reference rows (kit/style.py LABEL_ROLES: axis SPEED Oswald 16 px
PAPER, boat canoe Lora 20 px ink, readout 24 px) PASS, same judge().
Unit 3 GEN dump stores no body/font metadata, so the locked
reference is the kit constants Hadi approved Dec 23 16:30, named.

## Census
FONT keys 193, rows 193, difference 0. Roles: axis 16, boat 37,
readout 38, other 102. Verdicts: PASS 44, FAIL 36, OTHER 80,
NEVER-DRAWN 33. Every FONT key has a row; extent named unjudged
(dump stores no text geometry; G7 in GEN build). Settled cap px =
median over drawn frames (max explodes in the end camera rush,
reported beside it). Colour = source material diffuse; col.f32 is
object colour (white) and is not judged.

## Findings for U4-GEN-INPUTS (decide before spec fill)
1. Boat labels pass: 26 drawn boat rows (13 boats x2 instance
   duplicates), lowercase Lora, settled cap 19.0 px (target 20,
   floor 18), dark ink materials. 11 Clear plate boat rows
   never-drawn, named.
2. Early axis labels under floor: SIZE 15.49 px, EARLIER 15.3 px,
   RECENT 15.7 px, SPEED 15.97 px settled (floor 16), f1-36 and
   SPEED f84-514. GEN axis titles land on 16 px exactly via kit.
3. SMALLER axis end word: body CAPS, 16.5 px, but text is the axis
   teal #00595B itself, not PAPER on the reserved pill. GEN uses
   kit axis_end_word (PAPER on axis colour).
4. Register axis labels SIZE.001/HISTORY/SPEED.001 settled 23.0 px
   PASS floor; larger than the 16 px axis size because the register
   shot is closer. Declare or normalise in GEN spec.
5. Readout digits/brackets settled 19.7-23.3 px, under the 24 px
   readout floor (18 of 38 readout rows FAIL, rest pass). GEN
   readouts land >= 24 px or the smaller size is declared.
6. Other 102: keyboard prop lettering 72, title/sign/prop 28,
   LANGUAGE MODELS sign 2 (FONT object never-drawn; sign letters
   are separate geometry). No style-B role; named, not judged.
   Bfont/Fraunces have no measured CAP_RATIO, size unjudged there.

## Named limits
Cap px from projected local-Y up-vector x measured CAP_RATIO, not
rendered glyph pixels; foreshortening on tilted labels is in the
projection but glyph extent is not. Pill/card background colours
are mesh materials, not FONT rows: axis pill reserved-colour and
boat card contrast judged in GEN build. Focus vs context boat
accent (border/arrow) is not on the FONT row. Instance duplicates
#2 judged as their own rows. Animated material colour keys not
read; diffuse is the rest colour.
