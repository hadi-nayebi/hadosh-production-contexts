# Unit 7 desc_v1 check — UPDF-CTX-U07DESC-0213 (row 10950, CTXREV-0213-1213, 2026-12-13 ~02:18 EST)

For the desc/PDF builder to merge. No PDF/desc rebuilt here (builder active, grade_v1_u07.py 02:14).
Ground truth: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md (locked Hadi 2026-12-13 01:00 EST;
13 beat rows lines 14-26, 26 sentences; correction line 30: 13 beats governs over the stale "11 beats").
Checked file: plans/context/units/unit-07/desc_v1.json (landed 02:12, 20 panels, 13 beats).
Previous anchor check: plans/context/units/unit-07/desc_check_0113.md.

## 1. Gate outputs (exact, this run)

- `python3 plans/context/transcript_check.py plans/context/units/unit-07` → exit 0:
  `transcript_check unit-07: 26 sentences, 20 panels desc_v1.json, 0 defects (TRANSCRIPT_LOCKED.md)`
- `python3 plans/context/consolidation_check.py plans/context/units/unit-07` → exit 1:
  `consolidation_check: 1 defect(s), no consolidation*.json in .../units/unit-07 (no score to quote)`
  No consolidation*.json exists in unit-07 yet (ls verified) — no score may be quoted for v1 until the
  builder lands one (make_consol_v1.py exists, 01:47). This is defect D1 below, builder-owned.

## 2. Per-panel verdict vs locked transcript (recomputable from desc_v1.json)

26 balloons over 20 panels = 26 locked sentences: 0 dropped, 0 orphan balloons, max 2 balloons/panel
(P3, P12, P17, P18, P19, P20 carry 2; the other 14 carry 1). Balloon order = locked flipped order.
Words field equals balloon word count on all 20 panels (recomputed). Status counts: built 3 (P1, P2, P6),
borrowed (B064) 1 (P12), new visual 16 (P3-P5, P7-P11, P13-P20). audio_owed=true on 20/20 panels and
13/13 beats (consistent with CLOCK_TABLE.md: AUDIO OWED on every beat, row 10628 TX-U07-LOCK).

| panel | beat | sentences | t0-t1 (s) | status | verdict |
|---|---|---|---|---|---|
| P1 | B066 | 1/2 | 433.37-436.57 | built | CONFIRMED text; film_frame_t 435.6 inside panel |
| P2 | B066 | 2/2 | 436.57-439.37 | built | CONFIRMED text; film_frame_t 438.9 inside panel |
| P3 | B067 | 1-2/3 | 439.87-443.67 | new visual | CONFIRMED text; glow/dim pair per locked visual note |
| P4 | B067 | 3/3 | 443.67-444.87 | new visual | CONFIRMED text; held question moment present |
| P5 | B068 | 1/2 | 445.37-447.57 | new visual | CONFIRMED text; third axis rises (not yet in film, stated) |
| P6 | B068 | 2/2 | 447.57-450.17 | built | CONFIRMED text; film_frame_t 448.4; moves admits P5 axis absent from film |
| P7 | B068.1 | 1/2 | 450.67-452.87 | new visual | CONFIRMED text; pull-apart shown |
| P8 | B068.1 | 2/2 | 452.87-456.07 | new visual | CONFIRMED text; same-material planes + 13 arrows |
| P9 | B071 | 1/1 | 456.57-461.77 | new visual | CONFIRMED text; pull-back converge |
| P10 | B076 | 1/2 | 462.27-464.87 | new visual | CONFIRMED text; material sub-bundles survive |
| P11 | B076 | 2/2 | 464.87-469.27 | new visual | CONFIRMED text; DEFECT D4 truncated moves tail |
| P12 | B073 | 1-2/3 | 469.77-472.97 | borrowed (B064) | CONFIRMED text; DEFECT D5 film_frame_t null despite borrowed film picture |
| P13 | B073 | 3/3 | 472.97-476.57 | new visual | CONFIRMED text; DEFECT D4 truncated moves tail |
| P14 | B075.1 | 1/1 | 477.07-480.67 | new visual | CONFIRMED text; DEFECT D2 home group shown unnamed |
| P15 | B072 | 1/1 | 481.17-483.77 | new visual | CONFIRMED text; both clusters, one origin |
| P16 | B078 | 1/1 | 484.27-487.27 | new visual | CONFIRMED text; DEFECT D2 13 labelled incl. unintroduced home |
| P17 | B081 | 1-2/4 | 487.77-490.57 | new visual | CONFIRMED text; nature family |
| P18 | B081 | 3-4/4 | 490.57-494.57 | new visual | CONFIRMED text; DEFECT D3 brick family-crossing not called out, D4 truncated tail |
| P19 | B082 | 1-2/2 | 495.07-497.87 | new visual | CONFIRMED text; "four families" claimed, see D2 |
| P20 | B079 | 1-2/2 | 498.37-502.37 | new visual | CONFIRMED text; DEFECT D2 13 labelled hold incl. home + floor area unplaced |

Folded beats B074/B075/B077 have no panels of their own (0 of 20) — correct per desc_check_0113.md §2.
img p01.jpg-p20.jpg named on all 20; panels_v1/ holds 16 of them (P3-P5, P7-P11, P13-P20, matching
panel_sources_v1.json / newvis_panels_v1.json exactly); P1, P2, P6 (built) and P12 (borrowed) have no
panels_v1 file — builder must source those four from film frames, they are not in panels_v1/.

## 3. keepout / moves counts (desc_v1.json, recomputed)

