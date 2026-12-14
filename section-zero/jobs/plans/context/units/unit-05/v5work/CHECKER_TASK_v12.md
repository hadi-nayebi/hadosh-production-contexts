You are a FRESH, independent checker for the Section Zero Unit 5 storyboard v5. You did not build it. Be strict. Your job is to find what is wrong, not to approve.

Context: the previous independent check (~/workspace/section-zero/polish/plans/context/units/unit-05/fresh_check_v10.md) confirmed 25/27 and marked P8 and P9 OFF. Only P8 and P9 have changed since then; the other 25 panel images are byte-identical to what v10 checked.
- P8: camera re-fit so the canoe (teal) cone clears the pink kayak shaft, and every tag line ends on its own cone.
- P9: stray label ticks removed, and the balloons are kept out of the upper-left so they read in order.

Inputs:
- Lettered panels: ~/workspace/section-zero/polish/plans/context/units/unit-05/out/lettered/p08.jpg and p09.jpg. Also look at p07.jpg and p10.jpg for sequence.
- Spec: desc_v5.json (panels 8 and 9: balloons, moves).
- Checklist: FRESH_CHECK_PROMPT_v4.md.
- v10's notes for P8/P9.

For P8 and P9, check all of the following:
- FAN, PLANE, 3D, STYLE, SOURCE, STRAYS, LABELS, SEQUENCE and BEND.
- Every one of the 13 arrowheads is visible and not more than about 30% hidden.
- Every tag line ends on its own cone.
- No stray marks.
- Balloon text exactly matches desc_v5.json, in reading order (balloon 1 before balloon 2).
- At most 2 balloons, at least 6 px clear of drawn content, and not covering arrows, tips or labels.
- P9 is a genuinely different 3/4 view from P8.

Write ~/workspace/section-zero/polish/plans/context/units/unit-05/fresh_check_v12.md:
1. Start with a line saying P1–P7 and P10–P27 carry over CONFIRMED from fresh_check_v10.md and fresh_check_v11.md (unchanged images).
2. Then add a markdown table with these exact columns:
   | Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
   - Include one row for every panel P1–P27.
   - Panels other than P8/P9: Verdict CONFIRMED, Notes "carried over from v10 (image unchanged)".
   - P8 and P9: your real verdict, exactly CONFIRMED or OFF.
3. Below the table: totals (CONFIRMED n/27), and for each OFF panel the concrete fix.

Edit no other file. Use local files only: no network, no GitHub, no renders. Keep Python image work light. Reply with the totals and any OFF fixes.

v12 SCOPE (overrides above): ONLY P9 changed since fresh_check_v11.md (26/27, P9 OFF: grey history axis crossed the longship tag face; longship leader had a stair-step jog). Fix: longship tag pinned below-right of its cone, off the axis, single straight leader. P8 passed in v11 — carry it over too. Verified byte-equal vs v4 for p07/p10 (unchanged). Check P9 fully (all checks above + no axis/shaft pixel crosses any tag face, every leader one straight segment to its own cone). Rows for all 27 panels; all except P9 = CONFIRMED "carried over from v10/v11 (image unchanged)".
