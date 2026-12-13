# SKEL-U02-CAPTION-KEYS producer report (row 18388, 2026-12-13)
STATS: files_queued 4 caption_keys 13/13 exact_locked 11/13 contains_locked 13/13 missing_cells 13->0 validator_new_errors 0 (baseline 1 -> 1, B061 contiguity pre-existing) gaps_closed 13 json_writes 1
CLAIMS: Unit 2 written.caption keys B009-B021 queued to muse/sz-next via stage_writer.py enqueue only, spool 1797189384411-SKEL-U02-CAPTION-KEYS (b006-010 84a8778e base e592adcc queued SKEL-U01 copy, b011-015 dba35b1d base baf846a6, b016-020 8102c0e3 base afecc936, b021-025 cda3b925 base 61132e69; staging head 0f23fa4, bases == staging rem/queued copy)
- Text: 11/13 caption == locked plans/context/units/unit-02/TRANSCRIPT_v1.md verbatim (incl B019 "by one property"); hinge beats B009/B021 full-beat captions containing the locked unit line verbatim so caption covers whole spoken beat (B009 from SKEL-U01 row 18348 queued copy)
- REF-U02 recount: missing_cells 13->0/104, missing_rows 9->0, ok 0->9, mismatch_rows 4, plan_ready no
- Validator: tools/validate_scene.py joined film work/18388/val_before.txt 1 error/60 warnings = val_after.txt 1 error/60 warnings, 0 new
- Mismatches dated 2026-12-13: B010 Hadi-variant ASR and/in re-owned ravi clone re-take owed; B015 narration/caption/Ravi take fixed (row 8954), clone row 8988 pending; B019 narration/caption/Ravi take fixed head re-verified (row 10092), clone re-owned ravi; B020 Hadi-variant ASR possessive re-owned ravi
- Open: ear/phone check before live; different-worker review; clone/ASR re-takes above
