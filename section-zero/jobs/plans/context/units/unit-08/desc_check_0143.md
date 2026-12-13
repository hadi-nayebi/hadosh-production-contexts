# Unit 8 anchor check — row 10842 UPDFCTX-U08-0143 (2026-12-13 01:47 EST)

Newest transcript used: **TRANSCRIPT_v3.md** (landed 01:55-dated, after v2; brief named v2 — v3 supersedes, ending rebuilt, rest unchanged). Hadi has not locked Unit 8; nothing here edits the transcript or unit-08.json (main chat owns both).

## Transcript beats vs beat files

| beat | spoken line (v3) | context/<beat>.md | line in beat file? (grep) |
|---|---|---|---|
| B079.1 | "Now add every concept we know, each with a direction of its own." | exists (472 lines) | PARTIAL/OLD: `grep -F "each with a direction of its own"` = 0 hits; file line 25 carries older wording "Now add every concept we know. Keep only where each arrow points: the tips cover a ball." |
| B079.2 | "Language models like GPT hold their concepts in about twelve thousand dimensions." | **MISSING** | no file; parent B079.md: `grep -F "twelve thousand"` = 0 hits |
| B079.3 | "That's far more than we can draw. We're seeing only a sliver of each arrow. We'll come back for the rest." | **MISSING** | no file; parent B079.md: `grep -F "sliver"` = 0 hits |
| B080 | "No one placed these directions by hand. A model learns them from patterns in its training text." | exists (810 lines) | MISSING/OLD: `grep -F "No one placed"` = 0, `grep -F "learns them from patterns"` = 0; file line 24 carries cut wording "These are a few examples from English. A language model learns directions like these from patterns in its training text." (`grep -F "training text"` = 18 hits) |
| B080.1 | (silent — fly-over) | **MISSING** | silent beat, no file |
| B082.1 | "Some steps are shared. The step from man to woman also takes brother to sister, and king to queen." | exists (510 lines) | PARTIAL/OLD: `grep -F "Some steps are shared"` = 0; file line 22 "Some steps work all across the ball. Among people, the step from man to woman also takes brother to sister, and even king to queen." (`grep -F "man to woman"` hits line 22) |
| B082.2 | "Boat to boats. Sail to sailed." | exists (473 lines) | PARTIAL/OLD: file line 25 "Other steps do the same: among things people make, boat to boats; among things people do, sail becomes sailed." — v3's clipped form absent as a line |
| B082.3 | "One direction, reused by many pairs of words." | exists (485 lines) | PARTIAL/OLD: `grep -F "reused by many pairs"` = 0; file line 22 "Each step is one direction, shared by many pairs of words, all over the ball." |
| B082.4 | (silent — arrows thin back to the 13) | exists (616 lines) | CONFLICT: file line 25 still carries spoken narration "Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house." — v3 makes this beat silent, and the old line narrates what the picture shows (Hadi 01:43 rule) |
| B082.5 | "Here are our thirteen again. Every name on them is an English word." | **MISSING** | no file; parent B082.md: `grep -F "thirteen again"` = 0, `grep -F "English"` = 0 |
| B082.6 | "But English is only one way to name these ideas." | **MISSING** | no file |
| B082.7 | (silent, ~3 s hold — pullback) | **MISSING** | silent beat, no file |
| B082.8 | "Everything we've drawn sits in one corner of a much bigger space. Other languages need room of their own." | **MISSING** | no file; parent B082.md: `grep -F "much bigger space"` = 0 |

Counts: 13 transcript beats checked (10 spoken, 3 silent). Beat files missing: **7** (B079.2, B079.3, B080.1, B082.5, B082.6, B082.7, B082.8). Spoken lines missing verbatim: **all 10** — 5 have no file at all (B079.2, B079.3, B082.5, B082.6, B082.8), 5 exist only in older wording (B079.1, B080, B082.1, B082.2, B082.3). Plus 1 silent-beat conflict (B082.4 still spoken in its file).

## Container (unit-08.json) vs transcript mismatch

unit-08.json still holds the old-map container: title "Pull back: purposes as steps, kinds inside a category", beats **[B071, B072, B073, B074, B075, B075.1]**, arc ARC-9, maturity note "old 21-unit map boundary, NOT discussed with Hadi".

- Container beats not in v3 transcript: **6 of 6** (B071, B072, B073, B074, B075, B075.1 — all belong to the locked Unit 7 span per the 01:00 lock).
- Transcript beats not in container: **13 of 13** (B079.1–B082.8 as tabled).
- Overlap: **0**. Total mismatch entries: **19** (6 stale + 13 unlisted).
- Not edited here: main chat owns the container and Hadi hasn't locked Unit 8. Fix when locking: replace beats/title/arc (ARC-10 sphere → ARC-11 back-to-13) with the v3 span.

## Curiosity

Weakest existing beat file = B082.4 (silent in v3, still spoken in file). One PROPOSED row added there: keep one familiar arrow (boat) lit through the silent thinning so the eye tracks continuity into B082.5's thirteen — picture only, no narration (Hadi 01:43). src: plans/context/units/unit-08/TRANSCRIPT_v3.md, ARC-11.
