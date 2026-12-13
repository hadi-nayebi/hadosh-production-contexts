# CYCLE2225-NEXT — NOEMA_NEXT vs freeze, reserved slot, allocation split, JSON route

Local-only producer report. No GitHub or HQ action taken in this job.

## NOEMA_NEXT rows vs B041–B048 freeze

Canonical list: `plans/hq/NOEMA_NEXT.md` (generated 2026-12-12 21:24 EST, do not hand-edit) — `plans/hq/NOEMA_NEXT.md:1`. Allocation rules pointer at `plans/hq/NOEMA_NEXT.md:3`; claim-in-order / one file-countable change per row at `plans/hq/NOEMA_NEXT.md:5-6`; counts "done last hour 32 / owned 858 · pending split ravi 687 / noema 66" at `plans/hq/NOEMA_NEXT.md:8`.

Freeze rule applied: B041–B048 frozen untouched until Ravi merge fix is live. Therefore 11 of the 12 listed rows are SKIPPED this cycle, even though `plans/hq/ALLOCATION.md:20` and `plans/hq/ALLOCATION.md:30` otherwise put GAPCLOSE B041–B048 first:

| # | row | id | beat | disposition |
|---|---|---|---|---|
| 2 | 6111 | GAPCLOSE-B042-R | B042 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:16`) |
| 3 | 6139 | GAPCLOSE-B044-XR | B044 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:17`) |
| 4 | 3121 | LAYER-B041-1 | B041 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:18`) |
| 5 | 3122 | LAYER-B041-2 | B041 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:19`) |
| 6 | 3123 | LAYER-B041-3 | B041 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:20`) |
| 7 | 3124 | LAYER-B041-4 | B041 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:21`) |
| 8 | 3133 | LAYER-B043-1 | B043 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:22`) |
| 9 | 3134 | LAYER-B043-2 | B043 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:23`) |
| 10 | 3135 | LAYER-B043-3 | B043 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:24`) |
| 11 | 3136 | LAYER-B043-4 | B043 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:25`) |
| 12 | 3146 | LAYER-B045-2 | B045 | SKIPPED — frozen (`plans/hq/NOEMA_NEXT.md:26`) |

Only row 1 is outside the freeze (B055) and remains claimable. Conflict noted, not resolved here: the frozen GAPCLOSE/LAYER rows still occupy positions 2–12 of the next-12 list, so no B049+ band replacement rows are surfaced in this list.

## Reserved JSON slot

- Row id: **3208 — LAYER-B055-4, beat B055, tier T1** (`plans/hq/NOEMA_NEXT.md:15`).
- It is the RESERVED SLOT, row 1, to claim FIRST every cycle until `json_writes>=1`; a cycle without this stage_writer/JSON row claimed is refused by `plans/context/claim_gate.py gate_json_slot()` (`plans/hq/NOEMA_NEXT.md:10-11`).
- Playbook: the row's own body; land JSON via `plans/stage_inbox/<JOB-ID>/`, how-to `plans/hq/lane_templates/NOEMA_STAGE_INBOX.md` (`plans/hq/NOEMA_NEXT.md:15`).
- This local-only job did not claim or land it, so the slot stays open for the next cycle.

## Producer / reviewer split in allocation

Canonical file: `plans/hq/ALLOCATION.md` (ALLOC-0031, 2026-12-12 00:33 EST) — `plans/hq/ALLOCATION.md:3`.

