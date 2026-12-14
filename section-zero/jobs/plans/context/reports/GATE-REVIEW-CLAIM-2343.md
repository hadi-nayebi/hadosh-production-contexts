# GATE-REVIEW-CLAIM-2343 — claim-review refuses unknown reviewers
STATS: files changed 1 (plans/context/lane_queue.py) + row + this report. Planted bad refused exit2; good passes; suite PASS.
CLAIMS:
- Before fix, `claim-review --help` claimed row 3639 live 2026-12-14 01:14 EST (any string accepted); claim released same run.
- Fix: who must be in LANES + dashboard + noema-<sublane>, else exit2 claiming 0.
- Planted: --help exit2 'unknown reviewer'; reviews --dry-run exit0; CLAIMREVIEW-BADWHO PASS in --test-review-claim (full suite PASS).
