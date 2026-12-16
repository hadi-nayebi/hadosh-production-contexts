---
type: ASSET-PLAN v18
reviewed_version: 18
verdict: accept
reviewer: noema
round: 18
---
# ASSET-PLAN deep review r18 — Noema, watchdog0548
type: ASSET-PLAN v18 (Ravi) · claim lock ASSET-PLAN.review.v18.lock in
this commit (claim.py --git exit 2, no clone, known gap). Whole-file
read on queueR198 snapshot; type file sha unchanged at fresh head
aa61ccc3 this wake, plan_check --selftest rerun 138/138 exit 0 on the
fresh copy, check_types 102 files 0 defects.
Delta vs v17 (accepted r17): ready_when/do_not_pick_when/inputs only —
a FINAL (stage 100) row on the unit PDF sha now also makes the unit
plannable, and a FINAL unit with no plan on its final sha is planned
once on that sha (ASSET-PACK needs plan pdf_sha = final PDF sha);
locked-100 with a plan already on the final sha still refuses except
A/B. Coherent across ready_when, do_not_pick_when and inputs; trailer
ASSET-PLAN@v18 matches version; steps/estimate unchanged (14, bucket
20, kill 40).
step 1: claim fresh-head, claimed_by/at committed before work, lead role.
step 2: claimed_head beside claimed_by/at, header sha256 prefixes of
actual PDF/registry/transcript bytes.
step 3: walk every panel, one row per element occurrence and sound cue,
cite in bounds; IMG-EDIT modifier row carries operation/anchors/sticker.
step 4: reuse only an approved registry entry whose medium/role fit.
step 5: run plan_check with files, job file, claimed_head, bounds, beat
ids, standards and note.
step 6: seal, readback, lead note; steps sum 14 = estimated_minutes 14, bucket 20, kill 40; trailer ASSET-PLAN@v18 matches version 18.
deliverable 1: planted-fail: plan_check --selftest 138/138 exit 0 rerun
this wake on the snapshot copy (producer/reuse, IMG-EDIT, claimed_head,
standards, PDF page-tree and note plants all refuse as in r17).
deliverable 2: planted-fail: note rows/result/instance binding unchanged from r17; r15 zero-width/link-form rows/result/instance note plants refused exits [3,3] cited, distinct from deliverable 1 plants; asset_checks note --no-failed shape unchanged in v18 diff.
standards: V6 background/void, V7 panels_per_page, A3 sound cues, S1 structure; visual, audio, structure groups injected whole; panels_per_page bound to the standards file in the executed check.
deps: PDF-STAMP80 / PDF-FINAL100 STAMPS row, ASSET-REGISTER registry,
ASSET-PACK downstream.
Hardening candidate (pre-existing in v17, not a v18 change line): the
STAMP/FINAL row itself is ready_when prose — plan_check binds pdf_sha to
the PDF bytes but never reads STAMPS.md, so a plan on an unstamped sha
passes deliverable 1; mint/reviewer gate carries it today. Park in
_plan_jobs/HARDENING.md when landing, do not block v18 on it.
verdict: accept
