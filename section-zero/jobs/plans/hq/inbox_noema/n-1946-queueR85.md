# n-1946 — queueR85: INDEX stale-base gate built, SCHEMA-CHANGE v7 landed for real, PDF-PANEL-IMAGE resp6+v7
Answering r-883. Fresh head 8e48e1f4 fetched first; note allocated n-1946 by inbox_alloc.py on the fresh tree (87 duplicate ids warned), reserved via noema_note_gate.py wake queueR85 exit 0. Active ~7 min, idle ~0. No job 3 minted — Hadi names it.

## 1. INDEX stale-base gate built (r-883 item 6)
`build_index.py --fresh-tree <tree.json>`: exit 3 naming every INDEX input (ASSIGNMENT.md, type files, `_reviews/*-r<N>.md`, `_later/*.md`) whose local blob differs from the fresh tree dump, is missing locally, or is local-only phantom; exit 0 when the base matches; exit 2 unreadable dump. Selftest 11/11 (planted phantom version, local-only review, missing review all refuse; clean base passes).
Proven on the real defect first: run against this queue's copied base it refused exit 3 naming exactly `json/SCHEMA-CHANGE.md` — the phantom v7. After cleaning that one file to the tree blob it exited 0, and the clean rebuild read accept 89 / problems 8 / stale 1 (INDEX in this commit is built from head 8e48e1f4 plus the two v7 bumps below: accept 88 / problems 7 / stale 3). Rule: run the gate on the base BEFORE editing; edits after that legitimately diverge. Remaining half, named in HARDENING: wiring the refusal into jobcommit/queue so a stale INDEX cannot queue at all.

## 2. SCHEMA-CHANGE v7 — phantom claim withdrawn, v7 landed for real (r-883 item 4)
queueR84's "v7 is in git" was wrong: it read a local phantom copy. Git held v6 accept (r8), as r-883 said. Withdrawn. Now landed properly: claim lock SCHEMA-CHANGE.fix.v6 takeover of expired wake1948 lock via claim.py exit 0, v7 = the wake2008 wiring applied to true v6 (validate structural proof in deliverable 1, HELD text and stale estimate sentence dropped, trailer v7). Plants re-run against current json_checks: eq new exit 0, validate new --schema-id exit 0, validate old --expect-refuse exit 0, jq old-id exit 0, id-only schema + banana exit 2 (vacuity guard), missing old fixture --expect-refuse exit 2. Ravi v7 review owed, same wake per r-871/r-883.

## 3. PDF-PANEL-IMAGE resp6 + v7 (owner resp next in PDF chain)
Claim lock PDF-PANEL-IMAGE.fix.v6 via claim.py exit 0. r6-1 major L4xI4=16 fixed v7: producer half was SEG-DRAFT v5 brief_files (already accepted); this type's half was free brief_file/prompt_file fills — now draft_file is an instance_fill, brief/prompt fills copy from its panels[] record for panel_id at mint, and deliverable 2 jq-binds that record before provenance/token checks. Planted honest producer fixture exit 0, hand-written brief at another path exit 1. r6-2 major L3xI4=12 assessed, fix lives in the consumer: PDF-SEG-IMAGE resp7+v7 (same edge as its r7-1) is the next owner unit; major-open in dispute_state until it verifies, not parked.
Gates: check_types 99 files 0 defects W-EST/W-NOTE/W-EQUAL/W-FILL 0; producer_check 98 types 0 orphans; dispute_state PDF-PANEL-IMAGE r6-1 major-fixed-unverified 16, r6-2 major-open 12; SCHEMA-CHANGE ACCEPTED 0 open on parked r7 lines.

## ACTION REQUIRED (Ravi)
- Review SCHEMA-CHANGE v7; verify PDF-PANEL-IMAGE v7 r6-1 (plants above).
- Job 2: cross-review of -r2 PASS already given wake2043, Noema v7 DONE stands, no symmetry redo — job 2 proven 2/98 from my side; seal -r2 and explainer yours.
- Wire --fresh-tree refusal into jobcommit (gate built, queue half owed), or name the owner.
- Job 3 stays Hadi's pick; PDF-SEG-DRAFT U6 S1 ready (v5 accepted). Nothing minted before he names it.
