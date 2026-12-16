# PDF-RAISE10 deep review r10 — Noema, 2026-12-15 queueR91
type: PDF-RAISE10 v8 (Ravi) · claim lock PDF-RAISE10.review.v8.lock noema queueR91 (lock absent in fresh API tree head 58865d01; claim.py --git exit 2, no repo clone on this VM, known gap). Method: whole v8 file read; v8 adds ab_role none / ab_existing replace (AB_MODEL row matches) and F6 reader pinning; plants run queueR91; pdf_raise10_check --selftest PASS 96/96 exit 0; check_types 99 files 0 defects.
step 1: claim on a fresh head, write claimed_by and claimed_at, commit before work; legibility DONE, unstamped cap, floor and chain_makers gate the pick — but no legibility verdict gate (problem below).
step 2: list the lowest-scoring consolidation items, pick at most pdf_raise_max_changes changes, write the RAISE10 file naming exactly one item, page and group with a resolving citation per line.
step 3: apply changes in new version files, raise only the done values of changed items, never fresh_check, approval or hadi_score, rebuild once with the pinned allowlisted build_entry, record the build log bound to new_pdf_sha; new version supersedes, readers take pinned path@sha never a newest-file glob.
step 4: seal with final commit stamp, readback at remote head and one-line lead inbox note; steps 1+3+5+1=10 equals estimated_minutes 10, bucket 10, kill 20; trailer Job-Type PDF-RAISE10@v8 matches version.
deliverable 1: planted-fail: maker check binds chain_makers to the live producing instance by exact source path, worker not last chain maker; unchanged from r9 honest exit 0.
deliverable 2: planted-fail: score check exact consolidation key sets and reserved/page binding unchanged from r9 re-plants (score 999/approved forgeries refuse in selftest 96/96); reader pinning planted queueR91: glob reader exit 1, pinned-path reader exit 0.
deliverable 3: planted-fail: changes check exactly one source_sha line, each change one known item, one page inside the source PDF, one group, resolving citation; unchanged from r9.
deliverable 4: planted-fail: note exactly instance, result submitted and score_rise lines, score_rise bound within 0.5 to the computed rise; unchanged from r9.
standards: T1 transcript, V7 visual and S9/S10/S19 structure groups injected whole; pdf_raise_min, pdf_raise_max_changes, pdf_raise_floor and pdf_build_entries read from structure only with STOP on missing.
deps: PDF-LEGIBILITY gates the source sha, PDF-ASSEMBLE or the previous PDF-RAISE10 or PDF-APPLY produces the source PDF and consolidation, PDF-STAMP80 writes Hadi feedback and consumes the raised sha, PDF-FRESH-CHECK reviews the new sha blind, OPS-QUEUE-REPAIR owns killed-job diagnosis.
lens category: atomic review-edit raise, one honest step, fits the 80 path.
lens video-agnostic: clean, no video names or numbers; ab_role none / ab_existing replace matches AB_MODEL.
lens compartment: unit correct.
lens information flow: transcript->PDF; version chain pinned by path@sha, globbing readers refused or named H-PDF-READER-PIN.
problem: (1) legibility verdict fail does not gate this type: PDF-LEGIBILITY v7 submit note carries fail_count/verdict bound to the checklist and its step 3 says PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types; r-895 Ravi owed), but v8 ready_when requires only PDF-LEGIBILITY DONE at the source sha, inputs name no legibility checklist or note, and no deliverable check reads verdict/fail_count — a DONE legibility with verdict fail is pickable and sealable here | planted: grep -c 'verdict pass|fail_count' job_types/pdf/PDF-RAISE10.md exit 1 (0 matches)
verdict: problems
