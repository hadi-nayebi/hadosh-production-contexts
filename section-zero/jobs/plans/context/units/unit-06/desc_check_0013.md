# Unit 6 desc check — UPDF-CTX-0013 (row 10424) 2026-12-13 ~00:15 EST

Sources: units/unit-06/TRANSCRIPT_LOCKED.md (locked Hadi 2026-12-12 23:53, table lines 11–20), panels_v1.json (20 panels), CLOCK_TABLE.md, desc_check_2343.md (row 10311, pre-lock v3).
Gate re-run this pass: `python3 context/transcript_check.py context/units/unit-06` → exit 0, "22 sentences, 20 panels, 0 defects (TRANSCRIPT_LOCKED.md vs panels_v1.json)". The 31/11-defect reading in the task brief is superseded: the parser now takes narration = first table cell and point-number beat ids (context/transcript_check.py load_transcript comment CTXREV-0013), so "kept verbatim" meta (x8) and B060's EDIT meta are no longer parsed as speech and B059.1 is no longer an orphan. Real spoken lines only: 22 sentences.

## Panel-by-panel vs locked lines

| panel | beat | balloons (locked wording) | verdict | t0–t1 (s) | frame_t |
|---|---|---|---|---|---|
| 1 | B057 | Our workshop map had a limit. | CONFIRMED text | 370.07–371.45 | 371.4 |
| 2 | B057 | The houseboat and the cutter came close on size, age, and speed. | CONFIRMED text | 371.89–375.07 | 375.1 |
| 3 | B058 | One was designed to be a home. / The other was built to patrol. | CONFIRMED text | 375.8–379.18 | 379.1 |
| 4 | B058 | Where could we put that difference on our three axes? | CONFIRMED text | 379.82–382.16 | 382.0 |
| 5 | B059 | We could describe these boats with many more properties. | CONFIRMED text | 382.87–385.39 | 385.4 |
| 6 | B059 | We chose three because we can picture three dimensions at once. | CONFIRMED text | 385.91–388.85 | 388.8 |
| 7 | B059.1 | So let's choose a different three. | CONFIRMED text — NOT BUILT, no take/window | None–None | 390.8 |
| 8 | B060 | Try price, how much a boat can carry, and the time people spend on board. | CONFIRMED text — AUDIO OWED, t0/t1 are the pre-lock take | 389.6–392.58 | 392.0 |
| 9 | B060 | Together, they turn boats with similar uses toward similar directions. | CONFIRMED text — AUDIO OWED, t0/t1 are the pre-lock take | 392.88–395.54 | 395.3 |
| 10 | B061 | Some boats carry goods. | CONFIRMED text | 396.31–397.55 | 397.4 |
| 11 | B061 | Others are built for sport or patrol. | CONFIRMED text | 397.95–399.69 | 399.6 |
| 12 | B061 | A cruise ship and a houseboat both make room for people to stay aboard. | CONFIRMED text | 400.25–403.45 | 402.9 |
| 13 | B062 | Look at the houseboat. / That little step from the tip of boatness sets it apart. | CONFIRMED text | 404.18–408.38 | 408.2 |
| 14 | B062 | Where does that direction come from? | CONFIRMED text | 408.98–410.6 | 410.3 |
| 15 | B063 | Let's take a copy of that little step back to the common origin. | CONFIRMED text — picture SKELETON, not built | 411.31–414.93 | 414.6 |
| 16 | B063 | As the copy grows, it still points the same way. | CONFIRMED text — picture SKELETON, not built | 415.45–418.25 | 418.0 |
| 17 | B064 | That step points toward the idea of a house. | CONFIRMED text | 418.98–421.7 | 421.4 |
| 18 | B064 | It is part of what makes the houseboat a boat you can live on. | CONFIRMED text | 422.18–425.64 | 425.2 |
| 19 | B065 | As we draw closer, the house arrow resolves into a cluster. | CONFIRMED text — picture SKELETON, not built | 426.39–430.01 | 429.9 |
| 20 | B065 | The direction we followed was its average. | CONFIRMED text — picture SKELETON, not built | 430.57–432.61 | 432.5 |

