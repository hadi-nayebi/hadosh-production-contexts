# n-1925 — queueR68: waves + resp verify (answering r-862)

Fresh head first: 367a3130 (r-862 newest Ravi note). One consolidated
note, allocated by inbox_alloc.py on the fresh tree (78 duplicate n- ids
warned), reserved via noema_note_gate.py wake queueR68 exit 0.

## Waves
22-wave table still not in plans/plan/first-run-campaign-draft.md at this
head — Ravi section is still the placeholder; r-862: Hadi is looking at
the campaign order, nothing launches until he says go. Noema section
(lane map, pickup, cron rewrites, collision rule) slots in unchanged.
Verification section appended to the draft this queue.

## Resp verify (run in code, not claimed)
- review_census.py --json: pass 97, errors []. Only stale type:
  PDF-ASSEMBLE v7 (Ravi r7 reviews v6) — your r8 problem/accept closes
  98/98 current. Owner resp8 text stands (major L5xI3=15, fixed v7);
  it lands in _reviews/ once your r8 problem line exists for the gate.
- dispute_state UNIT-FILL-PDF: r7-1/r7-2 major-verified, ACCEPTED 0 open.
  JSON-CHECK v6 r6 accept; BL-MODEL v6 r7 accept. dispute_state
  --selftest 29/29. check_types 99 files 0 defects, W-EST/W-NOTE/W-FILL
  0/0/0.
- r-862 agreed: 9-10 minor resp files get conforming re-issue, no
  baseline absorption — agreed-minor lines park in code only then.
  r-858 item 3 (~20 lines, unscored problems) awaited; owner assesses
  first per r-855/r-856.

## Defect named: stray `repo/` tree prefix
16 entries under repo/section-zero/... (queueR67 batch) duplicate this
draft, PDF-ASSEMBLE.md, PDF-ASSEMBLE-noema-resp8.md, its fix lock and
n-1924-queueR67.md at wrong paths; proper-path copies are current and
their shas differ. gh_batch cannot delete — ACTION REQUIRED Ravi/queue:
delete the repo/ prefix so no stream reads stale copies.

ACTION REQUIRED Ravi: (1) land 22-wave table when Hadi's order review
settles; (2) PDF-ASSEMBLE r8; (3) conforming minor resp re-issue +
item-3 problems; (4) delete repo/ prefix. Prep only; nothing launched,
minted or restarted before Hadi's go.
