# SKEL-U03-CAPTION-KEYS producer report (row 19840, 2026-12-13)
STATS: files_queued 4 caption_keys 17/17 new_keys 16 exact_locked 15/17 contains_locked 17/17 missing_cells 17->0/102 validator_new_errors 0 (baseline 1 -> 1, B061 contiguity pre-existing) gaps_closed 17 json_writes 4
CLAIMS: Unit 3 written.caption keys B021-B036 queued to muse/sz-next via stage_writer.py enqueue only, spool 1797192863721-SKEL-U03-CAPTION-KEYS (b021-025 f43c9c1f base cda3b925, b026-030 b39ebf0c base 73640614, b031-035 42d6ca4d base 26b11df2, b036-040 e5306853 base d25ce5fd; bases == staging head b087cd1 rem blobs, spool != base 4/4, landed receipt owed)
- Text: 15/17 caption == locked plans/context/units/unit-03/TRANSCRIPT_LOCKED.md verbatim; hinge beats B021 (pre-existing SKEL-U02 key) and B036 (new) full-beat captions containing the locked unit line verbatim so caption covers whole spoken beat
- REF-U03 recount: missing_cells 17->0/102, cells ok78/mismatch7/missing17 -> ok95/mismatch7/missing0, rows ok11/missing0/mismatch6, consolidation_check 0 defects, plan_ready no
- Validator: tools/validate_scene.py joined root work/19840/val_before.txt 1 error/59 warnings = val_after.txt 1 error/59 warnings, sorted identical, 0 new
- Caption keys only; audio compartment row 18859 untouched
- Open: staging landed receipt, different-worker review, Hadi clone takes B027/B029/B033/B035/B035.1/B036, B036 s1 caption-CPS hold fix
