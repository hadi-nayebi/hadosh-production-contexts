# U4-FONT-AUDIT (Dec 26, 2026)

Read-only prep. Evidence: audit.py, fonts.csv (193 rows),
known-bad.log, run.log, rerun.log (re-run log and CSV diff-empty).

## Known-bad first
Plants through classify()+judge() together: wrong-font axis,
missing font, unknown font, builtin-font boat, lowercase axis,
CAPS boat, Lora CAPS title and Oswald readout all FAIL by name;
reference axis/boat/readout/title/sign rows PASS; unseen synonym
and two-char print names land near-miss, named; an extra axis
member is classified and judged, not dropped. The contract is
kit/style.py FONTS + LABEL_ROLES (Hadi's style B): axis Oswald
Bold CAPITALS, boat Lora Bold lowercase, readout/terminal DM Mono
Regular, title Fraunces Bold or Oswald Bold CAPITALS. Unit 3 GEN
dump stores no body/font metadata, so the locked reference is
those kit constants, named (same limit as the label audit).

## Census
Keys 1516 = judged FONT rows 193 + named unjudged non-FONT 1323,
sum check 1516. Texty non-FONT near-misses named 32 (MESH 19,
EMPTY 13: Ink dish, Word rigs, Cover gilt), so no text member
hides behind a mesh/empty type. Classes: prop 76, boat 37,
readout 38, title 20, axis 16, terminal 4, sign 2, near-miss 0.
Verdicts: PASS 109, FAIL 8, PROP-BUILTIN 76. Source FONT objects
102 (Bfont Regular 38, Lora Bold 27, DM Mono Regular 20, Oswald
Bold 13, Fraunces Bold 4); eval keys double most rows through
instance duplicates. Never-drawn FONT rows 33 (title 20, boat 11,
sign 2): title/sign letters are separate geometry, the FONT
objects themselves never draw.

## Findings for U4-GEN-INPUTS (decide before spec fill)
1. Label fonts pass: every axis, boat, readout and terminal row
   carries its contract font and case. No missing font anywhere.
2. ENGLISH title FAIL: B002 English brass lip/enamel/sides (and
   duplicates, 6 of the 8 FAIL rows) is Lora Bold CAPITALS, a
   third title treatment beside Fraunces WORDS and Oswald
   NUMBERS, and CAPITALS in the lowercase boat font. Never drawn
   as FONT, but GEN must not carry it: title words land Fraunces
   or Oswald CAPITALS per kit, or the trio is declared.
3. Ink | ? FAIL (2 rows, drawn f1594-1902): the question mark is
   Oswald Bold where readout punctuation is DM Mono Regular.
   Declare the Oswald question mark as emphasis punctuation or
   rebuild it in DM Mono with the readout family.
4. Prop lettering is all builtin Bfont: 76 rows (keyboard Print
   keys, dictionary Cover DICTIONARY / E N G L I S H), every one
   drawn. Bfont is Blender's builtin, unpacked, not a film font
   file. GEN rebuilds prop lettering in a kit font or declares
   the Bfont prop exception; it must not arrive by default.
5. Nothing is linked: libraries [] and every font datablock is
   local. The four film fonts are packed with relative paths
   under unit-01/fonts; Bfont Regular is <builtin>, packed False,
   users 311. GEN loads fonts from the kit font home (kit/fonts,
   the same four files) so one home serves every unit, never a
   per-unit relative path.
6. Bold/italic slots sit on Bfont everywhere: unique text
   datablocks 91, extra slots x3 = 273, plus Bfont regular
   objects 38, sum 311 = Bfont users exactly. The dump stores
   only the regular slot, and kit labels set only data.font, so
   any bold/italic markup in GEN would silently render Bfont.
   GEN sets all four slots to the contract font, or declares
   no bold/italic markup ever and proves bodies carry none.

## Named limits
Regular font slot only in the dump; bold/italic slot state is
inferred from the users arithmetic above, not read per object.
Weight/style judged by datablock name (Bold/Regular), not by
font-file tables. Glyph extent/size/colour are the label audit's
scope, not judged here. Instance duplicates judged as their own
rows. Packed font contents not hashed against kit/fonts files;
same filenames, contents unproven.
