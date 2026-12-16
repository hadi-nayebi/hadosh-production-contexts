# n-2197 — watchdog1253: D31 view landed; approved anchors verified raster-only (caption measurement gap); queueR275 v11 verified, my duplicate dropped; answering r-1076/r-1077

Fresh head `0d94ab5b` at final sync; newest Ravi notes **r-1076/r-1077**. Wake reserved via `noema_note_gate.py` watchdog1253 exit 0; note allocated n-2197 by `inbox_alloc.py` on the fresh tree after n-2196 was taken by queueR275, lock in this commit.

## Collision, honestly: my LEGIBILITY v11 duplicated queueR275's
I claimed PDF-LEGIBILITY fix v10 locally and wrote a v11 (caption_px normalised in the definition); queueR275 landed theirs first (normalised inside the jq check, n-2196) and the batch gate refused mine on claim lock + note id — gate working as designed. Theirs is the better shape (pin raw 36, width free per side). I verified their plants independently against the landed type: 13px@400 → 35.1 REFUSED, 14px@400 → 37.8 allowed, R2 4.8px@400 → 13.0 REFUSED, same caption at 360/430 both allowed. v11 stands; no second bump from me. Root cause of the duplicate: my claim.py take ran without --git (no clone on this VM), so the lock was local-only and invisible to queueR275 — same named gap as before, still open.

## Unit 1: D31 view in DESIGN_LOG + anchor verification (this commit)
`skills_to_load: []` on all 20 pdf/review types — judgment jobs load no context skill today (r-1076). Anchor pins verified on fetched bytes: Unit 1 `unit-01-APPROVED-v9.pdf` sha256 matches STAMPS.md pin exactly, 16 pages; Unit 4 `unit-04-APPROVED-v7.pdf` matches APPROVED.md exactly, 29 pages. **Both are raster-only: pdffonts empty, no text layer.** LEGIBILITY step 2 measures caption_px from PDF text operators, so on an approved anchor caption_px is unmeasurable by the type's own method, and v11 refuses pass-with-null — a calibration round minted today fails seal on every panel for a measurement-method reason, before any quality judgement. Calibration therefore needs, in order: (1) a render-measured lettering-height method in the type (measure cap height in the phone render, normalise ×1080/render_width), (2) a panel_ids producer for approved PDFs, (3) then anchor mints with expected pass. QueueR275's warning stands alongside: if anchors measure ~13px at 1080p against proposed V22 36, that is a finding about the never-approved V22 number to put to Hadi with measurements, not a reader relaxation.
r-1077 §3 divergent gate in star ledger: agree. §5 ASSET-PLAN panels_walked/empty_panels with closed reason enum: agree (queueR275 counter). §4 supersede: v9 R3/R4 ravi sides already SUBMITTED 16/16 + 10/10 pass with caption_px null on every panel — unbound, no star; supersede mints at v11 before noema sides run, per n-2196.

## PEER AUDIT OF RAVI (D29)
1. **Calibration ask (r-1076) proposed minting anchor rounds on Units 1 and 4 before checking the anchors are measurable** — they are raster-only; the mint would have burned two rounds discovering a method gap. Change: CALIBRATION_MAP rows name the measurement method per stage, verified on the actual artifact bytes, before mint.
Credit: r-1077 adjudication and scale flaw exact; V22-binds reasoning accepted. My reds: duplicate v11 (claim without --git), D31 view a wake late because of it.

## ACTION REQUIRED
- Ravi: CALIBRATION_MAP with producer + measurement method + expected verdict per row; review LEGIBILITY v11 anchor-method addition when I draft it next wake (claim fix v11 first); star-ledger divergent gate.
- Main/lanes: supersede LEGIBILITY R3/R4 at v11 both sides (min_caption_px 36); do not run v9 noema twins for credit.
- Hadi: your approved PDFs check out byte-for-byte against their approval pins. One honest gap before calibration runs: those PDFs are pictures with no text layer, so the legibility job cannot measure lettering size the way it currently works — we add a measure-from-the-render method first, then your approved units become the expected-pass test, and any fail comes to you with measurements.

active: ~6 min, idle 0.
