# PDF-APPLY review r7 — Ravi, 2026-12-15
type: PDF-APPLY v6
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v6 file this round; steps, deliverable regression and lenses below are carried from r6 (same version v6, type unchanged since).

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing deliverable or note paths — runnable.
step 2: Apply one feedback item re-rendering only allowed_pages, preserving identical scene lines in order, writing pdf_sha record and bound submit note — runnable; render-hash boundary now covers pictures.
step 3: Seal final commit with git show FETCH_HEAD readback per target file and submit note instance/result lines — runnable.

deliverable 1: apply_diff pdf_checks.py apply-diff --before-file --allowed-pages — planted-fail: good page-2 change exit 0; page-3 picture-only change exit 1 render changed; page-3 text change exit 1; unchanged PDF exit 1 sha unchanged; copy-of-after before_file with all-zero before_sha exit 1 sha mismatch.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: record of after.pdf exit 0; same record against before.pdf exit 3 REFUSED pdf_sha mismatch.
deliverable 3: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: after.pdf exit 0 and before baseline exit 0; banana/potato renamed lines exit 1 ids != [sc-a, sc-b]; dropped lines exit 1 no scene lines.
deliverable 4: hq_note container_checks --expect verdict_ref/item_id + grep -qx instance + five-word result regex — planted-fail: correct note exit 0; item_id F-9 note exit 1; prose-only instance mention exit 1; result: x exit 1.

standards: transcript T1 (locked wording, feedback applied as alternate); visual V5, V7 (re-rendered page keeps lettering/layout) — T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-STAMP80 produces feedback item and verdict ref; PDF-SEGMENT produces segments.json scene ids; PDF-ASSEMBLE produces before_file/before_sha record and scene-line emission.

## Four lenses
category: atomic builder, pdf/production, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; item ids, pages and shas are minted.
compartment: unit is right; one feedback item applied to the unit PDF.
information flow: transcript->PDF; scene ids re-read from segments.json, before bytes bound by sha, allowed-pages boundary now proven for text and rendered pictures.

Hardening (not verdict): allowed_pages remains a free mint value because PDF-STAMP80 records Hadi's exact words, not a structured item-page field (r5, parked); result regex refuses digits/punctuation in honest wording (false refusal, not a pass on wrong input).

verdict: problems
problem: (1) allowed_pages is not bound to the feedback item's pages: PDF-STAMP80 records no item-to-page field, so the minter sets allowed_pages unchecked | planted: grep -cE 'item[^|]{0,30}page|pages?:' job_types/pdf/PDF-STAMP80.md exit 1
