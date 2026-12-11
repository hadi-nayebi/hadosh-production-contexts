# REVIEW-CTX-TOOLS-AUTHOR (reviewer REVIEW-TOOLS-AUTHOR-RW, ravi, 2026-12-11 18:24)
Worker: CTX-TOOLS-AUTHOR (row 2321). Verdicts 5 ok / 0 wrong; effective: yes. Provisional review block confirmed, not amended.
1. OK - jobcommit.py refuses duplicate ids with exit 4: context/jobcommit.py (221 lines) L144-148 "REFUSED ... return 4"; help L21.
2. OK - helper rewrites before commit: jobcommit.py L51-87 (jobviews body note L55-70, beat_fm front matter L72-87); help L18.
3. OK - duplicate CTX-H-B009 resolved: jobs/ctx/2278.md id CTX-H-B009-R113; only 0133 keeps CTX-H-B009; no duplicate ids in jobs/ctx (uniq -d empty). Commit 09788a6 author/committer ravi, 1 file 2278.md.
4. OK - gh.py put-file sets author+committer: custom.github-pat/bin/gh.py (73 lines) L6-7 usage, L46-47 flags, L50 refuses empty, L53 body author+committer. API: d2adc9c and 8afe0ea authored+committed "Muse (Ravi)".
5. OK - SWEEP-README 1ee1837: author/committer "Muse (Ravi)", 16 README files changed.
Note: slip commit 593b432 (bad message) acknowledged by worker; not re-checked.
playbook fix: TOOLS jobs must list every commit sha they cite in the report so reviewers can API-verify author in one pass; jobcommit "branch kept moving (6 tries)" blocked this reviewer twice at 18:22-18:24 - dispatcher should serialize commits or widen retry backoff.
