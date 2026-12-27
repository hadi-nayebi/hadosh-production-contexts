## Exits, per asset (Unit 2 v1)

| Asset | Local frames Cut 13 → v1 | Cut 13 exit | v1 exit | Reason |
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

Neighbourhood check (kit/exits.py, 5 s window, film frames incl. Unit 1 FINAL): Cut 13 flags 0, v1 flags 0.

Wider check (30 s window, across the Unit 1 -> 2 join): Cut 13 flags 4, v1 flags 0.
- Cut 13 (30 s): word: WORDS shrink @1111 vs ID cards canoe / yacht / galleon dissolve @1775 (22.13 s)
- Cut 13 (30 s): number: "1, 2, 3…" shrink @1111 vs counter "4" dissolve @1775 (22.13 s)
- Cut 13 (30 s): prop: folding rule with "twice" dissolve @2790 vs carriage jaw, witnesses, wings shrink @3510 (24.0 s)
- Cut 13 (30 s): prop: folding rule with "twice" dissolve @2790 vs stops 1-3 shrink @3633 (28.1 s)