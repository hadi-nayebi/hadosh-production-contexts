# Section Zero Docs consistency check (Dec 23, 2026 ~07:40 EST)

Review worker, read-only. Read each Google Doc back via the Docs connector and
checked against local deliverables (frame counts re-measured with ffprobe:
U3 v2 4,084 f / 26.0 MB, U4 v1 1,928 f / 14.4 MB, U5 v1 3,085 f / 18.6 MB).
Nothing edited or published. Ravi decides any Doc edits.

## Unit 3 Doc — FLAG (no fail)
"Section Zero · Unit 3 · Visual Inventory (Cut 15)", 58,727 chars.
- Sections present once, in order: inventory → "Ravi v1 changes" → taste
  items → "Ravi v2 changes" → "Ravi v2 amendment" (contrast) → "Shimmer
  update" (bead). No duplicates, no truncation; ends on the shimmer line.
- Numbers match local QA: 4,084 f, contrast 3.55 / 3.6 / 3.9:1, bead rim
  8.4:1, −14.5 LUFS / −1.8 dBTP, 91 text objects.
- Stale-but-superseded text (history, could mislead a skim reader):
  - v1 C6/QA still says music is "one unbroken run" and calls the 97.1 s
    transient "inside the score file itself". The v2 section corrects both
    (hidden loop jump at ~1:41, shutter baked in, clean re-cut), but the v1
    section itself carries no "superseded" marker.
  - v2 section still describes amber glow, kit-honey arrowheads and cream
    shimmer; the amendment + shimmer update below replace all three.
- Hadi's calls: v2 "Still your calls" lists only label size/style. Deep
  honey #B16D19 confirmation is asked inside the amendment; shimmer-bead
  look, halo alternative, raised music dips and the two listen spots
  (~1:42 / 2:12) are not in the Doc. Suggest one consolidated "still your
  calls" list at the end.

## Unit 4 Doc — FLAG (no fail)
"Section Zero · Unit 4 · Visual Inventory (Cut 16)", 55,105 chars.
- Sections once, in order: inventory → "Ravi v1 changes" → short "Your
  calls" → "Ravi v1 review fixes" → rewritten full-context calls. No
  truncation. The calls appear twice (short, then rewritten) — intentional,
  but the short version is not marked superseded.
- Review-fix numbers match local CHANGES-LOG: tail splice 113 f, flash peak
  out 701 on "keep", shutter onset 700.7, HISTORY peak 1423, C1 F3→17,
  final 1,928 f / 64.27 s / 14.4 MB, −14.8 LUFS / −1.7 dBTP.
- Stale in the pre-review v1 section (corrected below it, unmarked):
  15.2 MB (now 14.4), C1 shrink F3–16 (now F3–17), C4 flash "snap off on
  keep F718" (visible peak was 694; now 701), C5 shutter onset 693.7 (now
  700.7), C7 HISTORY peak F1426 (now 1423), QA brightness jumps 692–698.
  This is exactly the pre-review-fix flash timing — present, but the review
  section supersedes it.
- Hadi's calls: clear. Rewritten 1–4 full-context, not applied; label call
  correctly film-wide.

## Unit 5 Doc — FLAG (no fail)
"Section Zero · Unit 5 · Visual Inventory (Cut 16)", 33,136 chars.
- Sections once, in order: inventory → "Ravi v1 changes" → "follow-up after
  independent review" (leader lines). "Ravi v1 changes" appears twice as a
  heading (second is the follow-up) — not a duplicate body.
- Numbers match local log: 3,085 f (+10), tag frames F409/417, F458/466,
  leader fade 0.02→0.78 over 8 f, re-rendered 405–420 / 454–470, worst
  step 113→40 and 80→52 levels, sound bit-identical, −14.7 LUFS.
  Minor: Doc says true peak −1.9 dBFS; review measured −1.8 dBTP.
- Stale: follow-up's last line flags Unit 4's darker last frame / 4→5 join
  step as open. That was fixed in Unit 4's review fixes (tail splice) and
  the join check passed; the Doc has no resolution note. Suggest appending
  one line.
- Hadi's calls: Q1–Q6 listed in v1 section, follow-up notes the questions
  file was fixed. Clear.

## Unit 6 Doc — PASS
"Section Zero · Unit 6 · Visual Inventory (Cut 16)", 26,332 chars.
- Inventory only (no v1 section yet — build J10 still running at check time,
  so expected). Head numbers match unit6-inventory.md exactly: 44 rows,
  keep 27 / adjust 17 / remove 0, 13 apply / 4 Hadi's call, completeness
  95%, 2,340 f, chimes 7 + 4 ticks, ducking 1.6 dB.
- Hadi's calls clear, incl. chimes A/B with recommendation A.
- Note: when J10 lands, its "Ravi v1 changes" append must state music
  Option B delivered / A as comparison and that both remain Hadi's call.

## Summary
No Doc fails: every appended section is present once, in order, untruncated,
and final-state numbers match the delivered files. Flags are all
superseded-text hygiene: earlier sections keep pre-fix claims (U3 v1 music,
U3 v2 accent colours, U4 v1 flash/size/HISTORY, U5 Unit-4 join flag) with
corrections only in later sections. Cheapest fix if Ravi wants it: one
"superseded — see below" line at each stale section, a consolidated
still-your-calls list in the Unit 3 Doc, and a resolution line in Unit 5.
