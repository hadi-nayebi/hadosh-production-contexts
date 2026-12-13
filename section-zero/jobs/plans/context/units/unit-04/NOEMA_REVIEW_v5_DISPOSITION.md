# NOEMA_REVIEW_v5 flags F1–F8 — disposition against Unit 4 PDF v5 (row 11572)
Worker: Ravi, 2026-12-13 16:08 EST. PDF: unit-04-storyboard-v5.pdf, 16 pages, sha256 e628b149556b… (matches row 11572).
Method: PDF is image pages (pdftotext = 0 lines), so page evidence = build_pdf_u04_v5.py page construction
(p1 status+transcript, p2 P1–P4, p3 P5–P8, p4 P9–P12, p5 P13–P16, p6 P17–P18+timeline, then written-description,
PROPOSED, strengths/weaknesses, appendix pages) + desc_v5.json (the exact text/times rendered) + appendix_v5.json.
No PDF re-render: other UPDF renders were running (u03 warm_png, u05/u10 Blender via render_slot.sh).
Noema's limit stands: she did not read the finished PDF (NOEMA_REVIEW_v5.md), so the cross-check item
cannot rise on her review; this disposition is Ravi checking her flags, not her page/panel verdict.

## F1 B036 span vs s2 split — PARTIAL, defect remains
P1 (hinge-in "You guessed it again.") and P2 (B036 s2, 11 words) both carry caption "spoken 250.3–254.5 s"
(p2; desc_v5 panels 1–2 t0/t1 identical). The sentence split exists only in the timeline text (p6):
hinge 250.3–251.1 s, but that same text says unit speech "starts 251.4 s" while the red line is drawn at
251.10 s (build_pdf_u04_v5.py draw_timeline) — 251.4 vs 251.1 contradiction inside the PDF.
Fix: per-sentence spoken times on P1/P2 captions (or label caption "whole beat incl. hinge-in") and 251.4→251.1.

## F2 EDIT vs OLD-take audio owed (row 9551) — RESOLVED in film/balloons, stale text defect remains
desc_v5 audio_owed = 0/18; P2/P6/P13 balloons are the locked B036/B038/B044 wording; cover (p1) and appendix
"Audio" say locked takes landed on staging (9551, f290aca). BUT the written-description moves text still says
"AUDIO OWED: today's take says the old line" (P2) and "…old two sentences" (P6) — pre-9551 text inside v5.
Fix: delete both sentences in desc moves; rebuild.

## F3 stale approx screen 4:16–5:30 — NOT a PDF defect
That line is in TRANSCRIPT_LOCKED.md labelled "before edits". PDF p1 transcript uses post-9551 screen times
250.3 (B036) … 310.8 s (B048 end), matching desc_v5 beats. No change needed in the PDF; source note is
accurate as a pre-edit record.

## F4 cut-clock leakage — PARTIAL, defect remains
P18 (p6): cut times are explicitly labelled "cut" in the moves text (composition cut 303.4 s, move
300.8→305.8 s, screen-fill cut 305.2 s) and the caption gives screen spoken 307.4–310.8 s / frame 310.6 s —
labelled, not leakage. BUT the camera-tail sentence "Our staging film at 314.3 s still holds the flower…
next frame 315.0 s black" is pre-9551 screen time (B048 now ends 310.82 s) — stale.
P8 (p3): flash/snapshot times in moves (278.62/278.6/279.33/279.7 s) and appendix "Balloon placement"
(279.33/278.6 s) are pre-9551 screen times, not the cut flash 265.13–265.34 s; spoken is now 273.4–275.3 s,
frame 274.7 s. Fix: retime P8/P18 moves + appendix by the 9551 retime; keep "cut" labels.

## F5 cross tally — VALID, corrected
NOEMA_CROSSCHECK_v5.md table rows count 9 AGREE / 2 PARTIAL (B039, B041) / 2 DIFFER (B043, B044), not
"8 agree, 3 partial, 0 contradictions" (which also sums to 11 of 13). Corrected in NOEMA_CROSSCHECK_v5.md
and in consolidation_v5.json noema evidence (via recompute_consol_v5.py). The 2 DIFFER rows are motion
differences where Noema lacked the locked text; 0 contradictions of PDF facts still holds.

