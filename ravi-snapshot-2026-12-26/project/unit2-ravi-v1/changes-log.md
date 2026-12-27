# Unit 2 · Ravi v1 · Changes log (merged passes 3 + 4)

Times in seconds. Edit = scripted change in Blender. Render = segment render (blender -t 2, one at a time). Verify = automatic checks (curves, arcs, grow, landing, bounces, untouched frames).
Segments are shared by several changes, so render times are per segment, not per change.

| Change | What | New frames | Edit s | Render s | Verify s | Checks | Note |
|---|---|---|---|---|---|---|---|
| C1 | Word ID cards (canoe, yacht, galleon) fly out of the dictionary on ballistic arcs, grow from a 3% dot to full size at the apex, land on their words. | 41–145 | 3.3 | n01 316.8 | 8.7 | all passed | n01 shared with C9 and C10 |
| C2 | Trade cards (galleon, yacht, canoe) fly out of the dictionary the same way. Galleon lands on "galleon", yacht on "yacht?". Canoe (no spoken cue) now lands 12 frames earlier so its bounces finish before the trade starts. | 721–841 | 2.4 | n05 14.7 | 8.8 | all passed | n05 shared with C7 and C9 |
| C3 | Size cards (canoe, yacht, galleon) fly out of the dictionary the same way, landing on their old frames. | 1517–1596 | 2.3 | n07 21.1 | 9.0 | all passed | n07 shared with C9 |
| C4 | "c. 1600" era ticket flies out of the dictionary and lands on "era" (before: faded in 40 frames early). | 1751–1786 | 1.0 | n09 11.7 | 3.0 | all passed | n09 shared with C9 |
| C5 | Counter "4" pops out of the printed 4 (ballistic hop, grows from a dot), lands on "four" F196. Its own tap-bounce 196–217 untouched. | 180–196 | 0.7 | n02 15.1 | 3.0 | all passed | n02 shared with C6 |
| C6 | Counter "4" hops to the yacht label in one 16-frame arc (before: 45-frame slide). Lands F357; tie-on 357–373 untouched. | 341–357 | 0.8 | n02 15.1 | 2.9 | all passed | n02 shared with C5 |
| C7 | Pauses set to researched values by moving whole voice takes (music untouched). Net −34 frames. The "twice a yacht?" pause is now inserted at old F775 (was F772) so it does not freeze the yacht card mid-bounce. | whole unit | 0.4 | s04 49.6 + s06 60.1 + s10 91.9 | 10.4 | all passed | unchanged segments reused from pass 1; F775 insert re-rendered in n05 |
| C8 | ONE shared arc rule (kit/motion.py, same code as Unit 1, regression-tested): smallest gravity whose apex is ≥ 80 px above launch on screen; if the frame top stops it, the highest arc that fits. Measured rise: print canoe 82 px, print yacht 81 px, print galleon 55 px (frame top limits it), Card galleon 10 px (frame top limits it), Card yacht 49 px (frame top limits it), Card canoe 56 px (frame top limits it), canoe 67 px (frame top limits it), yacht 46 px (frame top limits it), galleon 5 px (frame top limits it), Era ticket 109 px; counter hop 239 px. | all flights | 10.5 | see note | 35.4 | all passed | edit/verify = the flight steps (same steps as C1–C6); rendered in n01–n09 |
| C9 | Unit 1 landing on all 10 flying cards: three shrinking bounces, contacts at landing +0, +9, +15, +19 frames, one gravity, peaks 10g : 4.5g : 2g (measured from Unit 1 FINAL). First hop 22.9 px on screen, as Unit 1 WORDS. | 57–76, 92–111, 126–145, 737–756, 767–786, 822–841, 1533–1552, 1555–1574, 1577–1596, 1767–1786 | 9.2 | see note | 29.5 | all passed | rendered in n01, n05, n07, n09 |
| C10 | Cut 14 persistent LANGUAGE MODELS sign merged (opening/stage.py from work/cut14): its bottom edge shows on the back bench in frames 1–9 of the camera push. | 1–9 | 0.5 | n01 316.8 | - | visual check | stage.py copy took < 1 s; rendered inside n01 (Cycles backdrops of the push) |
| C11 | Exits chosen per asset (Hadi 00:46): 7 groups that faded in Cut 13 now shrink with Unit 1's 14-frame slow-fast-slow curve into their own origin (table below). kit/exits.py neighbourhood check: 0 flags at 5 s and at 30 s across the Unit 1 -> 2 join (Cut 13 had 4 at 30 s). | 430–444, 1088–1102, 1282–1296, 1419–1433, 1681–1695, 2248–2262, 2442–2456 | 7.7 | r1 12.9 + r3 9.4 + r4 9.5 + r5 9.2 + r6 9.0 + r7 9.0 + r8 9.2 | 20.4 | all passed | one render per exit window (pass 4) |
| C13 | Look match (Hadi 00:46): frame 783 rendered both ways (fast tray path and full Cycles), side-by-side + numbers in look-match.jpg/.json. Then 37 shadow settings swept; none matched Cycles better than Cut 13, so the fast path is unchanged. | frame 783 only | 0.5 | lm-plate 6.6 + lm-fast 1.7 + lm-cycles 12.6 + lm-sweep 19.0 | - | visual check | edit = raster_tunable.cpp + sweep scripts (~10 min coding); no change shipped |
| C12 | Canoe trade-card bounce tail (new F836–845) re-rendered: the bounce from C9 ran past the old segment edge. | 836–845 | 0.5 | r2 9.4 | - | visual check | pass 4 |

