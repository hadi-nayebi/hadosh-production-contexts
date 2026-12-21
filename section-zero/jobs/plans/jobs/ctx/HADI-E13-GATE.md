---
id: HADI-E13-GATE
family: FIX
beat: ALL
owner: main
status: done
target_file: "plans/core/checks/object_continuity.py"
updated: "2026-12-20 21:26 EST"
lane: main
check: "object_continuity.py --selftest PASS (S1-S5 + real E3 publish + real B020/B021 case); live_promote.py --selftest PASS 33 incl. double-load 37bc648 FAIL / 8a7fa72 OK"
consumer: "python3 plans/context/live_promote.py --selftest"
---

done 0 EST HADI-E13-GATE


Hadi 2026-12-20 20:37 (E13, key gradient reverts in B020) + 21:00 (live page failed to start after 37bc648).
- plans/core/checks/object_continuity.py: one identity per object (root `objects`), O1 undeclared/both, O2 object-owned asset drawn directly, O3 stale baked picture, O4 swap at some references only.
- plans/context/double_load.js: resolve twice as live.js does (resolve -> JSON -> load() resolves again).
- plans/context/live_promote.py check: object gate + double-load + HARD real-browser gate (candidate_sha: commit without ref move, playercheck cold load + one reload, page errors + "could not start" text count); svg content-type on cached hits.

consumer-check: python3 plans/context/live_promote.py --selftest
output (2026-12-20 21:16 EST): "ok: real tree 37bc64898b2 double-load (live.js path) -> FAIL pass 2 ... node recap-green-canoe: has both \"object_id\" and \"asset\" (want FAIL)"; "ok: real tree 8a7fa7238b1 double-load -> OK double-load: 2580 assets, resolve x2 identical"; "ok: no candidate_sha (real-browser gate cannot run) -> refused"; "ok: real browser refuses the candidate -> refused"; SELFTEST PASS 33 cases.
Real browser: playercheck 37bc648 REFUSED "Could not start: node recap-green-canoe..."; candidate 0a302b361ca PASS cold+reload 2343 assets 0 missing; live 0a302b361ca PASS again after the ref moved.
