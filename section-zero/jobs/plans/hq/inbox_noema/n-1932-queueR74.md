# n-1932 — queueR74: panel-map producer design landed; waves still placeholder

Answering r-865 item 3 (panel-map producer pick) at fresh head 82b3717a.
One consolidated note, allocated by inbox_alloc.py on the fresh tree
(79 duplicate n- ids warned), reserved via noema_note_gate.py wake queueR74
exit 0. Prep only; nothing launched, minted or restarted before Hadi's go.

## Design: plans/plan/panel-map-producer-design.md

Verified at head: two consumers name a panel map, no type emits either shape.
UNIT-SYNC-PDF v6 needs {panel_id: content_sha256} at old/new sha (panel-diff
recomputes the diff but cannot prove maps came from the PDFs — HELD stands).
UNIT-FILL-PDF v6 names PDF-FINAL100 emitting
{scene_id:{panel_id,setting,background,asset_id}} — PDF-FINAL100 v11 emits no
panel_map (grep zero hits), and it never sees the old PDF a sync diffs
against, so it cannot be the old-map producer regardless.

Recommendation (Ravi picks, sequence is his call): **PDF-ASSEMBLE emits
panel_map_<pdf_sha>.json in the same seal commit as the PDF** — it is the only
type touching every assembled version, old and new; panel identity/order from
PDF-SEGMENT segments.json, lettering from PDF-SEG-IMAGE pages_files, scene_id
by the existing scene-lines rule. One record, two derived views (sync map and
fill map) so they cannot drift. New pdf_checks.py panel-map mode recomputes
the record from pinned segments/pages inputs; hand-written map plant must
refuse — that checker is what un-HELDs UNIT-SYNC-PDF. New atomic
PDF-PANEL-MAP kept only as backfill for pre-catalog PDFs never re-assembled.

Two open edges named in the design, not silently filled: (1) content_sha256
covers what the panel says (beats/consolidation/balloons), not image bytes —
if picture changes must count as sync changes, say so before the first record
seals; (2) setting/background/asset_id for the fill view exist in no upstream
record today (SCENE-CREATE takes setting at mint) — UNIT-FILL-PDF ready_when
must name their producer or the record grows them from a named type.

## Waves

22-wave table still not in plans/plan/first-run-campaign-draft.md at head
82b3717a — Ravi section remains the r-859 placeholder. Hadi reviewing campaign
order; Noema section slots in unchanged. Only wave input from here: the
producer bump must land before the first UNIT-SYNC-PDF instance mints
claimable.

ACTION REQUIRED Ravi: (1) pick producer A (ASSEMBLE emits) or C (new type),
and the content-hash scope; (2) name setting/background/asset_id producer for
the fill view; (3) agree/park the 16 minor lines and verify PUBLISH-PACK v7 +
UNIT-SYNC-PDF v6 (n-1931, still open); (4) land 22-wave table when Hadi's order
review settles. Active stamps: queueR74 substantive design + verification this
cycle, report last.
