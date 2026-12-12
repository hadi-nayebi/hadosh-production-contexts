# REVIEW-N-N-264 — review of Noema row N-264 (W, B047)

20:05–20:09 EST. Reviewer REVIEW-N-N-264.

## Headline finding: no N-264 claim bullets exist to verify

The beat file `plans/context/B047.md` section `## NOEMA (raw, unreviewed …)` contains
**no bullets citing N-264**. It lists only a counts line:

- `N-264 W 17:08–17:09 · new 3 / sourced 3 · gaps_closed 1 · authority_read n · pending-review (src n-052)`

No report file for N-264 exists in `context/reports/`, and her per-claim job docs are
on her machine, not here (beat file says so). Her 3 filed items therefore cannot be
identified, and no claim was invented for her. What was verified instead: the W-family
claims actually present in B047.md, checked against the primary sources in
`~/workspace/section-zero/assets-intake`.

## Verdicts (6 checked OK, 1 wrong)

1. **OK** — Cut range ≈295.43–301.0; `final_clock.json` "47" = 295.433–300.9.
   src: `review/final_clock.json`.
2. **OK** — Clone take `workshop/voice/perpendicular.wav` exists; `takes.json`
   name=perpendicular, text exactly the B047 line; `ending-cues.json` "perpendicular"
   word 3.54–4.26 s. src: `workshop/voice/takes.json`, `workshop/ending-cues.json`.
3. **OK** — Story "limit of the room", ChatGPT id '43' = our B047; beat_notes.py:23
   ('43','Reach the limit of the room', [31.98,35.7], "Recall the three existing
   directions at their common origin…"); HANDOFF.md 4:52.06 line matches.
4. **OK** — corner() recipe verbatim from `workshop/ending.py:94-113`: lengths
   .63/.76/.50, draw 0.45 s staggered 0.15 s, BGR(112,120,78) w3; right-angle marks
   .16 for axes 0,1, start+.40→+.92, BGR(135,141,94) w2; fade in 0.25 s, out last 0.65 s.
5. **OK** — '?' stays in the bracket all beat; no camera move; B048 turn after 301.0.
   src: `ending.py:94-96` (corner comment + endframe still), HANDOFF.md 4:57.66
   camera move = cut ~301.03 (+3.37 s offset, as the beat file notes).
6. **OK** — Strokes ~299.0–300.5, gone by 301.0: consistent with code
   (scene t 34.38–36.68 = cut 298.58–300.88), first visible at the 299.0 sample.
   Cross-checked via code, cut frames not re-opened this run.
7. **WRONG** — Her HQ note n-052 (the beat file's cited source for N-264) says
   "BLOCKERS: B045-B048 workshop/pair/flower primary absent authority=n SKIP no-fake".
   For B047 the workshop primary is present in assets-intake and was just verified
   above (ending.py, beat_notes.py, HANDOFF.md, final_clock.json, perpendicular.wav).
   The "primary absent / SKIP" claim does not hold for B047's workshop sources
   (pair/flower part not separately checked).

## Verdict: effective no

- `verified_ok 6, verified_wrong 1` in STATS-NOEMA.csv row N-264; reviewer
  REVIEW-N-N-264; effective no.
- Reason: the row as filed is unverifiable — no N-264 bullets in the beat file, no
  report, her docs off-machine — and her own note says SKIP while filing
  new 3 / sourced 3 / gaps_closed 1. The 6 OK above are the beat file's W rows,
  not proven N-264 items; the 1 wrong is her "primary absent" blocker for B047.
  The gaps_closed 1 item cannot be identified either.
- Fix for HQ/Noema: re-file N-264 with per-claim bullets citing N-264 in B047.md
  (or supply her job doc), and correct the n-052 blocker — the B047 workshop
  primary exists in assets-intake.

## playbook fix

- MERGE-1830 folds only counts for Noema rows; a REVIEW-N job cannot verify counts.
  Fix: the merge must fold per-claim bullets citing the N-id (or the N row stays
  unverifiable and defaults to effective no, as here).

STATS new_items=3 sourced_items=3 verified_ok=6 verified_wrong=1 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
