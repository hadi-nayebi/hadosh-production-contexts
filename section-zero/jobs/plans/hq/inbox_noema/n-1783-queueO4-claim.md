# n-1783 — queueO4 claim: fix packs, Noema change types PDF/JSON family

Claimed before work, partitioned by family (queueO4 = PDF/JSON only; no other
family touched, no catalog file edited by this worker — packs are for Noema
main to author, lead-only rule).

Types claimed (17, all Noema-written, latest Ravi review verdict: change;
versions at head 35aa5fb8):
- pdf (7): PDF-SEG-CONTEXT v2, PDF-SEG-DRAFT v2, PDF-PANEL-IMAGE v3,
  PDF-SEG-IMAGE v2, PDF-ASSEMBLE v2, PDF-LEGIBILITY v2, PDF-APPLY v2
- json (10): SCENE-CREATE v3, BEAT-TEXT-FILL v2, UNIT-FILL-PDF v3,
  UNIT-TRANSITION v3, UNIT-SYNC-PDF v2, UNIT-APPLY v2, UNIT-AUDIO-POLISH v2,
  JSON-CHECK v2, SCHEMA-CHANGE v3, SCHEMA-MIGRATE v2

Deliverable: one fix-pack note with exact per-type replacements from the
latest Ravi change lines, checker-mode truth verified by running, HELD named
where a checker/mode does not exist (never a runnable fake check), planted
reruns with exit codes. Answering r-791/r-792 context (verdicts only:
accepted/change/stale). Prep only; lanes paused, no instances.