- moves: 20/20 non-empty (lengths 128-484 chars); 0 empty. 3 truncated (D4).
- keepout: 20/20 non-empty, exactly 1 box each; 0 empty. Only 5 distinct boxes across 20 panels:
  [0.05,0.08,0.86,0.66] x5 (P1-P4, P6), [0.1,0.04,0.9,0.92] x3 (P5, P7, P8),
  [0.03,0.02,0.98,0.78] x6 (P9, P11-P15), [0.3,0.1,0.8,1.0] x1 (P10), [0.1,0.1,0.9,0.99] x5 (P16-P20).
  These read as per-scene templates, not per-panel measured picture bounds — P16-P20 keepout covers
  x 0.1-0.9, y 0.1-0.99, leaving balloons only the top strip / side margins; builder to confirm against
  the actual comic panels before balloon placement (defect D6, verify-not-assume).

## 4. Clock evidence (CLOCK_TABLE.md vs desc_v1.json)

- Every beat's proposed_slot in desc_v1.json equals CLOCK_TABLE.md's proposed slot exactly (13/13,
  e.g. B066 433.12-439.62, B068.1 450.42-456.32, B079 498.12-502.62); unit span 433.12-502.62 = 69.5 s,
  matching CLOCK_TABLE.md's proposed length (vs ~75 s estimate in TRANSCRIPT_LOCKED.md:28).
- Panel t0 = slot start + 0.25 s lead, last panel t1 = slot end - 0.25 s tail, on all 13 beats;
  speech span P1 t0 433.37 to P20 t1 502.37. Within-beat panels are contiguous; the 12 between-beat
  gaps are each exactly 0.50 s (0.25 tail + 0.25 lead). 0 overlaps, 0 negative durations.
- frame_t lies inside [t0, t1] on 20/20 panels. film_frame_t set only on the 3 built panels
  (P1 435.6, P2 438.9, P6 448.4), null on 17/20 (incl. borrowed P12, D5).
- stg_win matches CLOCK_TABLE.md staging windows (old takes) to rounding on 12/13 beats; B068.1
  stg_win null = new beat, no staging slot — correct. Locked order has no staging slots yet
  (clock_note in desc_v1.json says so); all times are proposed, none may be quoted as film times.

## 5. Defects + exact merge spec for the builder

- D1 (P-all): no consolidation*.json in unit-07; consolidation_check exit 1, no score to quote.
  Merge: land consolidation_v1.json from make_consol_v1.py / grade_v1_u07.py output, then re-run
  consolidation_check.py until exit 0 before any score is shown.
- D2 (P14, P16, P19, P20): the 'home' orphan from desc_check_0113.md §3 is still silently drawn:
  P14 moves groups "patrol / home / sport / transport", P16 and P20 label all 13 directions incl.
  home, but home is never introduced in locked narration and P19 gathers only patrol/sport/transport
  into "things people do" while claiming "four families". Floor area is likewise labelled at P16/P20
  but placed in no family at P17-P19: 11 of 13 directions are family-placed, 2 (home, floor area)
  are not. Merge: decide explicitly and write the decision into desc moves — either (a) home + floor
  area shown as unlabelled glimpse arrows at P16/P20 and dropped from P14's group list, or (b) label
  them and state in P19 moves which family each joins (home → things people do; floor area →
  how we describe) even though narration does not name them there. Do not ship "four families" while
  2 of 13 labelled directions sit outside all four.
- D3 (P18): brick changes family (material at P10/P11 → things people make at P18) with no moves
  call-out; desc_check_0113.md §4 asked for this regroup to be made legible. Merge: P18 moves must
  state brick leaves the wood/stone material bundle and joins boat/house (see PROPOSED row appended
  to plans/context/B081.md this run for the visual treatment).
- D4 (P11, P13, P18): moves ends mid-sentence "Film today (void): " with nothing after the colon
  (3 of 20 panels, recomputed). Merge: complete each tail with the staging state (void at the old
  slot + its window from CLOCK_TABLE.md) or delete the dangling clause.
- D5 (P12): status borrowed (B064) but film_frame_t null and no p12.jpg in panels_v1/; the borrowed
  picture (unit-06 p19_film.jpg per moves) has no frame time recorded. Merge: set film_frame_t to the
  B064 frame time used, or state in moves why it is null.
- D6 (P16-P20, verify): keepout is one repeated template box [0.1,0.1,0.9,0.99] for five different
  panels (§3). Merge: confirm each box against its comic panel's actual picture bounds before balloon
  placement; replace any box that was copied rather than measured.
- Beat-status note (not a defect): beats B068 and B073 carry status new visual / borrowed (B064)
  while containing a built (P6) / new-visual (P13) panel respectively — beat status reads as the
  weakest panel; keep that convention explicit in the consolidation so P6 is not under-credited.

## 6. Beat-file anchoring (this run)

All 13 locked lines already exact in beat files (desc_check_0113.md §1, re-verified by
transcript_check exit 0 above). Missing was any anchor to desc_v1: grep for desc_v1 in the 13 beat
files returned 0 hits before this run. Appended one DESC ANCHOR row to each of B066, B067, B068,
B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079 (plans/context/<beat>.md): panel ids,
panel status, panel t0-t1, balloon count, proposed slot, staging window, audio_owed, citing
plans/context/units/unit-07/desc_v1.json + CLOCK_TABLE.md + this check file. No mismatch found, so
no OPEN gap lines added. Folded B074/B075/B077 untouched (no panels, §2).
Curiosity: one PROPOSED row appended to plans/context/B081.md (brick family-crossing, ARC-9/ARC-10).
