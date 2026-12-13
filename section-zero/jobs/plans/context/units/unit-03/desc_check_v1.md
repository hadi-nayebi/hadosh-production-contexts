# Unit 3 desc_check_v1 — UPDF-CTX-2043 (row 9476), 2026-12-12 20:46 EST

Sources: plans/context/units/unit-03/TRANSCRIPT_LOCKED.md (locked by Hadi 2026-12-12 20:28, line 1) vs plans/context/units/unit-03/desc_v1.json; beat files plans/context/B021.md–B036.md. Checker: plans/context/transcript_check.py.

## Verdict
- Panels: 31. Locked sentences: 44 across 17 beat ids (B021–B035, B035a, B036s1). Desc panel sentences: 45 = 44 locked + 1 hinge-in.
- Beats covered: B021, B022, B023, B024, B025, B026, B027, B028, B029, B030, B031, B032, B033, B034, B035, B035a, B036 (17/17; B021 has 3 panels incl. hinge-in panel 1, B027/B032 3 each, B023/B025/B026/B031/B035a/B036 1 each, rest 2 each).
- Dropped locked sentences: 0. Extra desc sentences: 1, panel 1 hinge-in "You guessed it right." (TRANSCRIPT_LOCKED.md:4 names it the Unit 2 hinge-in; checker-exempt by note "hinge-in (Unit 2 last line)").
- Panel 31 "You guessed it again." is NOT extra: it is the locked B036s1 line (TRANSCRIPT_LOCKED.md:26), note "hinge-out (last line of Unit 3)".

## Checker result (B035a allegation)
- Run 2026-12-12 20:46 EST: `python3 plans/context/transcript_check.py plans/context/units/unit-03` → exit 0, "44 sentences, 31 panels, 0 defects (TRANSCRIPT_LOCKED.md vs desc_v1.json)".
- Panel 30 text "So speed needs its own direction, perpendicular to both. Can you find it?" IS in the locked transcript verbatim at TRANSCRIPT_LOCKED.md:25 ("B035a  So speed needs its own direction, perpendicular to both. Can you find it?").
- The reported 2 B035a defects do not reproduce: transcript_check.py:40 beat-line regex `^(B\d{3}[a-z]?)(?:s\d)?\s{2,}(.+)$` already accepts B035a and B036s1 (file mtime 20:45 EST, i.e. fixed concurrently with this run / after the 20:42 desc landing). Verdict: checker bug, already fixed; 0 real transcript-coverage defects in desc_v1.

## Panel-by-panel coverage (locked sentence in panel of same beat; anchor = verbatim in beat file)
| panel | beat | sentences | in locked | beat-file anchor | text |
|---|---|---|---|---|---|
| 1 | B021 | 1 | NO (hinge-in, exempt) | yes | "You guessed it right." |
| 2 | B021 | 1 | yes | yes | "You can add one more number to every word." |
| 3 | B021 | 1 | yes | yes | "With two numbers, we can now place every word at a point on a plane." |
| 4 | B022 | 2 | yes | yes | "Think about the galleon. On our line, we had a place for it among the larger boats." |
| 5 | B022 | 1 | yes | yes | "Where could we move it to show its history?" |
| 6 | B023 | 1 | yes | yes | "Let's use the space above the line for boats whose designs go back a long way, and the space below for more recent designs." |
| 7 | B024 | 2 | yes | yes | "What about a yacht? Picture one with a modern design, about as big as the galleon." |
| 8 | B024 | 1 | yes | yes | "Where would it go?" |
| 9 | B025 | 2 | yes | yes | "And where would you put a runabout? It's a small motorboat, so it belongs on the modern side with the yacht, over toward the smaller boats." |
| 10 | B026 | 2 | yes | yes | "On the line, we could arrange these boats by size. On the plane, we can see how they compare both size and history." |
| 11 | B027 | 1 | yes | OPEN — see below | "Now draw an arrow from the center to each word." |
| 12 | B027 | 1 | yes | OPEN — see below | "Unlike a single number, two numbers start to point in a direction." |
| 13 | B027 | 1 | yes | OPEN — see below | "And a direction fits words and their meanings better than a single value." |
| 14 | B028 | 2 | yes | yes | "Think about a canoe and a kayak. Both are small boats with long histories." |
| 15 | B028 | 1 | yes | yes | "Which way would their arrows point?" |
| 16 | B029 | 2 | yes | yes | "They point almost the same way. Now look at the yacht." |
| 17 | B029 | 2 | yes | yes | "It's larger, and its design is more recent. Its arrow points a different way." |
| 18 | B030 | 1 | yes | yes | "With one number, we could only say bigger or smaller." |
| 19 | B030 | 1 | yes | yes | "With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history." |
| 20 | B031 | 1 | yes | yes | "Let's add a few more vessel words." |
| 21 | B032 | 2 | yes | yes | "The canoe and kayak pointed almost the same way. Their direction gave us a clue to their meaning." |
| 22 | B032 | 2 | yes | yes | "Now look at the canoe and the hovercraft. Their arrows point almost opposite ways." |
| 23 | B032 | 1 | yes | yes | "Yet both are boats." |
| 24 | B033 | 1 | yes | yes | "Let's keep that picture for later." |
| 25 | B033 | 2 | yes | yes | "Now, back to the tray. Can you spot another pair whose arrows point in similar directions?" |
| 26 | B034 | 2 | yes | yes | "Look at houseboat and speedboat. Their arrows point almost the same way." |
| 27 | B034 | 1 | yes | yes | "Which one would you expect to move faster?" |
| 28 | B035 | 2 | yes | OPEN — see below | "They're similar in size and history, but the speedboat is faster. Where could that show on this map?" |
| 29 | B035 | 2 | yes | OPEN — see below | "Slide the speedboat across the tray. Its size or history changes." |
| 30 | B035a | 2 | yes | OPEN — see below | "So speed needs its own direction, perpendicular to both. Can you find it?" |
| 31 | B036 | 1 | yes | yes | "You guessed it again." |

