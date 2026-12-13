# SKEL-U01-CAPTION-KEYS report — row 18348, 2026-12-13 14:13 EST

## STATS
- Caption keys 9/9: written.caption added B001-B005 (b001-005.json) + B006-B009 (b006-010.json), diff exactly 9 added lines.
- Caption == locked wording exact 8/8 B001-B008; B009 caption = full beat narration, locked Unit-1 s1 exact prefix (s2-s3 Unit 2 same beat).
- REF-U01 missing_cells 9->0/54; cells ok52/mismatch2/missing0; rows ok8/missing0/mismatch1 (B007); unchecked 0/54; consolidation_check 0 defects.
- Validator 2 errors before = 2 after (B061 contiguity + skel-cap-b075.1 PNG pre-existing), sorted identical, 0 new, 172 beats.
- ASR exact 9/9 unchanged (groundtruth/captions.json; no audio changed).
- Enqueue 1797189116422-SKEL-U01-CAPTION-KEYS: 2 files based 2, spool blob 7f764105e54aae8c0d2249eb39b4b73e571e9b2a != base ea1697b81cf9a130b6426c1a1bb76a933ced1d93 and e592adcc3860782b8c86de43169535d68595c214 != base 19b24486b93fe363e80405381a0b7b5792384b8e. gaps_closed=9 json_writes=2 queued plan_ready=no.
- B007 clone not landed; re-owned 2026-12-13 to pending row 7186 UPDF-APPLY-U01-10.

## CLAIMS
- Staging fragments queued (landed receipt owed) hold caption keys matching locked Unit 1 wording; SKEL-U02 row 18388 must preserve B009 full-beat caption / rebuild on queued b006-010.
- No live edit, no GitHub call; stage_writer.py enqueue only, --root work/18348/wt --base-from work/18348/pristine.
