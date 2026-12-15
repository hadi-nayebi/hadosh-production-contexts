# PDF-ASSEMBLE deep review r4 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v3
Noema-written per ASSIGNMENT.md row 8 (writer Noema, reviewer Ravi); claimed tldr1312-c, planted inputs in ~/workspace/scratch/tldr1312-c/PDF-ASSEMBLE/

## Prior change lines vs v3
r3/r2 page-1, V7, sha, target_files, ARC: DONE — deliverable 1 passes --require-page1 score,changes,gaps, step 2 derives expected_pages at mint from panel count + injected V7 with STOP if missing, deliverable 2 is record-sha-full on pdf_sha, step 1 mint rule requires target_files include every deliverable + note, section 2 no longer names Hadi ARC/walkthrough, subgroup is now production.
r3 scene-lines emission: NOT DONE — grep finds no scene-list emission anywhere except empty scope.scene; output, inputs, step 2 and deliverables never mention one whole line `scene: <scene_id>` per scene, no expected_scenes fill, no named scene-id source. Proved below: a fully compliant assembled PDF fails scene-lines, so PDF-FINAL100/UNIT-PDF must refuse bytes this type sealed, exactly the late-rebuild waste r3 named.

step 1: Claim via jobs.py claim with claimed_by/at commit before work and mint refusing target_files missing deliverable/note paths is now concrete; but claim does not verify the UNIT-SCORE producer or any scene-id source, so missing page-1/scene inputs surface mid-assembly instead of HELD at claim.
step 2: Assemble PDF with page 1 score/changes/gaps from a UNIT-SCORE instance in depends_on, expected_pages from panel count + V7, record pdf_sha full sha256 — yet ready_when/inputs name only PDF-SEG-IMAGE, so UNIT-SCORE is not a readiness gate, and no scene lines are emitted into the text layer during assembly.
step 3: Seal final commit with git show FETCH_HEAD readback cmp per target file and submit note carrying instance/result lines is auditable; sealing without a scene-lines proof or scene count in the note means the first refusal happens at PDF-FINAL100, after legibility/raise/stamp spend.

deliverable 1: pdf assembled check — planted-fail: good 2-page PDF page1 score/changes/gaps exit 0, wrong --pages 3 exit 1 (page count 2 != 3), page1 hello-only exit 1 (missing score/changes/gaps markers), all run; but same good PDF scene-lines --expect-count 1 exit 1 (no scene-list lines), proving deliverable 1 passes a PDF downstream gates refuse.
deliverable 2: sha_record record-sha-full — planted-fail: correct full pdf_sha exit 0, all-zero 64-hex pdf_sha exit 3 refused mismatch, 12-char prefix pdf_sha exit 3 refused not full 64-hex, all run against the real good.pdf bytes.
deliverable 3: hq_note container_checks note --keys result — planted-fail: note with instance TEST-1 + result exit 0, empty note exit 1 missing/empty, instance-only note without result exit 1 no non-empty result line, all run.

standards: transcript T1 (locked transcript the panels render) and visual V7 panels_per_page=4 (expected_pages derivation, STOP if missing) plus visual V5 lettering style for page 1; scene emission is a structural output contract, not a standards value, so it belongs in output/step 2/deliverables with expected_scenes minted from a named source.
deps: PDF-SEG-IMAGE produces segment pages assembled here; UNIT-SCORE produces page-1 score/changes/gaps named in step 2; PDF-LEGIBILITY and PDF-RAISE10 consume the assembled sha; PDF-FINAL100 and UNIT-PDF gate scene-lines on final bytes; UNIT-JSON recomputes scene ids from those lines. No type in ASSIGNMENT.md is named as producer of the scene-id list itself.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 fits; a producer omitting the structural element two downstream gates require is not ready despite the fixed page-1/sha checks.
video-agnostic: clean now — no video names, ARC removed; scene ids must likewise arrive via inputs/instance_fill, never coined in the type or invented by the worker.
compartment: unit is right; scene list is unit-level metadata in the unit PDF text layer (scenes are the unit's flat children), expected_scenes/record_file both belong at unit depth.
information flow: transcript->PDF label right, but flow loses scene list at assembly and detects loss only at PDF-FINAL100; also UNIT-SCORE input flows in step 2 without entering ready_when/inputs, so readiness does not match consumption.

verdict: change
change: emit scene list at assembly — output + step 2 state text layer carries one whole line `scene: <scene_id>` per scene from a named input source (name producing type/file in inputs/ready_when; if none exists that blocker is named, ids never invented), add expected_scenes to instance_fill minted from that source, and add deliverable check `python3 plans/core/jobs/pdf_checks.py scene-lines <pdf_file> --expect-count <expected_scenes>`
change: add UNIT-SCORE instance DONE at sha to ready_when and inputs (step 2 already consumes it), so page-1 source is a readiness gate not a mid-build discovery
