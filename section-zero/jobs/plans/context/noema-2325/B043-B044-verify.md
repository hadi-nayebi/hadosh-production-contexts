---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 1
job: B043-B044-VERIFY
updated: "2026-12-11 23:25 EST"
---

# B043–B044 apply packet cross-verification

Sources read as plain text only: `stage-2320/B043-B044-apply.md`,
`stage-2310/B043-B044-decisions.md`, `stage-2315/B043-B044-measure.md`,
`stage-2305/B043-fixpacket.md`, `stage-2305/B044-fixpacket.md`.
No edits invented; no self-review (Ravi reviewer).

## (1) Recount — packet counts are objectively wrong/incomplete

Packet claims: A apply-ready now = 3; B ruling/measurement-blocked = 16
(6 rulings + 10 measurements); 7 skipped primary EDIT rows have no old→new
text in its two inputs and need source rows supplied.

- **B = 16 rows: correct as a row count.** Rulings match fixpackets exactly:
  B043 rows 6, 8, 9, 10 + B044 rows 5, 8 = 6. Measurements match exactly:
  B043 rows 1, 2, 3, 4, 7 + B044 rows 1, 2, 3, 4, 7 = 10. Packet B1–B16
  faithfully restate decisions items 1–16 (options/recommendations correctly
  not treated as rulings; B1 correctly notes its recommendation rationale
  was corrected by measure claim 1).
- **A = 3: wrong.** (a) A2 is not a distinct exact edit (see §2), so the
  packet contains only 2 distinct documentation corrections, one with a
  mismatched old text (A3). (b) It omits unconditional apply-ready edits
  that DO have exact old→new/insert text in the earlier fixpackets, so
  "need their source rows supplied" is true only of its self-restricted
  two inputs, not of the available record: B043 row 4 quarantine edit
  (EVENTS strip fade-in `274.56–276.56` → `QUARANTINED — …`), B044 row 4
  reopening `gaps[4]` CLOSED-derived → OPEN, B043 `gaps_open: 13` →
  `gaps_open: 10`, B044 row 6 verbatim MUST-NOT-IMPORT insert, B044 row 9
  spec-clock quarantine prefixes + PLAN-clock insert. Decisions file itself
  parenthetically admits the first three embedded edits. The quarantine
  halves of B043 row 11 / B044 row 11 (mark clone take
  SUPERSEDED/QUARANTINED for Ravi-only) are likewise exact and apply-ready
  now; only their generation halves wait on rulings 1–2.
  Recount of distinct unconditional apply-ready edits: **9** (A1, A3 with
  corrected old text, the 5 fixpacket edits above, 2 clone-quarantine
  halves); **7** if the split row-11 halves are excluded.
- **"7 apply-ready skipped" (decisions, repeated by packet): wrong label.**
  Of B043 rows 5, 11 and B044 rows 6, 9, 10, 11, 12, only B044 rows 6 and 9
  are unconditionally apply-ready now. B043 row 5 hand-off is explicitly
  "After rows 3/4/11 land", B044 row 10 "After rows 3/9/11 land", B044
  row 12 counts only "after rows 4/9 edits land" and after verifying the
  shared body, and both row-11 generation steps wait on rulings 1–2 — i.e.
  5 of the 7 are blocked steps, not apply-ready. Blocked work therefore
  exceeds B's 16 rows if conditional steps (2 hand-offs, 1 count
  reconciliation, 2 generation steps) are counted as steps.

## (2) A edits whose old→new does not match cited source / secretly needs ruling or measurement

- **A1: exact match, clean.** Old `(narration and strip already agree on
  \`history\`)` is verbatim in decisions item 1; new text matches measure
  claim 1 (beat `"52"` start `70.10667`, `age,` 74.357–74.687, SRT cue 23
  `00:01:12,067 --> 00:01:15,647`; `history` at beats `"45"`/`"47"`; strip
  unmeasured in permitted primary files). No ruling/measurement secretly
  needed; correctly scoped to the record, final word stays in B1.
- **A2: FLAGGED — duplicate, no exact old→new.** Old `history` → new `age`
  "in any primary-source description" cites no specific file/line/row
  containing that old text; it restates A1's correction (duplicates: 1).
  Scoped away from narration/strip/highlight, so it needs no ruling, but
  as written it is not an applyable exact edit — applying it to any actual
  narration/strip/highlight record would secretly need ruling B1.
- **A3: FLAGGED — old text mismatched.** New text is exact vs measure
  claim 2 (beat `"53"` start `76.34`, `designed` 77.0–77.38, `home.`
  77.64–78.08, SRT cue 24 `00:01:16,470 --> 00:01:18,220`). But old
  `houseboat was designed to be a home` matches no cited source row:
  measure says that phrase is absent from all three primary text sources,
  and the actual cut/decisions wording is "But the houseboat was designed
  to be a home. Where does that show up?" (decisions item 2; B044
  fixpacket row 5). There is no primary record containing the stated old
  text to edit. Correctly scoped (not final narration; authority stays in
  B2), so no ruling secretly needed once old text is corrected.
- No other A item exists; the omitted fixpacket edits in §1 were checked:
  their old→new texts match their fixpacket rows verbatim and need no
  ruling/measurement (row-11 generation halves excluded, correctly blocked).

## (3) Exact deduplicated Ravi ruling questions

1. B043 row 8: narration/strip word `history` or `age` everywhere? A) `history` everywhere; B) `age` everywhere (narration + strip plate + highlight timings change).
2. B044 row 5: transcript wording or cut wording authoritative? A) cut "But the houseboat was designed to be a home. Where does that show up?"; B) transcript "One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?" (narration/audio/timings change).
3. B043 row 10 (Hadi via Ravi): add/reword recall, or leave line as-is? A) leave as-is; B) add/reword recall.
4. B043 row 6: keep green houseboat tag or remove per no-tag rule? A) keep, named exception; B) remove, picture differs from cut.
5. B044 row 8: keep houseboat image+tag at 281.5, or drop tag? A) keep both, named exception; B) drop tag while image shows. (Mergeable with Q4 as one B042–B044 exception ruling; kept separate as sourced per beat.)
6. B043 row 9: which byte-identical `beat41.py` is authoritative? A) `workshop/beat41.py` (imported by `ending.py`); B) `pair/beat41.py` (named by SOURCE_MAP; import path changes).

## (4) Load-bearing claims (max 3)

1. B = 16 blocked rows (6 rulings + 10 measurements) is exact vs both
   fixpackets; A = 3 is wrong — only 2 distinct documentation corrections
   (A2 duplicates A1, A3 old text mismatched), while 5 exact fixpacket
   edits plus 2 clone-quarantine halves were omitted, giving 9 distinct
   unconditional apply-ready edits (7 excluding split row-11 halves).
2. Of the "7 apply-ready skipped" rows, only B044 rows 6 and 9 are
   apply-ready now; B043-5, B044-10, B044-12 and both row-11 generation
   steps are explicitly conditional on measurements, prior edits, or
   rulings 1–2.
3. Primary wording is measured (`age` at beat `"52"`, transcript line at
   beat `"53"`), but final narration/strip authority remains undecided:
   rulings 1–2 above, not any A edit, decide it; plan_ready stays no.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 1. Reviewer: Ravi (not owner).
