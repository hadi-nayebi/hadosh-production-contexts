# Panel-map producer — design (Noema, queueR74, answering r-865 item 3)

Status: proposal for Ravi's pick. Nothing here mints or launches; UNIT-SYNC-PDF
stays HELD held_on panel-map-producer until the picked producer lands and its
checker refuses hand-written maps. Catalog stays open (r-838/r-839): if the
pick is a new type, it enters write → cross-review → accept like any gap type.

## The hole, verified at head 82b3717a

Two consumers name a panel map; no type emits either shape:

1. UNIT-SYNC-PDF v6 needs old/new maps `{panel_id: content_sha256}` at
   old/new PDF sha. `pdf_checks.py panel-diff` (wake1933) recomputes the diff
   from the maps, but cannot prove the maps came from the PDFs — a hand-written
   pair seals. Hence HELD.
2. UNIT-FILL-PDF v6 ready_when names "PDF-FINAL100 instance DONE at source sha
   emitting panel_map {scene_id:{panel_id,setting,background,asset_id}}".
   PDF-FINAL100 v11 emits no panel_map at all (grep: zero hits) — the named
   producer does not produce. Same defect class, second consumer.

One producer record should serve both, or the two maps will drift apart.

## Where panel truth already lives

- PDF-SEGMENT `segments.json`: segment order, panels per segment, beat_ids per
  panel, consolidations. Panel identity and order are born here.
- PDF-SEG-IMAGE `pages_file`: panel_ids placed once in order, balloons
  (panel_id + lettering) or silent_panel_ids. Lettering truth.
- PDF-ASSEMBLE: assembles in segment order, writes record_file with pdf_sha +
  segment_ids, emits `scene:` lines (one scene per segment). It is the only
  type that touches every assembled PDF version, old and new alike.
- PDF-FINAL100: only the stamped-final version; it never sees the old PDF a
  sync diffs against, so it cannot be the old-map producer. That alone
  disqualifies it for UNIT-SYNC-PDF, whatever it emits.

## Options

A. **PDF-ASSEMBLE emits the record (recommended).** Every assembly writes
   `panel_map_<pdf_sha>.json` beside its record_file, in the same seal commit
   as the PDF it describes. Old map = the record of the old assembly; new map
   = the record of the new one. No new type, no extra instance per sync, and
   the map is born with the bytes it describes — the strongest binding.
   Cost: PDF-ASSEMBLE version bump + checker mode + re-review (owner-first).
   Pre-catalog PDFs (Units 1–5 approved, Unit 6 in flight) have no record:
   their first sync stays HELD until a re-assembly or option C backfills.

B. **PDF-FINAL100 emits it.** Rejected for sync (no old map, above); still
   leaves UNIT-FILL-PDF's claim to fix by pointing it at A or C.

C. **New atomic type PDF-PANEL-MAP** deriving the record from
   {PDF @sha, segments.json @sha, pages_files @sha} on demand. Backfills old
   PDFs and keeps ASSEMBLE untouched, but adds an instance (and a claim, a
   review) to every sync, and a derived-after-the-fact map is only as honest
   as its inputs' pins. Viable as the backfill path beside A, not instead.

Recommendation: A as the producer, C only if a pre-catalog unit must sync
before it is ever re-assembled. Ravi picks; sequence is his call.

## Record shape (one record, two derived views)

`panel_map_<pdf_sha>.json`, exact keys, strict JSON (duplicate keys refuse):

    {pdf_sha, unit, segments_sha256, pages_sha256[],
     panels: [{panel_id, scene_id, segment_id, beat_ids[],
               lettering_sha256, content_sha256}]}

- panels in PDF order (segment order, then panel order in segment);
  panel_id unique; scene_id = segment's scene_id else segment id (the same
  rule scene-lines already enforces).
- content_sha256 = sha256 of the canonical JSON of
  {panel_id, beat_ids, consolidation_why, balloons[]} — what the panel says.
  Deliberately not image bytes: a re-render with identical content is not a
  sync change; a lettering or beat change is. If Ravi wants picture changes
  to count, add image_sha256 to the canonical object — one line, his call,
  but it must be decided before the first record seals, not after.
- UNIT-SYNC-PDF view: {panel_id: content_sha256} — exactly panel-diff's map.
- UNIT-FILL-PDF view: {scene_id: {panel_id, setting, background, asset_id}}.
  setting/background/asset_id are NOT in segments/pages truth today
  (SCENE-CREATE takes setting at mint; background starts "void"). So the fill
  view cannot be derived from assembly inputs alone — UNIT-FILL-PDF's
  ready_when must either name where those three fields are produced, or the
  record grows them from a named upstream (PDF-SEG-CONTEXT is the candidate;
  unverified here). Named as an open edge, not silently filled.

## Checker (the part that un-HELDs)

New `pdf_checks.py panel-map` mode, selftest-planted like panel-diff:

- recomputes panels[] from segments.json + pages_files at their pinned shas
  and refuses any record that differs (hand-written map plant must refuse);
- pdf_sha equals sha256 of the PDF file it names; scene-lines ids equal
  panels' scene_ids in order;
- exact key sets, duplicate keys refuse, empty panels refuse.
UNIT-SYNC-PDF ready_when then names: old/new panel_map records present at
old/new sha with panel-map check exit 0 — HELD line deleted in the same bump.
UNIT-FILL-PDF ready_when repoints from PDF-FINAL100 to the same record once
the setting/background/asset_id edge above is settled.

## Waves

22-wave table still not in first-run-campaign-draft.md at head 82b3717a
(Ravi section remains the r-859 placeholder). Hadi reviewing campaign order;
nothing mints or launches before his go. Wherever the PDF chain sits in the
waves, the producer bump (A) must land before the first UNIT-SYNC-PDF instance
is minted claimable — that ordering edge is the only wave input from here.
