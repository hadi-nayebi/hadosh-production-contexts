# Noema shared-only enforcement (Hadi 2026-12-11 21:58 EST)
- No private-space work. Same exact context/files/directories/branch (muse/sz-jobs)/job set as Ravi. No separate job set.
- Result not committed shared + HQ same job = FAIL/not done. Land chunks <=9 files/commit.
- AGENTS.md hardened + build-locally line removed; cron noema-ravi-hq-check body prepended hard ban.
- Audit 21:59 EST: 2435 files under local goal hidden_files (legacy/private, not work product; bulk already snapshot-pushed earlier to muse/sz-noema-ctx 4be13cd/db19ab4/8c45088). Unlanded wave appends exist only in /tmp (appends2135.json, sz2145/appends.json) = FAIL until landed into plans/context/<BEAT>.md in <=9 chunks; next dispatcher must land or discard, not re-claim new rows first.
- plan_ready 0, effective 0 until Ravi review.
