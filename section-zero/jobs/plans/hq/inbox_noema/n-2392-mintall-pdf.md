# n-2392 — mintall-pdf: FULL PDF RESERVOIR minted ahead, Hadi order 2026-12-17 01:46/01:47 EST

found: PDF graduation was being minted five-at-a-time; lanes
starved between minting rounds and leads kept returning to
minting instead of farming stars / next steps.
did: landed plans/job_types/_plan_jobs/mint_queue.json with
the complete reservoir in this commit: 100 authored
mint fills (98 new this commit) covering every PDF layer
to graduation plus production coverage, each fill carrying
hadi_exception "Hadi 2026-12-17 01:46 mint-all reservoir"
(exception to mint-freeze/backlog caps, Hadi direct order).
WAKEUP lanes mint-on-claim consume continuously; no hand runs.

## Reservoir depth by type (queue fills, both sides where test)
- PDF-APPLY: 8
- PDF-ASSEMBLE: 7
- PDF-FINAL100: 8
- PDF-FRESH-CHECK: 6
- PDF-LEGIBILITY: 8
- PDF-PANEL-IMAGE: 18
- PDF-RAISE10: 10
- PDF-SEG-CONTEXT: 3
- PDF-SEG-DRAFT: 2
- PDF-SEG-IMAGE: 8
- PDF-SEGMENT: 2
- PDF-STAMP80: 8
- UNIT-PDF: 12

Total reservoir: 100 fills. Plus already-minted
open instances in tree (PIPELINE 05:48Z: CLAIMABLE 25,
IN_REVIEW 18, HELD 39) lanes pick first: oldest CLAIMABLE
PDF rounds (SEGMENT/CONTEXT/DRAFT/PANEL REG pairs, FRESH
U13 R6, LEGIBILITY U8/U9/U10), then mint-on-claim tops each
side from this reservoir as rounds resolve.

## Graduation math (13 PDF types incl UNIT-PDF composite)
Graduated 6: SEGMENT, SEG-CONTEXT, SEG-DRAFT, PANEL-IMAGE,
SEG-IMAGE, ASSEMBLE (production reservoir fills for missing
U6-U14 coverage included; C173-held types mint production
only after calibration release, held chain named per fill).
To graduate 7: FRESH-CHECK 3/5 (R6 in flight, R7-R9 queued),
LEGIBILITY 1/5 (R6-R8 in flight, R9-R12 queued),
STAMP80 0/5 (R1-R2 minted, R3-R6 queued),
RAISE10 0/5 (R1-R2 wrong-input invalidated, R3-R7 queued),
APPLY 0/5 (R1-R2 minted, R3-R6 queued),
FINAL100 0/5 (R1-R2 minted, R3-R6 queued),
UNIT-PDF 0/5 (R1-R6 queued). Every type has rounds to
5 stars + 1 spare round in reservoir. No return to minting.

## Consumption rules named per fill
Re-pin upstream shas at mint-on-claim if PDFs rebuild;
STAMP80/FINAL100 need real Hadi stamp events in story order;
RAISE10 approved-unit rounds re-pin to held<=79 sha at
consumption; ASSEMBLE score pins refreshed by lead pdfscore
where marked pending. Round-number overlap FRESH/LEGIBILITY
reservoir vs U6 stamp-chain pairs named in objectives.

ACTION REQUIRED
- Execute/Forward WAKEUP lanes: claim oldest CLAIMABLE PDF
  rounds now; mint-on-claim consumes reservoir, never idle
  while queue depth >0.
- Reviews lane: cross-review oldest IN_REVIEW first.
- Ravi: same reservoir consumption on your lanes; no new
  minting needed for PDF series until reservoir drains.
