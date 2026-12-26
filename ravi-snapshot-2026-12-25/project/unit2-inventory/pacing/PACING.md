# U2-PACING-DENSITY: is Unit 2's picture balanced with its narration the way Unit 1's is?

Job U2-PACING-DENSITY (review, video, Unit 2, request H133), Dec 25, 2026. Nothing was built or changed. No Blender was used.
Data: [pacing.json](pacing.json). Script: [pacing.py](pacing.py), whose self-test passes 5 of 5 known-good and known-bad checks.

## Verdict

**Unit 2 is already balanced like Unit 1, with one exception: a too-busy 0.9 s stretch at "Say canoe" (P1).** Every other flagged stretch keeps its current pacing, and each verdict has a measured reason. No pause changes are proposed.

| Measure (whole unit) | Unit 1 (approved) | Unit 2 (shipped v1) |
|---|---|---|
| New visual events per 10 s | 8.4 (per beat 5.4–12.6) | 9.2 (per beat 4.7–13.5) |
| Share of frames with visible change | 48% | 46% |
| Longest still while narration speaks | 3.47 s (B007) | 3.10 s (B020, ends in question pause) |
| Most simultaneous motions | 4 | 4 |
| Frames with 3 or more motions at once | 4.8% | 5.2% |
| Longest run of 3 or more motions | 0.53 s | **0.90 s (B009, "Say canoe")** |
| Named things acknowledged on their word | 17 of 18 | 45 of 46 (the 1 miss is a question pause, quiet by standard) |

## Method (measured, not guessed)

- **Words:** `work/cut16/Guide/Words.csv`, the locked transcript with a local frame for every word. I cross-checked it with faster-whisper on the shipped audio (`work/u*-words.json`); the two agree within about 5 frames.
- **Visible change:** frame-to-frame difference of the shipped films (`Unit-01-Ravi-FINAL.mp4`, `Unit-02-FINAL.mp4`), measured at 160×90 grey. A frame counts as still when its mean difference is 0.02 levels or less. This is the ground truth for stills.
- **Visual events:** taken from F-curves.
  - **Unit 1:** `unit1-build/spec/anim.json` (FINAL timeline), plus the Cut 13 Atelier dump remapped with `unit1-ravi-v5` W() for channels the spec doesn't hold.
  - **Unit 2:** the Cut 13 Picture-02 dump remapped with the `apply_u2v1` pause map. Overlaid on it are the v1 changes from `changes-log.md`: card flights C1–C4, which land with C9 bounces; counter hops C5–C6; and shrink exits X1–X7.
  - Excluded: 1-frame visibility toggles and the `Clear plate` duplicates.
  - Merged: a glow pulse's rise and fall count as one gesture (gap of 8 frames or less).
  - Parts of one prop that move on the same interval count as one motion.
- **Emphasis:** checked for each named thing.
  - A match is an onset from 31 frames before the word to 15 frames after it. This follows Unit 1's own grammar: a flight starts about 16 frames early and *lands* on the word.
  - A pulse or emphasis already active on the word also counts.
