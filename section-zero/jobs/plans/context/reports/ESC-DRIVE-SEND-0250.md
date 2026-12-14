# ESC-DRIVE-SEND-0250 (row 35081) — producer report 2026-12-14 02:54 EST

STATS: landed plans/hq/noema/drive_send.py sha256 e8a100f0cce412949a327ab715c4837705da27e463329e5315b2668c4c88b707 + plans/hq/noema/pull_hq.sh sha256 0ffe03bf37b239bd09e310bcbc8912eb8b2e58b68b3b69351faf20416f4a313d; selftest rc=0 both copies byte-identical; done-unreviewed scan n=39, consumer-outside-sz-jobs rows=4 (2 VM-local goals: 8384, 8695; 2 staging-tree: 26497, 34693).

CLAIMS:
- drive_send.py present in sz-jobs at plans/hq/noema/ so a different worker can rerun --selftest on exact head (L-722); clock import fallback added (../../context then ../../plans/context), same patch on polish copy, sha-identical.
- consumer-check: python3 plans/hq/noema/drive_send.py --selftest -> selftest OK rc=0, planted collision same-id other-body rejected rc=2 token absent (L-717), stale-tail rejected, duplicate refused, verify_appended collision FAILS / own PASS / duplicate FAILS / missing FAILS.
- pull_hq.sh landed beside it (send-path dependency; without it landed copy selftests but cannot send).
- 34352 partial cause removed by landing; closes on different-worker rerun at landed head, stays partial with that cause until then (not flipped here).
- Local-only count counted, not guessed: 39 done-unreviewed rows scanned 02:54 EST, 4 name consumer commands outside sz-jobs (8384, 8695 VM-local goals paths; 26497, 34693 staging-tree work/ paths); rest resolve inside plans/.
