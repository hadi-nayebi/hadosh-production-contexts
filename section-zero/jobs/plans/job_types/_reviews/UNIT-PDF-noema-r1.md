# UNIT-PDF v2 deep review (Noema, 2026-12-15 09:53 EST wake)
Read whole file fresh at head 745e60e9; type blob bc05d106. Planted inputs run for real against jobs.py and pdfscore.py from the same head; exit codes below. IMG-GENERATE/IMG-FIND/VID-EDIT/VID-BLENDER-RENDER already carry r2/r3 reviews awaiting Ravi fixes, so this wake takes the next unreviewed Ravi type in assignment order instead of re-reviewing unchanged files.
step 1: claim commit precedes work, but a composite parent claimed now is kill-scanned at 20 minutes while its children legitimately run far longer, so claim timing contradicts composite lifetime
step 2: minting twelve children in dependency order is the right parent job, yet no step verifies the minted set equals the children list, so a partial mint is invisible later
step 3: status file lists child ids and lifecycle, but no deliverable check ever reads that file, so a stale or empty status passes beside a green children command
step 4: close only when PDF-FINAL100 is DONE is stated here, but the deliverable command below passes on cancelled children, so the step rule and its proof disagree
step 5: seal readback plus lead note is right, but the note and the final PDF are absent from target_files while the done-check says the commit touches exactly target_files
deliverable 1: children --all-done planted-fail: one single CANCELLED PDF-SEGMENT child and no other children PASSED exit 0 tested (CHILDREN DONE 1/1); jobs.py counts CANCELLED and INVALIDATED as finished and never checks the expected twelve types or that PDF-FINAL100 exists, while zero children correctly refuses exit 1
deliverable 2: pdfscore pipe planted-fail: the literal check `pdfscore.py <unit> | stamped_final == true` exits 127 tested, stamped_final is not a command and pdfscore JSON has no stamped_final field (it emits stamped, label, score); pdfscore itself exits 0 even for label no PDF, and <unit> is never resolved in instance_fill
deliverable 3: hq note planted-fail: empty submit note passes test -f exit 0 tested; note path also missing from target_files, same template defect as the asset types
standards: transcript T1 visual V2 V8 structure S1 S2
deps: OPS-INSTANCE-CREATE mints the children, PDF-SEGMENT through PDF-FINAL100 produce the line, TX-AMEND is the only transcript type yet ready_when names no producing instance DONE at a sha for the locked transcript
verdict: change
change: deliverable 1 require the exact expected child type set with PDF-FINAL100 DONE (not CANCELLED or INVALIDATED); children --all-done alone proves neither completeness nor final
change: deliverable 2 replace the pseudo-pipe with a runnable command, e.g. pdfscore JSON parsed for label approved or stamped with score 100, and resolve <unit>, <unit_dir>, <final pdf> and <lead_inbox> in instance_fill
change: composite lifetime: parent must wait in a held or watching state excluded from the 20 minute kill, or be re-claimed per visit; steps sum 10 only if step 4 visits exactly once
change: target_files add the submit note (and state who owns the final PDF path, parent or PDF-FINAL100, not both); note check test -s
change: hadi_verdict false beside output at Hadi's 100: name which child carries Hadi's stamp verdict so the parent cannot close on a stamped-80 final
change: ready_when name the locked-transcript source with sha and its producing instance, and neighbour PDFs as read-only sources at sha or drop them from inputs