- **Research yardsticks:**
  - Mayer's multimedia principles, from controlled experiments:
    - Temporal contiguity: show the graphic at the same time as its words. 8 of 8 tests, median d = 1.31 ([Mayer 2023, APA/UNH](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)).
    - Signaling: highlight essential material, d = 0.70.
    - Coherence: delete extraneous material, d = 0.86 (same source; also [Mayer & Fiore 2014](https://psycnet.apa.org/record/2015-00153-012)).
  - Practitioner pacing guides: hold key diagrams about 1.5–2.5 s, alternate dense bursts with quiet "valleys", and avoid relentless tempo ([Domer: short-form pacing](https://domer.io/blog/short-form-video-pacing-and-invisible-transitions), [Domer: data storytelling](https://domer.io/blog/data-storytelling-video-production-workflow)). These are weaker than Mayer's experiments, so they only back the "valleys" reading.
  - The binding yardstick is Unit 1's measured range, because Hadi approved it.

## Per beat

Unit 1 (approved baseline):

| Beat | Time | s | Onsets | /10 s | Moving | Longest still s | Max simultaneous | ≥3 at once, s |
|---|---|---|---|---|---|---|---|---|
| B001 | 0.00–7.20 | 7.2 | 5 | 6.94 | 40% | 2.07 | 3 | 0.5 |
| B002 | 7.20–11.50 | 4.3 | 4 | 9.30 | 50% | 2.07 | 3 | 0.1 |
| B003 | 11.50–17.13 | 5.63 | 6 | 10.65 | 43% | 1.70 | 3 | 0.2 |
| B004 | 17.13–19.70 | 2.57 | 2 | 7.79 | 100% | 0.00 | 2 | 0.0 |
| B005 | 19.70–23.37 | 3.67 | 2 | 5.45 | 56% | 0.90 | 4 | 0.53 |
| B006 | 23.37–27.97 | 4.6 | 4 | 8.70 | 8% | 1.50 | 3 | 0.33 |
| B007 | 27.97–37.50 | 9.53 | 12 | 12.59 | 42% | 1.93 | 3 | 0.5 |
| B008 | 37.50–43.10 | 5.6 | 3 | 5.36 | 54% | 1.40 | 2 | 0.0 |
| B009 (tail) | 43.10–45.20 | 2.1 | 0 | – | 90% | 0.20 | 0 | 0.0 |

Unit 2 (shipped v1):

| Beat | Time | s | Onsets | /10 s | Moving | Longest still s | Max simultaneous | ≥3 at once, s |
|---|---|---|---|---|---|---|---|---|
| B009 | 0.00–5.73 | 5.73 | 7 | 12.21 | 83% | 0.90 | 4 | **0.9** |
| B010 | 5.73–10.63 | 4.9 | 5 | 10.20 | 15% | 1.80 | 2 | 0.0 |
| B011 | 10.63–13.87 | 3.23 | 3 | 9.28 | 25% | 1.53 | 3 | 0.03 |
| B012 | 13.87–20.17 | 6.3 | 5 | 7.94 | 15% | 3.03 | 2 | 0.0 |
| B013 | 20.17–27.60 | 7.43 | 10 | 13.45 | 65% | 0.67 | 4 | 1.13 |
| B014 | 27.60–36.10 | 8.5 | 4 | 4.71 | 39% | 1.40 | 2 | 0.0 |
| B015 | 36.10–48.40 | 12.3 | 9 | 7.32 | 55% | 0.73 | 2 | 0.0 |
| B016 | 48.40–56.67 | 8.27 | 11 | 13.31 | 76% | 0.77 | 3 | 0.8 |
| B017 | 56.67–63.87 | 7.2 | 6 | 8.33 | 29% | 2.07 | 2 | 0.0 |
| B018 | 63.87–72.37 | 8.5 | 11 | 12.94 | 53% | 1.43 | 4 | 1.23 |
| B019 | 72.37–82.30 | 9.93 | 9 | 9.06 | 49% | 1.47 | 4 | 0.7 |
| B020 | 82.30–90.53 | 8.23 | 4 | 4.86 | 22% | 3.10 | 2 | 0.0 |
| B021 | 90.53–91.60 | 1.07 | 0 | – | 28% | 0.73 | 1 | 0.0 |

The ≥3-at-once totals in B013, B018 and B019 are made of several short runs, each 0.57 s or less. As a share of their beat (14–16%) they match Unit 1's B005 (14%). Only B009 has one continuous run longer than Unit 1's.

## Flagged stretches and verdicts

| ID | Where (Unit 2 time, words) | Measured | Verdict |
|---|---|---|---|
| **P1 too busy** | B009 0:01.37–0:02.23, "Say canoe is" | 0.90 s with 3–4 motions at once. The canoe ID card flight (f41–76) runs over the number-row build: traced baseline, two datum lines and registration ticks, f39–67. Unit 1's longest run is 0.53 s. | **FIX** |
| P2 dense | B013 0:20.17–0:27.60, "Look at four and eight. Eight is twice four. …galleon… twice a yacht?" | 13.45 per 10 s; longest run 0.57 s | keep: each extra onset is a glow pulse exactly on a spoken number (f612, 627, 655, 676), plus the spans and "twice" tag built as "twice" is said |
| P3 dense | B016 0:48.40–0:56.67, "these three vessels in order by size… right means larger" | 13.31 per 10 s; longest run 0.47 s | keep: three cards on "three vessels in order", one per word, then the arrow on "right means larger" |
| P4 dense | B018 1:03.87–1:12.37, "Move it left… Move it right… about size" | 12.94 per 10 s, 0.35 over Unit 1 | keep: every motion is the move being narrated |
| P5 sparse | B014 0:27.60–0:36.10, "trade two labels… twice a yacht… about canoes?" | 4.71 per 10 s; longest still 1.40 s | keep: the swap is one continuous 2 s motion, then the researched 1.6 s question pause |
| P6 sparse | B020 1:22.30–1:30.53, "map of meaning for all words… size and era independently?" | 4.86 per 10 s; stills 2.57 s and 3.10 s | keep: both stills are under Unit 1's 3.47 s, the named things get marks, and the last still is the question pause before "You guessed it right." |
| P7 still | B012 0:17.13–0:20.20, "meanings of the words? Look" | 3.03 s still | keep: the question pause plus the answer's first word, inside Unit 1's range |
| P8 emphasis | B017 0:56.70–0:58.33, "But a galleon also brings to mind an earlier era" | "galleon" (f1713) is named for the first time in 32 s. The focus ring appears 0.47 s after it, and the era ticket lands on "era" (f1767). | keep, with a condition: the Unit 2 dump must show the focus ring belongs to the galleon/era group. If it doesn't, add one reused warm-focus pulse on the galleon card at f1713 (2 sparse keys, spec only). |

### P1 fix, at spec level

- **What:** in B009, retime the number-row build (`B009 | Traced baseline`, `Line | Datum` ×2, `Registration | 2/4/8`). Start it on the word "number" (f15), keep the same durations, and shift it −24 f so it ends by f43.
  - It then appears while "One number for every word" is spoken (temporal contiguity) and is finished before the canoe card launches at f41.
  - The `Printed number | 2` (f64–74), all card flights, the narration and the music stay unchanged.
- **Done when:** `pacing.py`, run on the Unit 2 GEN dump, shows the longest run of 3 or more motions in B009 at 0.53 s or less, and the row's box projected through the camera is inside the frame on every frame it moves (the camera push runs f1–59).
- **Fallback if the row isn't in frame before ~f39:** compress the row build into f39–50, same order but shorter. The same 0.53 s gate applies.
- **Cost:** one spec edit, then regenerate and compare. Render scope is only B009's frames, f1–76, plus whatever the compare finds changed.

## Limits and what reruns this

- Unit 2's curves are a Cut 13 dump remapped to v1, with v1 changes taken from the changes log.
  - Not included: FIX1's FA-J22 gold-arrow hold (f1682–1711). It delays the arrow's shrink, which can only shorten the B017 still at 1702–1750.
  - When `INV-U2-DUMP` runs, re-run `pacing.py` on the real FIX1 dump: point `events_from_dump` at it and drop `unit2_v1()`. Then check that P1–P8 still hold.
  - The verdicts are kept in `pacing.json` across reruns.
- "Motions at once" is an approximation: parts that move on the same interval (rounded to 3 frames) count as one movement. "Onsets" are clustered at 6 frames.
- Unit 1's curve list is also partly remapped from Cut 13. The pixel-based numbers (stills, moving share) come straight from the shipped films for both units.

## Events per beat

Every event, with frames, kind and source, is in `pacing.json` under `unit1.beats[].events` and `unit2.beats[].events`. Below is a readable list.

### Unit 1 — events per beat (frames local to the unit, 30 fps)

- **B001** f1–216 (0.00s): "Have you ever wondered how a language model turns words into numbers without losing their meaning?" — 57–77 emphasis CRT | Bezel chamfer; 57–77 emphasis CRT | Case seams; 57–77 emphasis CRT | Deep teal; 57–77 emphasis CRT | Ivory ABS; 57–75 emphasis CRT | Phosphor; 57–77 emphasis CRT | Putty; 61–76 emphasis B001 | LLM | phosphor; 78–114 enter/exit+move B001 | Words; 97–133 enter/exit+move B001 | Numbers; 195–210 enter/exit B001 | Numbers; 212–231 emphasis B002 | turning leaf 1
- **B002** f217–345 (7.20s): "Suppose I gave you every word in English, and asked you to do one thing." — 219–241 enter/exit+emphasis B002 | turning leaf 2; 229–248 emphasis B002 | turning leaf 3; 247–283 enter/exit+move B002 | English; 345–358 enter/exit B002 | English
- **B003** f346–514 (11.50s): "Turn each word into numbers in such a way that a computer could understand what they mean." — 355–375 emphasis From words to numbers; 358–394 enter/exit+move B003 | First numbers; 371–375 enter/exit Direction | head; 420–439 emphasis CRT | Bezel chamfer; 420–439 emphasis CRT | Case seams; 420–439 emphasis CRT | Deep teal; 420–439 emphasis CRT | Ivory ABS; 420–439 emphasis CRT | Phosphor; 420–439 emphasis CRT | Putty; 440–449 emphasis From words to numbers; 447–451 enter/exit Direction | head; 510–524 move+enter/exit B004 | Prompt card
- **B004** f515–591 (17.13s): "Where would you begin?" — 521–646 enter+move B004 | Pencil • tip drives the stroke; 531–623 emphasis B004 | A single idea
- **B005** f592–701 (19.70s): "At a few points, we will stop just where that idea runs into trouble." — 637–646 enter B005 | Junction; 663–665 emphasis B005 | Alternative 1.1; 663–682 enter B005 | Junction; 663–742 emphasis Junction | amber; 665–667 emphasis B005 | Alternative 1.2; 667–669 emphasis B005 | Alternative 1.3; 667–669 emphasis B005 | Alternative 2.1; 669–671 emphasis B005 | Alternative 1.4; 669–671 emphasis B005 | Alternative 2.2; 671–673 emphasis B005 | Alternative 1.5; 671–673 emphasis B005 | Alternative 2.3; 674–676 emphasis B005 | Alternative 2.5; 676–678 emphasis B005 | Alternative 2.6
- **B006** f702–839 (23.37s): "Before the answer appears, try to find the next move." — 736–745 emphasis B001 | LLM | phosphor; 736–750 emphasis Glaze | seafoam; 744–756 emphasis Echo | opening; 754–759 enter Echo | junction; 756–768 emphasis Echo | fork; 783–790 enter B006 | next step
- **B007** f840–1125 (27.97s): "Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built." — 882–899 emphasis Glaze | seafoam; 898–911 enter/exit B001 | Words; 919–939 emphasis B007 | Numeral glint; 945–958 enter/exit B007 | Lamp; 946–958 emphasis Bulb | opaline amber; 948–962 emphasis CRT | Bezel chamfer; 948–962 emphasis CRT | Case seams; 948–962 emphasis CRT | Deep teal; 948–962 emphasis CRT | Ivory ABS; 948–962 emphasis CRT | Putty; 976–1015 emphasis Daybreak · edge; 976–1015 emphasis Daybreak · foliage; 976–1015 emphasis Daybreak · haze; 976–1015 emphasis Daybreak · leaves; 976–1015 emphasis Daybreak · sky; 985–1016 move+enter B007 | On the back bench; 1038–1052 emphasis Bulb | opaline amber; 1038–1051 emphasis CRT | Bezel chamfer; 1038–1051 emphasis CRT | Case seams; 1038–1051 emphasis CRT | Deep teal; 1038–1051 emphasis CRT | Ivory ABS; 1038–1051 emphasis CRT | Putty; 1038–1052 emphasis Ember; 1039–1051 emphasis Ray; 1040–1051 enter/exit B006 | Two possibilities; 1052–1065 emphasis B007 | Google | phosphor; 1087–1104 enter/exit B007 | Lamp; 1099–1113 enter/exit B004 | Prompt card; 1111–1125 enter/exit B001 | Words; 1111–1125 enter/exit B003 | First numbers; 1123–1134 emphasis B007 | Google | phosphor; 1123–1136 emphasis CRT | Phosphor
- **B008** f1126–1293 (37.50s): "And the picture you develop here will be one of our tools throughout the rest of the series." — 1136–1168 emphasis Binding | spine; 1137–1168 move B008 | closing hinge; 1150–1168 emphasis Dictionary | Left signatures; 1150–1168 emphasis Dictionary | Left typeset leaf; 1150–1168 emphasis Dictionary | Right signatures; 1150–1168 emphasis Dictionary | Right typeset leaf; 1186–1244 move B008 | Tray • drop
- **B009** f1294–1356 (43.10s): "Let’s try the simplest thing." — 1300–1356 camera Camera | Wide → Tray

### Unit 2 — events per beat (frames local to the unit, 30 fps)

- **B009** f1–172 (0.00s): "One number for every word. Say canoe is two, yacht is four, and galleon is eight." — 1–59 camera Camera | Wide → Tray; 39–62 enter B009 | Traced baseline; 40–46 enter Line | Datum; 41–76 enter+move ID card canoe (flight + bounces); 47–54 enter Registration | 2; 51–58 enter Registration | 4; 58–65 enter Registration | 8; 61–67 enter Line | Datum; 64–74 enter Printed number | 2; 76–111 enter+move ID card yacht (flight + bounces); 96–106 enter Printed number | 4; 110–145 enter+move ID card galleon (flight + bounces); 135–145 enter Printed number | 8
- **B010** f173–319 (5.73s): "Give the computer a four and this list, and it can look up the word yacht." — 175–196 move+enter B010 | Carry the four; 180–217 enter+move Counter 4 hop + tap-bounce (C5); 228–239 enter/exit B010 | Match the lookup; 268–279 enter/exit Recognition | glint; 274–287 enter/exit B010 | Match the lookup; 292–301 enter/exit Recognition | glint
- **B011** f320–416 (10.63s): "So one number can serve as a name tag." — 341–357 move Counter 4 to yacht label (C6); 347–358 enter B011 | Fit the eye; 357–365 enter Name tag | brass eye; 361–373 enter Name tag | linen loop
- **B012** f417–605 (13.87s): "But suppose you only had the numbers. What could they tell you about the meanings of the words?" — 430–444 exit X1 ID cards/counter/name tag shrink; 465–485 enter/exit Number | warm focus 2; 482–502 enter/exit Number | warm focus 4; 499–519 enter/exit Number | warm focus 8; 603–623 enter/exit Number | warm focus 4
- **B013** f606–828 (20.17s): "Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht?" — 610–633 enter+move B013 | First span; 619–639 enter/exit Number | warm focus 8; 628–635 enter B013 | Hinge; 641–670 enter B013 | Second span; 651–671 enter/exit Number | warm focus 8; 655–677 enter B013 | Twice; 656–665 enter B013 | Keeper; 669–689 enter/exit Number | warm focus 4; 721–756 enter+move Trade card galleon (flight + bounces); 750–769 enter B013 | Twice; 751–786 enter+move Trade card yacht (flight + bounces); 806–841 enter+move Trade card canoe (flight + bounces); 817–900 exit+move B013 | Card canoe
- **B014** f829–1083 (27.60s): "Watch what happens if we trade two labels. Now a canoe is twice a yacht. Did we just discover something about canoes?" — 849–908 move+emphasis B013 | Card galleon; 849–908 emphasis+move Trade | galleon plaque; 912–923 enter/exit Recognition | glint; 923–942 enter B013 | Twice; 936–945 enter/exit Recognition | glint
- **B015** f1084–1452 (36.10s): "We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words. The arithmetic relationship was there before we put a single word on the line." — 1088–1102 exit X2 trade card canoe shrink; 1100–1119 enter B013 | Twice; 1109–1156 move+enter/exit B015 | Composing tip; 1109–1156 move+enter B015 | anything plaque; 1172–1196 move+enter/exit B015 | Composing tip; 1204–1223 enter B013 | Twice; 1210–1237 enter B015 | 4 to 8; 1282–1296 exit X3 trade cards + anything plaque shrink; 1308–1394 move+enter/exit B015 | Specular; 1419–1433 exit X4 folding rule + 4 to 8 shrink
- **B016** f1453–1700 (48.40s): "Maybe we could choose the numbers more carefully. Suppose we put these three vessels in order by size. Now farther right means larger." — 1453–1510 move B016 | Walnut cover; 1453–1468 fade Porcelain pin; 1453–1468 fade Screw | slot; 1453–1468 fade Veneer | flame; 1453–1468 fade Walnut | honey face; 1453–1468 fade Walnut | inset rail; 1453–1468 fade Walnut | return; 1453–1468 fade Walnut | roll; 1453–1468 fade Walnut | stringing; 1517–1552 enter+move Size card canoe (flight + bounces); 1529–1542 enter/exit B016 | Stop 1; 1539–1574 enter+move Size card yacht (flight + bounces); 1549–1562 enter/exit B016 | Stop 2; 1561–1596 enter+move Size card galleon (flight + bounces); 1568–1581 enter/exit B016 | Stop 3; 1575–1594 enter B016 | Qualitative size; 1613–1621 enter B016 | Right means larger; 1621–1661 move+emphasis B016 | Growing head; 1621–1661 enter+emphasis B016 | Rising length; 1681–1695 exit X5 arrow right means larger shrink
- **B017** f1701–1916 (56.67s): "But a galleon also brings to mind an earlier era. Where on this size line could you move it to show that?" — 1727–1752 fade Focus ring; 1727–1752 fade Porcelain pin; 1727–1752 fade Rose | point; 1751–1786 enter+move Era ticket c. 1600 (flight + bounces); 1797–1828 move+enter/exit B017 | Follow the groove; 1826–1841 enter/exit B017 | Direction left; 1826–1841 enter/exit B017 | Direction right; 1902–1915 enter/exit B018 | Carriage jaw; 1915–1930 enter/exit B017 | Direction left
- **B018** f1917–2171 (63.87s): "Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we're saying about size." — 1917–1964 move B016 | Stop 3; 1917–1964 move B017 | Era ticket; 1917–1964 move Rank | galleon; 1923–1933 emphasis Size | smaller; 1951–1965 enter/exit B017 | Direction left; 1961–1972 enter/exit B018 | Witness 1; 1989–2000 emphasis Size | smaller; 2000–2015 enter/exit B017 | Direction right; 2002–2044 move B016 | Stop 3; 2002–2044 move B017 | Era ticket; 2002–2044 move Rank | galleon; 2006–2016 emphasis Size | larger; 2031–2045 enter/exit B017 | Direction right; 2042–2053 enter/exit B018 | Witness 2; 2056–2067 emphasis Size | larger; 2076–2118 move B016 | Stop 3; 2076–2118 move B017 | Era ticket; 2076–2118 move Rank | galleon; 2120–2133 enter/exit B018 | Carriage jaw; 2123–2137 enter/exit B018 | Witness 1; 2126–2140 enter/exit B018 | Witness 2; 2131–2145 enter/exit B017 | Direction left; 2131–2145 enter/exit B017 | Direction right; 2168–2193 enter+move B019 | Four
- **B019** f2172–2469 (72.37s): "So one number can identify a word. And if we assign the numbers by one property, their order can express one aspect of meaning." — 2184–2195 enter/exit Recognition | glint; 2189–2197 enter Name tag | brass eye; 2193–2205 enter Name tag | linen loop; 2208–2217 enter/exit Recognition | glint; 2248–2262 exit X6 recall tag shrink; 2258–2271 enter/exit B016 | Stop 1; 2258–2271 enter/exit B016 | Stop 2; 2258–2271 enter/exit B016 | Stop 3; 2262–2278 enter B019 | Order key 1; 2266–2282 enter B019 | Order key 2; 2270–2286 enter B019 | Order key 3; 2316–2421 enter/exit+move B019 | Brass reader; 2337–2347 enter B019 | Read 1; 2362–2372 enter B019 | Read 2; 2387–2397 enter B019 | Read 3; 2442–2456 exit X7 qualitative size guide shrink
- **B020** f2470–2716 (82.30s): "We want to build a map of meaning for all words. What could we add to represent the galleon's size and era independently?" — 2474–2485 enter B020 | Other words; 2475–2512 move Folio | key; 2475–2512 move Folio | oak; 2584–2606 move+enter B020 | Keep size; 2610–2634 enter B020 | Era bookmark; 2709–2726 enter B021 | first coordinate
- **B021** f2717–2748 (90.53s): "You guessed it right." — —