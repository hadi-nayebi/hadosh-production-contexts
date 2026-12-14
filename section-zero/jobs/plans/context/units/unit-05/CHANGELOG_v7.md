# Unit 5 storyboard v7 · CHANGELOG (UPDF-99-U05-V7, 2026-12-14)

Base: unit-05-storyboard-v6f.pdf (sha256 260bd1fb…, 31 pages, 46 panels; visuals STAMPED by Hadi 2026-12-14 04:05 "passes 80").
v7: 37 pages, 53 panels (27 film panels with balloons unchanged + 26 TARGET panels), transcript unchanged (TRANSCRIPT_LOCKED.md).

Page by page
- Page 1: score is the pdfscore computation (85 done + fresh check 14 counted only with this PDF's sha = 99; approval 1 open); no "HARD CAP 79" line; cover note STAMPED (Hadi 2026-12-14 04:05); names VISUAL_GRAMMAR_STANDARD.md; v7 change list.
- Pages 2–3 (new): VISUAL CHOREOGRAPHY & INTENT (CHOREOGRAPHY_v7.md), Gemini V4 item 1: 80% core (camera path per beat, spatial reveals, recurring motifs, persist/carry_over list, material progression) vs 20% freedom; matches plans/shared/VISUAL_REQUIREMENTS.md § Unit choreography → Unit 5, § Entering the computer, § The repeated reveal motif; boatness = reveal 1 of 4.
- Storyboard pages: new TARGET panels P104 (both kept prints recalled, backgrounds stripped: Gemini V4 item 2), P108 (B050 low side camera, axis grows, one lift, ghosts on 3 fastest + 3 slowest: F4, F5), P122 (B052 one swing to head-on, same colours: F7), P124 (print-frame ghost, then room beyond: F8), P126 (B054 first-print ghost, then the same far shot as P105: F13, F11), P134 (the average grows out of the origin: F14), P135 (boatness glow + one pulse: F16). P101, P102, P103, P107 re-rendered in one colour map (F7). P131/P132 with the full wire set, carrack and speedboat added (row 30145).
- Every panel description re-timed to beat-local seconds on the LIVE clock (CLOCK_TABLE_v2.md, live_clock_v2.json); every "PLANNED (no panel yet)" line replaced by its panel.
- VISUAL STORY rewritten (each sentence names its panel); WHY IT WORKS + v7 paragraphs (both prints, one colour map, low side lift, room, B054 pair, average arrival, keepsake, reveal motif).
- Flag page: FLAGS_V7_STATUS.md as plain lines (was raw markdown pipes on v6f page 28): H1–H5, F1–F16, Gemini V4 items, row 30145, each DONE with its panel.
- Transcript page unchanged.

Checks: build refuses a drawn count digit or road/highway/transformer (selftest 7 bad refused / 7 good passed); every balloon == locked text; max 2 balloons; visual_gate panel check 53/53 visuals, 0 duplicates; visual_gate --narration PASS 53/53; independent cross-check vs Noema's desc_noema_v1.json done 1.0 (NOEMA_XCHECK_U05_v7.md, on the candidate whose only difference is the page-1 score/checklist line); fresh check on the exact final bytes → fresh_status_v7.json.
Not in v7: film build of the TARGET panels (LAYER rows, wait AUDIO-BASE-100 by design); audio-lane note: B048 retake file not found locally by sha.

Fix round 1 (fresh check round 1 on e946386e: 51/53 CONFIRMED, 2 OFF; findings kept as fresh_check_v7_round1.md):
- P131 caption now quotes the line actually spoken during the wire stream ("Here in concept space, it stands for what these boats share"), not the average line.
- P120 foot caption raised clear of the blue frame (frames 468×260 so nothing touches).
- Storyboard labels on v5 panels now say "staging ref frame … (staging clock)"; choreography page no longer calls them current-film frames (note from the same check).