## Anchor OPEN lines (desc spoken line not verbatim in its beat file)
- OPEN panel 11 (B027): "Now draw an arrow from the center to each word." — B027.md:42 carries only the cut variant "Now draw an arrow from the center to each boat/word"; locked wording (TRANSCRIPT_LOCKED.md:16) not yet anchored in B027.md.
- OPEN panel 12 (B027): "Unlike a single number, two numbers start to point in a direction." — B027.md:42 notes sentences 2-3 are not in the cut span and quotes only fragments; full locked sentence absent from B027.md.
- OPEN panel 13 (B027): "And a direction fits words and their meanings better than a single value." — same as panel 12; B027.md:59 paraphrases ("direction fits words better than a single value"), not verbatim.
- OPEN panel 28 (B035): "Where could that show on this map?" — B035.md:13 header narration still has old wording "Where could we show that difference on this map?"; desc note itself flags "AUDIO OWED (old take: ...)".
- OPEN panel 29 (B035): "Its size or history changes." — B035.md:13 still "Its size or its history changes."; desc note flags "AUDIO OWED (old take: ...)".
- OPEN panel 30 (B035a): "So speed needs its own direction, perpendicular to both." + "Can you find it?" — no B035a beat file exists and neither sentence is in B035.md; desc note: "NEW BEAT, NO AUDIO YET (row 9221); motion PROPOSED". Anchor owed in B035.md or a new B035a.md.
- All other 25 panels (1-10, 14-27, 31): every desc sentence verbatim in its beat file (B021-B026, B028-B034, B036 checked sentence-by-sentence, normalized case/punctuation).

## Timing defects in desc_v1 (real, not transcript coverage)
- Panel 30 t0=249.9, t1=252.9 overlaps panel 31 t0=250.22, t1=251.08 entirely; panel 30 frame_t=249.7 is before its own t0. B035a has no audio yet (desc note), so its times are placeholders colliding with the B036 hinge-out — builder must re-time panel 30/31 once B035a audio lands (row 9221).
- No other panel overlaps; every other frame_t lies inside [t0, t1].

## Curiosity
- Weakest landing: B035 panel 29 "Its size or history changes." states the falsification abstractly while the tray picture (per B035.md OUR FRAMES cut-picture: static chips, no slide in cut) never shows a reading actually corrupt. PROPOSED row added to B035.md under UPDF-CTX-2043 (ghost-slide with size/history readouts visibly breaking, ARC-3) — question for Noema/main chat: should panel 29's still show the speedboat mid-slide with its size/history labels crossed/wrong, so the PDF itself teaches why sliding fails before panel 30 asks "Can you find it?"?