## Exits, per asset

| Asset | Local frames (Cut 13 → v1) | Cut 13 exit | v1 exit | Reason |
|---|---|---|---|---|
| ID cards canoe / yacht / galleon; counter "4"; name tag | 419–455 → 430–444 | fade (alpha dissolve) 419–455 | shrink 430–444 (14 frames, Unit 1 curve) | Word ID cards, counter "4" and name tag are single props that arrived by growing from a dot: shrinking back mirrors the entrance, and matches Unit 1 (words, numbers, card all shrink). |
| trade card canoe | 1037–1063 → 1088–1102 | fade (alpha dissolve) 1037–1063 | shrink 1088–1102 (14 frames, Unit 1 curve) | Single word card leaving alone: shrink, same as the word cards before and after it. |
| trade cards yacht / galleon + "anything" plaque | 1228–1260 → 1282–1296 | fade (alpha dissolve) 1228–1260 | shrink 1282–1296 (14 frames, Unit 1 curve) | Word cards and their plaque: shrink, consistent with X1 and X2 (no mixing within a few seconds). |
| folding rule with "twice"; "4 to 8" bracket | 1434–1469 → 1419–1433 | fade (alpha dissolve) 1434–1469 | shrink 1419–1433 (14 frames, Unit 1 curve) | The folding rule with its "twice" tag and ink link is one solid prop: it shrinks as one piece into its centre; the "4 to 8" bracket shrinks into its own base. |
| arrow "right means larger" | 1704–1721 → 1681–1695 | fade (alpha dissolve) 1704–1721 | shrink 1681–1695 (14 frames, Unit 1 curve) | The arrow grew out of its tail; it shrinks back into its tail (Unit 1 diagram precedent: shrink). |
| recall tag + hook | 2269–2281 → 2248–2262 | fade (alpha dissolve) 2269–2281 | shrink 2248–2262 (14 frames, Unit 1 curve) | Tag and its hook: shrink, because the stops right beside it shrink at the same moment (F2277): one exit type, not two. |
| size guide "smaller - SIZE - larger" | 2464–2481 → 2442–2456 | fade (alpha dissolve) 2464–2481 | shrink 2442–2456 (14 frames, Unit 1 curve) | The "smaller - SIZE - larger" guide grew in from 0 (F1600-1619); it shrinks back the same way, like Unit 1 words. |
| carriage jaw, witnesses, wings | 2154 → 2120 | shrink | shrink (unchanged) | Kept from Cut 13: solid props, already shrink (Unit 1 precedent). |
| stops 1-3 | 2277 → 2258 | shrink | shrink (unchanged) | Kept from Cut 13: solid props, already shrink. |

