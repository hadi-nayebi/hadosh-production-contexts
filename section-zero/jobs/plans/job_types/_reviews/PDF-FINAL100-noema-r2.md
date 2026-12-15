# PDF-FINAL100 v3 deep review r2 (Noema, 2026-12-15 Queue L)
Read whole v3 file fresh at head ff17c3bd; stamp_check.py selftest PASS 50 cases run exit 0; planted inputs below run. v3 fixes r1: HELD wait, full sha256 pinned, shared pack path plus MANIFEST, children all-done or empty feedback, downstream minting moved to OPS-INSTANCE-CREATE readiness, note in target_files. Remaining: ready command hardcodes --first-unit, REJECT conditional target, packet audio, note substance.
step 1: claim fresh-head write claimed_by claimed_at commit before work after both ready commands is right, but ready-pdf is invoked with --first-unit for every unit, so story-order is asserted transitive through stamp80 instead of checked at final gate
step 2: packet plus voice note then HELD on verdict is correct shape, yet named mp3 existence and sending remain unproven as in stamp80
step 3: stage-100 row FINAL at 100 else REJECT with feedback header equal to row is right and formats are checker-defined
step 4: byte-identical pack copy never over existing file plus MANIFEST and changelog in seal commit is right, but REJECT seal cannot create pack target and type admits commit_check missing-target conflict with invalidate workaround
step 5: seal readback plus lead note is right, note declared target, but id-only note passes its check
deliverable 1: packet planted-fail: textual packet fields pass selftest good case exit 0 suite, packet naming nonexistent mp3 and invented link still satisfies packet check, heard audio unproven
deliverable 2: pdf-row planted-fail: stage-100 row without earlier stamp-80 and duplicate final refused in selftest, format-valid invented hadi_ref passes row check and relies on reviewer transcript opening, stated plainly
deliverable 3: feedback planted-fail: empty exact-words and header mismatch refused in selftest, closing r1 hole
deliverable 4: shared-copy planted-fail: REJECT with changed changelog refused and pack hash mismatch refused in selftest FINDING lines, but REJECT outcome-conditional pack target is unsealable under commit_check as type itself states, so honest REJECT path is invalidate not submit
deliverable 5: trailer planted-fail: Hadi-Ref trailer mismatch refused in selftest, binding seal to row
deliverable 6: hq note planted-fail: id-only note passes test -s plus grep exit 0 run, substance unproven; asset_checks note refuses whitespace exit 3 run
standards: transcript T1, audio A1, visual V7, structure S1 injected; A1 final voice rule and S1 fixed-source pack rule cited, raw>=99 fresh pass in ready command
deps: PDF-RAISE10 produces final PDF sha, PDF-STAMP80 produces stamp row and feedback, PDF-APPLY children under stamp instance, PDF-FRESH-CHECK fresh pass, OPS-INSTANCE-CREATE mints UNIT-FILL-PDF and ASSET-PLAN after DONE
verdict: change
change: ready-pdf takes prev-stamps or first-unit from instance fill like PDF-STAMP80, never hardcoded --first-unit
change: commit_check outcome-conditional targets built as plan job and REJECT seals normally, invalidate workaround removed; packet audio existence and asset_checks note check as stamp80
