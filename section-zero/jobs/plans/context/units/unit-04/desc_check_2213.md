# Unit 4 desc_v1 check — UPDF-CTX-2213 (row 9895), 2026-12-12 22:16 EST

Checker: Context worker, did not build desc_v1.json (make_desc_v1.py / build_pdf_u04.py, landed 22:07–22:08).
Ground truth: TRANSCRIPT_LOCKED.md (Hadi locked 21:03; spoken lines B036 s2–B048, lines 9–21).
Desc: desc_v1.json v1, 18 panels, balloons = balloon_text verbatim.

## Gate runs (real exit codes, no pipe)
- `python3 context/transcript_check.py context/units/unit-04` → exit 1: "25 sentences, 18 panels, 5 defects (TRANSCRIPT_LOCKED.md vs desc_v1.json)".
- `python3 context/consolidation_check.py context/units/unit-04` → exit 1: "1 defect(s), version v1" — the single defect is the transcript gate above (first 3 defects quoted); no other consolidation defect.

## Verdict: 5/5 defects are META, 0 real dropped/changed spoken sentences
Locked spoken sentences = 22 (B036 1, B037 3, B038 3, B039–B042 1 each, B043 2, B044 2, B045 3, B046 1, B047 2, B048 1).
Desc balloon sentences = 23 = 22 locked exact + panel 1 hinge-in "You guessed it again." (Unit 3 last line, note says hinge-in, gate-exempt).
Gate counted 25 "sentences" because its parser reads edit/hinge annotations as speech and drops the B036 line:

| # | gate defect | class | evidence |
|---|---|---|---|
| 1 | B038 'edit was its mark stays put' has no panel | META | TRANSCRIPT_LOCKED.md:11 trailing `EDIT (was: "Its mark stays put. …")` — the superseded wording, not spoken. Spoken B038 = panel 5 "Watch the speedboat rise." + panel 6 "Its mark on the tray stays put." / "Speed changes without touching size or history." — exact. |
| 2 | B038 'speed can change on its own because its axis is perpendicular…' has no panel | META | Same EDIT parenthetical, TRANSCRIPT_LOCKED.md:11. Deliberately cut wording (repeats B035a); must NOT be lettered. |
| 3 | B044 'edit was where does that show up plants purpose before b046 uses it' has no panel | META | TRANSCRIPT_LOCKED.md:17 `EDIT (was "Where does that show up?" — plants "purpose" before B046 uses it)`. Spoken B044 panel 13 exact incl. "Where does that purpose show up?" |
| 4 | B048 'closing hinge' has no panel | META | TRANSCRIPT_LOCKED.md:21 trailing `(closing hinge)` label. Spoken B048 panel 18 exact. |
| 5 | B036 panel 2 text not in transcript: 'we need a third number pointing straight up from the tray' | META (parser) | Sentence IS TRANSCRIPT_LOCKED.md:9 verbatim. Parser regex `^(B\d{3}[a-z]?)(?:s\d)?\s{2,}` cannot match `B036 s2  …` (space before s2), so the whole B036 line is unparsed and its exact panel reads as orphan. |

## Panel-by-panel vs TRANSCRIPT_LOCKED.md (balloon_text verbatim)
| panel | beat | t0–t1 (screen) | balloon text | verdict |
|---|---|---|---|---|
| 1 | B036 | 250.3–251.1 | You guessed it again. | hinge-in (Unit 3 line, exempt) |
| 2 | B036 | 251.42–257.36 | We need a third number, pointing straight up from the tray. | exact |
| 3 | B037 | 257.96–259.8 | Let this grid mark a reference speed. | exact |
| 4 | B037 | 260.02–263.38 | The speedboat points above it. / The slower houseboat points below. | exact |
| 5 | B038 | 264.04–265.32 | Watch the speedboat rise. | exact |
| 6 | B038 | 265.58–272.44 | Its mark on the tray stays put. / Speed changes without touching size or history. | exact |
| 7 | B039 | 273.4–276.9 | What would our map look like if we gave every vessel a number for speed? | exact |
| 8 | B040 | 278.0–279.94 | Let's keep a picture of this pattern, too. | exact |
| 9 | B041 | 280.78–282.88 | Which two arrows still point almost the same way? | exact |
| 10 | B042 | 283.5–285.3 | Look at the houseboat and the cutter. | exact |
| 11 | B043 | 286.16–287.42 | This cutter patrols the coast. | exact |
| 12 | B043 | 287.72–291.02 | On our map, it comes close to the houseboat in size, history, and speed. | exact |
| 13 | B044 | 291.74–294.96 | But the houseboat was designed to be a home. / Where does that purpose show up? | exact |
| 14 | B045 | 295.7–298.66 | Move it this way, and its size changes. / This way changes its history. | exact |
| 15 | B045 | 298.96–300.2 | Lift it, and its speed changes. | exact |
| 16 | B046 | 301.6–304.92 | To give purpose a direction of its own, we'd need a fourth number. | exact |
| 17 | B047 | 305.64–310.3 | Where could its arrow go? / There's no direction left in this room that's perpendicular to all three. | exact |
| 18 | B048 | 311.06–314.52 | Let's step inside the computer and look at our map another way. | exact |

18/18 panels exact (17 locked-content panels + 1 hinge-in); 0 changed, 0 missing, 0 extra spoken sentences. Max 2 balloons/panel. Panel images panels_v1/p01–p18.jpg exist 18/18. Audio owed (locked wording lettered, staging take still old): panels 2 (B036), 6 (B038), 13 (B044) — desc audio_owed=true, matches the 3 EDIT lines.

## Merge spec for builder (exact)
Panel text changes: NONE. Do not add any of the 5 defect strings to any panel; they are edit notes / hinge label / parser artefact.
The fix belongs in the gate, not the desc (parent/next row, transcript_check.py load_transcript):
1. Beat-line regex: allow `B036 s2` — e.g. `^(B\d{3}[a-z]?)(?:\s*s\d)?\s{2,}(.+)$`.
2. Before sentence-splitting a beat line, strip a trailing `EDIT (was: …)` / `EDIT (was …)` annotation and a trailing parenthetical hinge label `(closing hinge)` / `(opening hinge)`.
3. Planted tests: (a) unit-04 as-is → exit 0, 22 sentences, 18 panels; (b) delete panel 6 second balloon in a temp copy → exit 1 naming 'speed changes without touching size or history'; (c) a beat line with EDIT note but a dropped spoken sentence → still exit 1 (meta strip must not hide real drops).
Until that lands, consolidation_check unit-04 stays exit 1 on this false defect — quote desc as transcript-exact 22/22 from this file, not from the gate.

## PDF-ready?
Transcript layer: YES — desc_v1 is exact to the locked transcript, hinge-in labelled, audio-owed panels named.
Whole PDF: NOT yet 80%-stampable on this check alone — consolidation_v1 fresh_check done=0.0 (not run), clock done=0.8 (no CLOCK_TABLE.md row diff), and the gate exit 1 above must be fixed or explicitly waived by the builder so the score is not quoted on a red gate. Building the PDF from desc_v1 will not letter any wrong words.

## Beat-file anchoring (this row)
B036–B048 beat files: only B040.md mentions Unit 4 (desc_noema_v1, row 9758); none mention desc_v1 panels. Weakest file B048.md (184 lines, shortest of the 13) got ONE sourced anchor row (panel 18) + ONE PROPOSED curiosity row (ARC-4→ARC-5) under pass UPDF-CTX-2213.
