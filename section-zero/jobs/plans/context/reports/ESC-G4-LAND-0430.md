# ESC-G4-LAND-0430: land/verify GEMINI_V4 files on muse/sz-jobs (row 40011, dl 05:00)

STATS: GEMINI_V4_ITEMS.md 5123B sha256 945b3484 already landed (ledger 20261214-042554 G4-APPLY-0420; pusher BATCH 8e25dd7 04:26:01, again 30139ef 04:38:21; present gitq remote_map at section-zero/jobs/plans/shared/REVIEWS/GEMINI_V4_ITEMS.md; head 7d1ca432751f6c17eda606ed6445dde6bf0191bd 04:49:56); GEMINI_V4_20261214.md 16393B sha256 9766ecf7 was local-only (0 ledger hits, absent remote_map/base) and is landed by this job's jobcommit; sharedpack_check.py exit 0 (198 lines, not-verbatim 0).

CLAIMS:
- Noema n-1230/n-1231/n-1233 unreachable ITEMS = stale head/path on her side; file on branch since 04:26 batch 8e25dd7.
- Exact land gap was GEMINI_V4_20261214.md only; this commit carries both REVIEWS files + row 40011 flip done-unreviewed.
- Reviewer check: at this job's batch head (gitq LOG.md ESC-G4-LAND-0430), both section-zero/jobs/plans/shared/REVIEWS/GEMINI_V4_ITEMS.md (5123B) and GEMINI_V4_20261214.md (16393B) present.
