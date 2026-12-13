# UPDF-DESC-U03-MOVES-FILL (row9565, cycle2115) — report

Producer finisher, local only, no GitHub/HQ. B041-B048 frozen untouched.
Target when parent commits: `plans/context/units/unit-03/desc_v1.json`;
verified copy built here as `cycle2115/work/desc_v1.json`.

## Verification (independent, scripted)
- Source: `cycle2105run/src/desc03.json`, byte-identical to `cycle2115/src/u3desc.txt`
  (18633 bytes, sha256 prefix `8d5f26029f75aea8`); src moves empty 31/31, keepout empty 31/31.
- Filled file: prior worker's `cycle2105run/work/desc_v1.json` (26851 bytes,
  sha256 prefix `364720206c86c84e`), copied byte-identical to `cycle2115/work/desc_v1.json`.
- JSON loads: yes. Panels: 31 (src 31, filled 31).
- moves nonempty: 31/31 (all strings, 36–211 chars, avg 100.5, 31/31 unique).
- keepout nonempty: 31/31 (all lists, 2–4 items each; 30/31 unique sets —
  panels 26/27 share the same keepout list).
- Diff vs src, field by field: only `moves` (31 panels) and `keepout` (31 panels) differ.
  `note` differs on 0 panels. beat, text, balloons, balloon_text, words, t0, t1,
  frame_t, frame, panel unchanged 31/31 each; top-level `version` and `beats` identical.
  Non-allowed diffs (anything beyond moves/keepout/note): **0**. Balloon text frozen: honoured.

## Spot-check: 5 panels, moves vs their text (concrete, not filler)
- Panel 3 (B021) "With two numbers, we can now place every word at a point on a plane."
  → moves: boat words leave the single line and settle as points spread over the 2D
  plane; camera tilts a bit, objects lift just above the table. Matches text.
- Panel 6 (B023) "…space above the line for boats whose designs go back a long way,
  and the space below for more recent designs."
  → moves: boats separate vertically from the line, long-history above, recent below.
  Matches text.
- Panel 11 (B027) "Now draw an arrow from the center to each word."
  → moves: arrows draw outward from the centre to each boat word on the plane. Matches.
- Panel 22 (B032) "Now look at the canoe and the hovercraft. Their arrows point
  almost opposite ways."
  → moves: attention shifts to canoe vs hovercraft, arrows almost opposite. Matches.
- Panel 29 (B035) "Slide the speedboat across the tray. Its size or history changes."
  → moves: speedboat slides across the tray, sliding visibly changes its size/history
  position. Matches.

## Honest remainder (gap not fully closed)
Moves break down as: 23 text-implied concrete descriptions, 1 PROPOSED
(panel 30, B035a, no audio yet), and **7 UNKNOWN placeholders**
(panels 1, 5, 8, 15, 23, 27, 31 — each `UNKNOWN — needs cut frames at <frame_t>`).
Those 7 are nonempty strings, so the formal measurable (moves+keepout nonempty
31/31, balloon text unchanged) is met, but they are not concrete screen-motion
descriptions and still need cut-frame reading before PDF. Keepout lists on those
panels are concrete (named labels/arrows/axes to keep balloons clear of).

## Counts
- sourced: 24 (23 text-implied + 1 proposed concrete moves; 7 UNKNOWN unsourced)
- duplicates: 0 (moves 31/31 unique; keepout 30/31 unique, panels 26/27 identical)
- gaps_closed: 55/62 substantive panel-fields (31 keepout + 24 concrete moves);
  62/62 nonempty formally; 7 moves gaps remain open
- json_writes: 0 (no scene/live JSON written; local desc copy only)
- plan_ready: no (7 UNKNOWN moves need cut frames)
