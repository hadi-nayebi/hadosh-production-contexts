# DATA-U07-COTTAGE (row 12073) — stone cottage 48/75

STATS: gaps_closed=0 json_writes=1 sourced_bullets=1

## CLAIMS
- Locked B067: timber cabin and stone cottage same size, same age (plans/context/units/unit-07/TRANSCRIPT_LOCKED.md:15); timber cabin = 48 sq m / 75 yr / wood.
- home_space.py:12 ('stone cottage',65,143,'stone') -> ('stone cottage',48,75,'stone'); grep '65,143' count 0 in file. Local intake edit, outside plans/ so not in this commit.
- Staging system/scenes/section-zero/b066-071.json: 4 seeded stone-cottage copies (lines 335/1749/2732/4228) floor_area_m2 65->48, age_yr 143->75; 5 why texts '(65 m2, 143 yr, stone)' -> '(48 m2, 75 yr, stone)'; grep '65 m2, 143' count 0; JSON parses.
- Landing: stage_writer enqueue 1797259174420-12073, spool sha cdaea84e48e7 != base 8796fa1ed304 (--base-from pristine work/12073/pristine, root work/12073/wt; base guard accepted).
- B067.md proof line appended (cottage-48-75 applied).
- Still owed: ray09 tip geometry at old centred (65,143) position, recompute when B067 visual layer builds; different-worker review.
