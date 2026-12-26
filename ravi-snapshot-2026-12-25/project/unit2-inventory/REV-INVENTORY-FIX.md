# REV-INV-U2-FIX: review of the corrected Unit 2 inventory draft

- **Job:** REV-INV-U2-FIX (review, video, U2, request H133). It reviews INV-U2-DRAFT-FIX, which regenerated `INVENTORY-DRAFT.md` / `.json` through `make_draft.py`: 26 items, 104 rows, self-score 86.
- **Reviewer:** subagent 0da5d435, 2026-12-25, about 02:42–02:55 EST.
- **Method:** I read the JSON and MD and checked them against every item in `REV-INVENTORY-DRAFT.md`.
  - Pixel re-checks were done on the existing `rev-draft/` crops and frames only (1280×720; crops at 4× zoom, divided back). There was no ffmpeg, no frame extraction and no Blender.
  - Python ran under `cpu.lock`, with nice applied.

## Verdict: **RIGHT WAY**

Every correction and every gap from the first review is applied, and the draft was regenerated from its sources (no hand edits). Where the draft says a value is inferred, the inference is stated, and section 6 assigns it to the FIX1 dump to confirm. Three small doc and consistency follow-ups are listed below. None of them feeds a wrong number into a build job.

## Checklist against REV-INVENTORY-DRAFT

| Item | Result | Evidence |
|---|---|---|
| 594 = 297 faded + 297 Clear plates | PASS | Totals table. `DISSOLVE-METHOD.md` l.8 and l.151–154, `PREP.md` l.38 and `RENDER-ROUTE.md` l.40 all now say 297 + 297; no "594 copies" remains. |
| 7 exits are 2-key shrinks, right motion; shortcut for the scale-hide gap and leftovers | PASS | U2-23/47/53/57/69/87/92 each state the 2-key shrink, the faults and their own gap: X1 11, X2 6, X3 9, X4 11, X5 1, X6 0, X7 1 frames, with object counts 35/7/30/130/7/14/7 = 230. |
| Only the walnut roll fades (29 objects) | PASS | Totals table, U2-58, section 5.1. The 7 flight rows are marked as "Cut-13 'fade up' wording; v1 alpha flat 1.0". |
| Density on one method | PASS (wording flag F2) | U1 8.41 (38/45.2 s), U2 9.17 (84/91.6 s). I confirmed 9.93 in `pacing.json` is B019's length in seconds, so **9.2 is correct**. Stills 3.47 s (f795–898) and 3.10 s (f2621–2713); moving 48%/46%; peak 4/4; ≥3-motion run 0.53/0.90 s. Per-beat tables are given for both units. |
| Emphasis word by word | PASS (consistency flag F3) | 18 Unit 1 words (15 on time, 2 generic, 1 none) and 46 Unit 2 words (31 on time, 14 generic, 1 none), each with its frame, motion and offset. "canoes?" f1018 is listed as none. |
| "galleon" ≈23–24 px, fail | PASS, re-measured | On `crop-galleon800.png` ÷4: 'l' top to baseline = 103/4 ≈ **26 px** ascender, x-height 71/4 ≈ **18 px**. These match the first review; the cap-equivalent is about 23–24 px against the 20 px standard. |
| "c. 1600" 26 px, pass | PASS, re-measured | Digit rows in `crop-c1600.png` ÷4 ≈ 26–27 px, at or above the 24 px readout floor. |
| Size guide words | PASS | I14 and U2-66 carry the fail. New row U2-104: "smaller"/"larger" lowercase (x-height 18, ascender 26 px), "SIZE" 25 px caps, against 16 px CAPITALS in the axis colour. |
| 7 of 11 flights under the 80 px apex | PASS | Rise values sit in the rows: U2-12 54.7, U2-38 9.8, U2-40 49.0, U2-41 56.0, U2-60 66.8, U2-62 45.5, U2-64 5.1 px. U2-05/10/14/19/70 stay shortcut for per-frame linear keys. |
| Corner drops and collision | PASS, re-checked | `sheet-cardgalleon.jpg`: the tray is empty at 714/718/721; the galleon card appears **full size at the tray's top-left corner at 724** and slides diagonally to land at 737. There is no dot and no apex, so the draft's flight frames 721–737 are right. The collision at f1573 is row U2-103. |
| Bounces keyed every frame | PASS | New row U2-102. |
| Clear plates as their own item and row | PASS | New item I26 and row U2-101. Dead curves are row U2-100 (230 exit + 76 flight objects). The scale-hide gap is row U2-99. |
| Gold arrow row describes FIX1 | PASS | U2-69 gives shipped 1681–1695 and the FIX1 hold to 1697 / hidden at 1712 separately, marked as never rendered. |
| Hold durations | PASS | U2-28 520–602, U2-46 959–1037 (two stills), U2-56 1395–1408 (0.47 s), U2-73, U2-94 and U2-97 are taken from pixel stills. |
| Counts | PASS | Rows 98 shortcut + 6 right = 104. Items 25 shortcut + 1 right = 26. 0 unsure. |
| Downstream (sections 5–6) | PASS | Fade scope is 1 group. Exits get hide_render at the shrink end. Flights get sparse keys plus an origin and apex for the 7. Labels go to 20 px / 16 px caps. The galleon group gets one control. The dump-confirm list is complete. |

## Follow-ups (small, non-blocking; one atomic doc edit, under 5 min)

- **F1 Stale exit wording.**
  - `PREP.md` l.38 still says "Unit 2 groups leave by alpha dissolve … vs Unit 1 shrink".
  - `RENDER-ROUTE.md` l.40 still says "Unit 2's alpha-dissolve exits use a second view layer", next to the new count note.
  - In v1/FINAL the exits are 2-key shrinks and only the walnut roll fades, so the "two view layers doubles render cost" trap now applies to about 16 frames at most (Cut-13 f1478–1493). Reword both lines.
- **F2 Density label.** The section heading says "pixel method on both shipped MP4s", but the method line (correctly) says onsets come from F-curves. For Unit 2 those curves are the Cut-13 curves remapped to v1, not FIX1; only the stills are pixel-based.
  - Say so in the heading.
  - Rerun `pacing.py` on the FIX1 dump, which is already in section 6 / PACING limits.
- **F3 Emphasis window.** The stated window is −31…+15 f, but B016 "larger." is marked on_time at offset −34, presumably as "emphasis already active", which the status line allows.
  - Add the rule used to that row, or mark it generic. This is 1 word and changes no verdict.

## Independent completeness score: **83 / 100** (self-score 86)

Same ten criteria, 10 points each:

| Criterion | Score | Why |
|---|---|---|
| Picture change → row | 10 | |
| Curves read | 8 | FIX1 not yet read at all. |
| v1 changes applied | 9 | |
| Construction facts | 8 | |
| Verdict / right way / citation | 10 | |
| Leftovers as rows | 9 | |
| Label / arrow measured | 6 | |
| Motion grammar | 7 | |
| Density one method | 8 | Mixed onset source (F2). |
| Emphasis listed | 8 | Window inconsistency (F3). |

The remaining points depend on the FIX1 dump: canoe, yacht and rank label px, arrowhead size, grow-from-dot on every flight, and any other path overlaps.

## Cited practice

- Blender Manual: Outliner restriction toggles / `Object.hide_render` for absence; Graph Editor Bake/Decimate for sparse authored keys.
- Thomas & Johnston: arcs and slow-in/out.
- House standards: `section_zero_standards` (labels style B, motion grammar, world-space rule).
- `section_zero_unit_upgrade` (Hadi 02:17): list first, then a pacing/density check against Unit 1.