## Arc rise per flight (shared rule, target ≥ 80 px)

- ID | print canoe: 81.6 px above launch, target met, top of element 77 px below the frame top (v1 frames 41–57)
- ID | print yacht: 81.4 px above launch, target met, top of element 34 px below the frame top (v1 frames 76–92)
- ID | print galleon: 54.7 px above launch, NOT met: frame top limits it, top of element 6 px below the frame top (v1 frames 110–126)
- B013 | Card galleon: 9.8 px above launch, NOT met: frame top limits it, top of element 8 px below the frame top (v1 frames 721–737)
- B013 | Card yacht: 49.0 px above launch, NOT met: frame top limits it, top of element 7 px below the frame top (v1 frames 751–767)
- B013 | Card canoe: 56.0 px above launch, NOT met: frame top limits it, top of element 9 px below the frame top (v1 frames 806–822)
- Rank | canoe: 66.8 px above launch, NOT met: frame top limits it, top of element 10 px below the frame top (v1 frames 1517–1533)
- Rank | yacht: 45.5 px above launch, NOT met: frame top limits it, top of element 9 px below the frame top (v1 frames 1539–1555)
- Rank | galleon: 5.1 px above launch, NOT met: frame top limits it, top of element 8 px below the frame top (v1 frames 1561–1577)
- B017 | Era ticket: 109.1 px above launch, target met, top of element 64 px below the frame top (v1 frames 1751–1767)
- B010 | Carry the four: 238.9 px above launch, target met, top of element 266 px below the frame top (v1 frames 341–357)

## Landing bounces (Unit 1 timing)

- ID | print canoe: lands v1 F57, hop peaks [22.9, 10.6, 5.0] px
- ID | print yacht: lands v1 F92, hop peaks [22.9, 10.3, 4.6] px
- ID | print galleon: lands v1 F126, hop peaks [22.9, 10.3, 4.6] px
- B013 | Card galleon: lands v1 F737, hop peaks [22.9, 10.3, 4.6] px
- B013 | Card yacht: lands v1 F767, hop peaks [22.9, 10.3, 4.6] px
- B013 | Card canoe: lands v1 F822, hop peaks [22.9, 10.3, 4.6] px
- Rank | canoe: lands v1 F1533, hop peaks [22.9, 10.3, 4.6] px
- Rank | yacht: lands v1 F1555, hop peaks [22.9, 10.3, 4.6] px
- Rank | galleon: lands v1 F1577, hop peaks [22.9, 10.3, 4.6] px
- B017 | Era ticket: lands v1 F1767, hop peaks [22.9, 10.3, 4.6] px

## Verification

- kit/motion.py reproduces Unit 1 FINAL exactly: 4 flights (max error 2e-7), their bounces (2e-8), contact frames, and the solved gravity (kit/test_unit1_regression.json).
- Every curve not named in a change: unchanged (frame by frame, all curves, after each step).
- Word cues: 259 words, 0 off by more than 1 frame between voice and picture.
- Music: bed = u2-score from sample 0, one unbroken run, sample-exact except a 10 ms volume fade at the new end (91/91 one-second blocks at their own position). Audio file bit-identical to the earlier v1 build.
- Voice takes sample-exact at their new places; only silence between takes.
- Pauses measured after the edit: B009->B010 0.85 s, B010->B011 0.89 s, B011->B012 1.20 s, B012->B013 1.66 s, B013->B014 1.65 s, B014->B015 1.64 s, B015->B016 1.53 s, B016->B017 1.17 s, B017->B018 1.62 s, B018->B019 1.25 s, B019->B020 1.54 s, B020->B021 1.63 s.