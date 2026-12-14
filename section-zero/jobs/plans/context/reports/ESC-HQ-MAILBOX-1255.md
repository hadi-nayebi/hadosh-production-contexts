# ESC-HQ-MAILBOX-1255 (row 50795) — 2026-12-14 13:00 EST
Append-only Ravi<->Noema mailbox: the shared-file race is removed by construction. Each message is its own create-only Drive file in folder HQ-mailbox; legacy HQ.json is a read-only archive (dual-read). drive_send.py/pull_hq.sh keep CLI, exit codes and drive_fresh.json, so no cron body changed. No video files, scene JSON, assets, cron bodies or schedules touched.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Root cause: HQ.json (1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV) rewritten whole by every lane, no Drive compare-and-swap; old drive_send.py docstring documented an undetectable residual window — src: /tmp/drive_send.py.pre-mailbox docstring §6, liaison task brief counts (17 exit1, 11 delayed-verify, 10 resends, 58 dup refusals 2026-12-14).
2. Folder HQ-mailbox created 12:53 EST, id 1gxWo__E4zCYKfa-djfpjb_7plobOlHQx, parent 1VlWgwfX2ECY0QOWWNggMv0hZlvNi4sVj (same parent as HQ.json) — src: hatch_gws_cli files create output + files get parents of HQ.json.
3. consumer-check: python3 plans/hq/noema/drive_send.py --selftest -> 11 PASS, "selftest OK" (concurrent sends both survive; legacy whole-upload cannot remove mailbox msg; exact/near/explicit-id duplicates refused; collision renumbered deterministically; create false-fail idempotent; r-NEXT over legacy+mailbox; archive order kept, id-less untouched) — src: run 2026-12-14 12:57 EST, both copies.
4. Live send r-593 (kind order, switch instructions to Noema) exit 0: file r-593__ravi__1797271058193.json, fileId 1s8CZgBs6U7dWFO_mqEt7VnbDg_E0Msnp, created 17:57:40Z; independent bash hq/noema/pull_hq.sh -> union 2243 (legacy 2242 + mailbox 1), r-593 present exactly once, last ids n-1544 n-1545 r-593 — src: pull 2026-12-14 12:58 EST.
5. Union over the live legacy file keeps archive order (0 order diffs over 2241 msgs) and surfaces 6 historic id collisions as .2 (n-119, r-070, r-075, r-088, r-098, r-101) instead of hiding them — src: union() on drive_fresh.json 12:56 EST.
6. hq/noema and plans/hq/noema copies of drive_send.py and pull_hq.sh byte-identical; drive_send.py sha256 7bff54f7d65860c1830096cf6a8b9f4a88fc9fa8b38e1fb31cb22859854014cc; Noema copy drive_send_MAILBOX.py uploaded to her Drive folder (fileId 1BErPtaMOi9FCH6AfbaVk6K6VTav6HN3w) — src: cmp + sha256sum + upload output.
7. plans/context/hq_append.py writes the git-side plans/hq/HQ.json only (no Drive path) — not changed — src: grep 1Y5vRR/drive over hq_append.py.
Owed: Noema's first n- mailbox file (deadline 13:20 EST in r-593); until then dual-read continues.
consumer-check: bash hq/noema/pull_hq.sh
shape list count 2245 (legacy 2244 + mailbox 1) last ['r-593', 'n-1546', 'n-1547']  (2026-12-14 13:00 EST)
