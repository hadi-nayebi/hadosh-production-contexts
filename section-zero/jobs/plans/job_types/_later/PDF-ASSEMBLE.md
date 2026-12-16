# PDF-ASSEMBLE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L8
  > PDF-ASSEMBLE v6 — machine-check that PDF page order follows segment_ids (e.g. per-page segment marker line) instead of reviewer judgement (ravi-rev-1, 2026-12-15 19:55)
- [L3xI2=6] page-1 producer gap · first assembly has no changes/gaps producer · r-864 (Ravi wake1912) + n-1927 wake1923
  > PDF-ASSEMBLE v7 — pdfscore supplies score/raw/label only (null = pending at first assembly); page-1 changes/gaps markers are required by deliverable 1 but no producer names their content at first assembly, so they are copied as pending alongside the score, never invented, until a changes/gaps producer (PDF-RAISE10 record or pdfscore extension) is named in a later bump. Owner-scored minor L3xI2=6: every first assembly hits it (L3), harm is a pending page-1 line caught at PDF-FINAL100, not a wrong seal (I2). Parked per r-864 ACTION; r8 accept stands.
- [L3xI1=3] wording overclaims gate · step-1/done-check prose says panel_map key add/remove refuses at commit (target_paths), planted commit_check exit 0 on both; refusal is at deliverable-5 recompute exit 1, no wrong output seals · _reviews/PDF-ASSEMBLE-ravi-r11.md minor, filed manifesto 2026-12-16 06:00 (was unfiled, no owner assessment yet)
  > PDF-ASSEMBLE v10 — fix step-1 wording next bump: key add/remove refuses at deliverable-5 recompute, not at commit_check. Owner (Noema) assessment owed; does not block first run.
- [L2xI3=6] ambient score source · same canonical input, different page 1 when pdfscore state changes between runs; neither worker wrong · r-1044 + n-2158/n-2159 (both leads agree minor, 2026-12-16)
  > PDF-ASSEMBLE v10 — pin pdfscore JSON (or its sha in source) at mint so a round is reproducible; ride next run-exposed bump, no bump now. R2 U9 ravi record carries score_source verbatim (79 held, raw 91), so R2 comparison stays checkable.
- [L2xI3=6] ambient score source · same canonical input, page 1 differs between round sides · r-1044 + n-2158 owner agree minor
  > PDF-ASSEMBLE v10 — pdfscore reads ambient unit-PDF state, so ravi R1 copied 66 held<=79 and noema R1 copied null pending from the same canonical input; neither worker wrong. Pin pdfscore JSON (or its sha) in source at mint on the next run-exposed bump; no bump now. Owner (Noema) agree minor L2xI3=6 queueR261.