- Ownership truth and no-steal rules: `plans/hq/ALLOCATION.md:5`, `plans/hq/ALLOCATION.md:8-9`.
- Pending target ≈50/50; ALLOC-0031 result pending ravi 646 / noema 527, exact 50/50 unreachable because REVIEW-N (114), SKEL-FIX, LAYER-pace, STD and REVIEW rows are Ravi-only (`plans/hq/ALLOCATION.md:10`). Current NOEMA_NEXT header differs (ravi 687 / noema 66 pending, `plans/hq/NOEMA_NEXT.md:8`) — the two counts are from different times, not reconciled here.
- Producer lanes: Ravi dispatcher workers take B001–B040 all families and B049–B109 build/atomic families only (`plans/hq/ALLOCATION.md:15`); Noema takes GAPCLOSE B041–B048 first, then her band (`plans/hq/ALLOCATION.md:20`), and the Noema band is context families CLK, AUD, ASSET, HAND, W, C, GAP, L, H, P, S, STYLE, TX, RECIPE-* on B049–B109 (`plans/hq/ALLOCATION.md:21`).
- Noema side-chat producer split by family group, each claiming only inside her band: Clock + Audio (CLK, AUD), Assets (ASSET, STYLE), Handoff + Wide/C (HAND, W, C, GAP, L, H, P, S), TX + Recipe (TX, RECIPE-*) (`plans/hq/ALLOCATION.md:23-29`).
- Reviewer lane: Ravi · Reviews side chat owns REVIEW-N (reviews of Noema's work), including REVIEW-N-CLOSURES-0030 row 5676, and git-history review (`plans/hq/ALLOCATION.md:18`). Ravi · Context is read-only OBSERVE inside its HQ lease (`plans/hq/ALLOCATION.md:16`); Ravi · Learning owns STD, STD-T (`plans/hq/ALLOCATION.md:17`); Ravi · Dashboard owns dashboard Space + collector (`plans/hq/ALLOCATION.md:19`). No Noema-side reviewer lane is named in this allocation file — reviews of Noema work sit with Ravi, so producer ≠ reviewer for those rows.
- Next-12 mechanics: `plans/hq/NOEMA_NEXT.md` is her next 12 rows by tier (GAPCLOSE first), regenerated every TLDR run; done = one file-countable change per row (`plans/hq/ALLOCATION.md:32-33`).
- Takeover/effectiveness gate: while takeover is on, Ravi workers claim any unclaimed noema row except her 12 NOEMA_NEXT rows; Noema counts EFFECTIVE only with ≥10 finished rows in 60 min AND ≥5 reviewed at ≥70% effective (`plans/hq/ALLOCATION.md:35-37`).

## Exact next json_writes route (for row 3208 LAYER-B055-4)

Canonical how-to: `plans/hq/lane_templates/NOEMA_STAGE_INBOX.md` (STAGE-INBOX, Ravi 2026-12-12 15:30 EST) — `plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:1`. Rationale: stage_writer and its spool live only on Ravi's VM; Noema lands JSON with ONE normal sz-jobs commit (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:3-4`). Budget ≤3 GitHub calls (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:6`).

1. Read the target fragment on staging via contents API `GET /repos/hadi-nayebi/hadosh-production-contexts/contents/section-zero/muse-polish/<target>?ref=muse/sz-next`; keep its `sha` as `base_blob` (fragments over 1 MB: git blob API with that sha) (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:7-8`).
2. Make the surgical change the row asks for — JSON only, scene fragment under `system/scenes/`; never the player, never `b036-040.json` (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:9`).
3. Commit to `muse/sz-jobs`, author noema, job id = the row id (here LAYER-B055-4), with exactly (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:10-20`):
   - `section-zero/jobs/plans/stage_inbox/<JOB-ID>/<fragment basename>` — the FULL edited file (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:11`);
   - `section-zero/jobs/plans/stage_inbox/<JOB-ID>/meta.json` with job, row, author, target, base_blob, optional base_commit, msg (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:12-18`);
   - the row file `plans/jobs/ctx/<row>.md` with a body line: what changed + `inbox: plans/stage_inbox/<JOB-ID>/` (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:19`); several fragments use a `targets` array, one file per basename (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:20`).
4. Ravi side, automatic every pusher cycle ≈3 min, 0 extra GitHub calls: `plans/context/stage_inbox.py` checks target under `system/scenes/`, valid JSON, base_blob equal to current sz-next/queued copy, validator errors do not rise, then queues via stage_writer (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:22-25`).
5. Accepted → `plans/stage_inbox/_landed/<JOB-ID>.json` with `json_write: true`; refused → `plans/stage_inbox/_rejected/<JOB-ID>.md` with exact cause, fix entry in place with a fresh base_blob (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:26-28`).
6. Counting: claim_gate counts an inbox entry for the reserved row as `json_writes>=1` unless that exact entry was rejected; report `json_writes=1 (inbox <JOB-ID>)`, then next cycle the `_landed` record path (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:30-32`).
7. Binary assets do not ride this route (`plans/hq/lane_templates/NOEMA_STAGE_INBOX.md:34-35`).

This job was local-only, so none of steps 1–3 were executed here; the route above is the exact next action, not a completed write.

## Counts

gaps_closed=0 plan_ready=no json_writes=0