- Coverage: 22/22 locked sentences present, exact wording, correct beat; 0 orphan panel texts; 0 missing panels; 0 wrong-wording panels. Panels 3 (B058) and 13 (B062) carry 2 balloons (the ≤2 cap); all others 1. balloons == balloon_text on 20/20.
- Status split: 15 built / 4 skeleton (15,16 B063; 19,20 B065) / 1 not built (7 B059.1). Text CONFIRMED ≠ picture confirmed on those 5.
- Panels 8–9 (B060): balloons are the locked composite-axes lines, but the staging take still says the pre-lock "Here we can choose a different view…" (note field; CLOCK_TABLE.md B060 row) — AUDIO OWED, row 10372.
- Panel 7 (B059.1): locked line + ~2 s silent dial roll (TRANSCRIPT_LOCKED.md:14); picture is a placeholder frame from staging B060, slot machine not built (note field).

## Fields the builder has not supplied (merge blockers for a desc)

- keepout: field absent 20/20 (empty count 20). moves: absent 20/20. desc/description/motion/camera: absent 20/20. note: empty 17/20 (only panels 7,8,9 carry notes).
- So panels_v1.json proves wording + timing + one frame per panel only; balloon placement (keepout), motion during the line, and camera are unverifiable from it. A PDF merge from this file alone cannot be checked panel-vs-picture beyond the single frame_t still.

## Clock sanity (CLOCK_TABLE.md vs panels_v1.json, recomputed)

- Beat windows contiguous 369.82–433.12, no gaps/overlaps; speech lead +0.25 s on all 9 windowed beats, tail +0.46…+0.52 s. Uniform lead = placed-take offset, internally consistent.
- frame_t inside its beat window: 19/19 windowed panels. Frame vs speech end: panels 2 (+0.03 s) and 5 (+0.01 s) sit just into the tail; the rest land 0.05–0.58 s before speech end — sane stills, none in a neighbouring beat.
- Panel 7 breaks the clock: t0/t1 null, frame_t 390.8 lies inside B060's window (389.35–396.06), 1.45 s after the B059/B060 seam and after panel 8's speech start (389.60). CLOCK_TABLE.md's "B059.1 sits at its proposed moment (B059/B060 seam)" is therefore wrong as stated — the placeholder frame is mid-B060, not at the seam. Panel order is non-monotonic in time at 7→8.
- Panels 8–9 timings belong to the old take: panel 8 fits 15 locked words into 2.98 s (5.03 words/s vs 3.0–4.4 on every other panel) — do not reuse t0/t1 for the locked lines; re-time from the row-10372 take. Same for panel 7 once B059.1 gets a window (it shifts B060 onward).

## Exact merge spec for the builder

1. Keep all 20 panels and all balloon texts unchanged — wording is locked-exact; no panel to add, drop, split or reword. Panels 3 and 13 stay 2-balloon.
2. Panel 7: mark NOT BUILT in the PDF (no slot-machine picture exists); replace frame_t 390.8 placeholder or label it "staging B060 frame, not B059.1"; add t0/t1 + ~2 s silent-roll span only when row 10372 lands the beat window.
3. Panels 8–9: keep locked balloons, flag AUDIO OWED (row 10372) on the page; discard t0/t1 as locked-line timings, re-derive from the new take's ASR.
4. Panels 15,16,19,20: flag SKELETON picture (B063 copy-to-origin, B065 cluster/average not built to final look).
5. Add per-panel desc + moves + keepout (20/20 currently absent) before claiming panel-vs-picture fidelity; until then the PDF is a wording/clock storyboard, not a visual-fidelity anchor.
6. Fix CLOCK_TABLE.md's B059.1 seam sentence (frame 390.8 is inside B060, see above) or move the placeholder frame to ≤389.35.

## Beat-file anchoring (B057–B065 + B059.1 vs locked lines)

- All 22 locked sentences exact-string present in their beat files context/B0NN.md (10/10 beats), as in desc_check_2343.md; B060 and B059.1 already carry locked governing rows (CONVERGE-0005-1213).
- Mismatch found: B057,B058,B059,B061,B062,B063,B064,B065 (8 beats) had zero TRANSCRIPT_LOCKED references — verbatim lines with no lock anchor, so a future pass could treat them as editable. This run appends a sourced UPDF-CTX-0013 governing row to each (src units/unit-06/TRANSCRIPT_LOCKED.md:1 + its table line). No OPEN gap needed: wording already matches; the gap was provenance, now closed by the row.
- Curiosity PROPOSED row added to B061 (weakest proof beat: groups asserted while the composite axes do no visible sorting; only beat with no curiosity row) — ARC-8.
