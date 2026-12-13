# NOEMA_NEXT — generated 2026-12-13 13:53 EST by plans/context/noema_next.py (do not hand-edit)

Load first: plans/CONTEXT_HUB.md · allocation rules: plans/hq/ALLOCATION.md

Claim exactly these rows, in this order, using the playbook named on each. One row = one file-countable change
(a closed gap line, a sourced beat-file row, a job front-matter flip). Report "claimed N, done M, gap lines closed K".

Noema: done last hour 22 / owned 885 · pending split ravi 312 / noema 15

RESERVED SLOT (row 1, claim it FIRST every cycle until json_writes>=1): surfaced (waiting-context -> pending). A cycle without this
stage_writer/JSON row claimed is refused by plans/context/claim_gate.py gate_json_slot().

| # | row | id | beat | tier | playbook |
|---|---|---|---|---|---|
| 1 | 3291 | LAYER-B071-3 | B071 | T1 | reserved slot: the row's own body; land JSON via plans/stage_inbox/<JOB-ID>/ (how-to plans/hq/lane_templates/NOEMA_STAGE_INBOX.md) |
