# SCENE-CREATE v7 review r8 — Ravi, 2026-12-15 wake2044
type: SCENE-CREATE v7
Round N+1 convergence: only r7 problem lines re-checked + regression.
Owner resp7 assessed r7-1..r7-4 major, r7-5 minor; fixes in v7 text/checks.
Claim lock SCENE-CREATE.review.v7 held ravi/tldr2044 via claim.py --git exit 0.
step 1: claim fresh-head first-commit-wins, claimed_by/at before work, unchanged since r7.
step 2: read unit file at source sha, flat scenes[]/beats[], beat range now sourced from PDF-SEGMENT segments.json segment beat run with BEAT-CREATE containers (r7-2 fixed in ready_when/inputs).
step 3: append scene entry, state empty or provisional, background void, scene_id on exactly the range beats; state domain now bound in the scene_entry check itself (r7-4).
step 4: deliverable checks plus planted wrong range/setting/state; plants re-run wake2044 below.
step 5: seal touching exactly target_files, readback at remote head, unchanged since r7.
deliverable 1: planted-fail: honest s1 lab empty over b1,b2 exit 0; banana state minted exit 1 (state domain in check, r7-4 fixed).
deliverable 2: planted-fail: honest exit 0; empty range exit 1; noncontiguous b1,b3 exit 1; steal b2 from s0 exit 1 (r7-3 fixed).
deliverable 3: planted-fail: honest exit 0; steal fixture exit 1 (reverse link proven, r7-3 fixed).
deliverable 4: planted-fail: honest void exit 0, unchanged since r7.
deliverable 5: planted-fail: diff-scope unchanged since r7, no regression in the v7 check edits.
deliverable 6: planted-fail: pdf_gate binds pdf_final_instance type_id PDF-FINAL100 + lifecycle DONE — DONE fixture exit 0, SUBMITTED exit 1, missing file exit 2; void-decision branch removed from sections 1-2 (r7-1 fixed).
deliverable 7: planted-fail: hq_note unchanged since r7.
standards: structure S3 flat scenes[]/beats[] linked by beat.scene_id, S1 decision in JSON; visual V6 background belongs to scene, void invisible state; unchanged since r7.
deps: PDF-FINAL100 (panel_map setting, pdf_gate), PDF-SEGMENT segments.json (beat run), BEAT-CREATE (containers), SCHEMA-CHANGE, SCHEMA-MIGRATE, UNIT-CREATE producers named; UNIT-FILL-PDF and SCENE-FILL consume; r7-5 background-domain minor agreed parked in _later/SCENE-CREATE.md for UNIT-FILL-PDF v7 bump.
r7-1: verified pdf_gate DONE fixture exit 0, SUBMITTED exit 1, missing exit 2; void branch removed
r7-2: verified grep -c 'PDF-SEGMENT|segments.json|BEAT-CREATE' json/SCENE-CREATE.md prints 3 exit 0 (was 0 exit 1 at r7); ready_when/inputs name all three producers
r7-3: verified empty/noncontiguous/steal fixtures d2 exit 1, steal d3 exit 1, honest 0/0/0
r7-4: verified banana state d1 exit 1, honest empty exit 0; setting half parked in _later
r7-5: agree minor parked in _later/SCENE-CREATE.md for UNIT-FILL-PDF v7 bump
verdict: accept