## F6 shorter-skeleton half-true — VALID (CLOCK_TABLE only)
CLOCK_TABLE.md result sentence claims B043–B048 are shorter skeleton takes than the cut. Screen vs cut
durations there: B043 4.86<6.20, B044 3.22<3.28, B045 4.50<5.80 shorter; B046 3.32>2.86, B047 4.66>4.64,
B048 3.46>3.02 longer. Half-true as flagged. The whole table is also pre-9551 (see below), so the sentence
must be rewritten when the table is regenerated, not patched alone.

## F7 frame time = span end −0.25 undefined for multi-panel beats — VALID for CLOCK_TABLE claim
PDF captions define frame_t per panel, but CLOCK_TABLE.md's "every panel frame time = span end − 0.25 s"
is false for first-of-pair panels: P1 250.87 (end−0.25=254.24), P3 257.78 (261.38), P5 263.32 (267.69),
P11 282.56 (286.16), P14 294.70 (296.25); second panels P2/P4/P12/P15 ≈ end−0.25, P6 267.59 vs 267.69.
Fix: state the real convention (first panel = mid-beat moment, second ≈ end−0.25) in the regenerated table.

## F8 B043–B048 skeleton, not final/cross-reviewed — LABELLED in PDF, cross-review still owed
P11–P18 carry "NEW VISUAL (not yet in film)" tags (p4–p6) with staging build rows 11151–11201; appendix
"Skeleton convention" + "Film status per panel" name the black card/placeholder captions. Not a PDF defect.
What remains true: Noema has not cross-reviewed these panels in the finished PDF — that is the open part of
the cross-check item. Route for her: local file plans/context/units/unit-04/unit-04-storyboard-v5.pdf
(16 pp, sha e628b149556b…) or panels_v5/p01–p18.jpg + desc_v5.json; no Drive/blob route needed.

## Extra defects found while dispositioning (same class: pre-9551 move times in v5 description pages)
Moves text with absolute times outside the panel's spoken window: P2 (257.0/257.1), P6 (272.2),
P7 (276.65/278.6), P8 (278.6–279.7), P10 (283.94/284.75; spoken 278.9–280.7), P11 (black card 286.2–291.7;
spoken 281.6–286.4), P18 (314.3/315.0). 7 of 18 panels. CLOCK_TABLE.md is entirely pre-9551 (13/13 rows,
B036 250.30–257.36 … B048 311.06–314.52) while desc_v5/appendix are post-9551 — consolidation_v5 clock
evidence claiming the table was re-measured for v5 was wrong; a stale banner now heads CLOCK_TABLE.md.

## Honest score (recompute_consol_v5.py, weights 100)
Cross-check stays 0.4/1 (Noema independent-description diff only; finished-PDF review still open).
Description 1.0→11/18 (7 panels with stale move times/AUDIO OWED text), clock 1.0→0.5 (desc/appendix
post-9551 correct, CLOCK_TABLE 13/13 rows pre-9551). Comic stays 0.95 (P7–P9 arrows greener than frame).
Score 95.25 → 84.4. NOT 99, and not presentable as 99.
Exact path to real 99: (1) retime/fix moves text P2/P6/P7/P8/P10/P11/P18 + appendix P8 + timeline 251.4;
(2) regenerate CLOCK_TABLE post-9551 with F6/F7 corrections; (3) rebuild PDF (v6) when no other UPDF
render is running, fresh-check changed text pages; (4) Noema reads the finished PDF and verdicts pages/panels
(cross-check 0.4→1.0, +3.0); (5) comic P7–P9 arrow colour fixed or fresh-confirmed (0.95→1.0, +0.75) —
without (5) the ceiling is 98.25 even with everything else perfect; Hadi's 1% stays his.
