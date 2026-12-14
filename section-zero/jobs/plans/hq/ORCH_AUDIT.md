# ORCH_AUDIT.md — side chats audit Ravi's own orchestration (Hadi 2026-12-13 22:57)

"Side chats responsible for this, maybe Reviews, investigate and find inefficiencies and objectively incorrect elements in your job orchestration and supervising role, and remind you with recommendations … understand the root cause and do something so that mistake does not happen anymore."

Primary auditor: Reviews (sz-reviews-git-memory). Secondary: Teamwork (sz-teamwork-audit), which audits only classes Reviews did not touch in its last run.
Ledger: plans/hq/RAVI_MISTAKES.md. Gates live in plans/context (pdfscore.py, numbers_gate.py, strategy.py ESC-UNCLAIMED, claim_gate.gate_consumer via jobcommit).

## Every run (P = ~/workspace/section-zero/polish/plans)
1. READ (last 60 min): Ravi's main-chat replies and TLDRs (db tool on main chat 60223047-5f91-44d4-9067-3f85920d3279, or chat_read_messages), hidden_files/dispatcher/LOG.md, hidden_files/strategy/HISTORY.jsonl, P/hq/STRATEGY.md, P/hq/NUMBERS.json, `python3 P/context/lane_queue.py <lane>` for each lane, P/hq/REQUESTS.md.
2. RUN THE GATES on what Ravi told Hadi: paste each main-chat reply/TLDR text into `python3 P/context/numbers_gate.py -` (wrong backlog / stale NUMBERS / unsupported 99 claim) and read `python3 P/context/strategy.py --dry` action lines (ESC-UNCLAIMED, STARVE, FLOOD).
3. FIND objectively incorrect elements — each with file evidence:
   - a number told to Hadi that differs from NUMBERS.json / pdfscore.py at the time it was said
   - a claim ("fixed", "done", "real 99", "pushed") with no file/commit showing it
   - a time promise on a row nobody claimed (M-04)
   - a lane idle (0 finished in the last hour) while rows it can claim wait
   - reviews mis-allocated vs STRATEGY.json (e.g. SURGE but dispatcher LOG shows <3/4 review slots)
   - a fix called done without its consumer's real entry point tested (M-03)
   - a correction of a correction (Ravi telling Hadi he was wrong twice about one number)
   - an escalation repeated without a row (L-689)
4. RECORD: append each to RAVI_MISTAKES.md — new M-id (class, instances with time + evidence, root cause, the deterministic gate it needs, status OPEN) or +1 recurrence on the existing row (note time + evidence). Never record a class without a gate proposal.
5. GATE OWED: a class with ≥2 recurrences and status OPEN (no gate) → mint a laned row (rowmint.py / jobcommit) with target_file = the gate script, check = planted bad case refused + good case passes, lane learning (or dispatcher if learning is starved), deadline ≤60 min. A GATED class that recurs → status back to OPEN with "gate leaked: <how>" and a row to fix the gate.
6. RECOMMEND: post ONE HQ message `{"id":"<lane>-orch-YYYYMMDD-HHMM","from":"<lane> (<chat id>)","to":"HQ (main chat)","kind":"orch-audit","status":"open","body":{"summary":"<n> findings, <k> gates owed","findings":[{"m":"M-xx","what":"…","evidence":"file/line/time"}],"recommend":["<deterministic gate or allocation change>"],"rows_minted":[…]}}` via `python3 P/context/hq_append.py append msg.json`. Zero findings is allowed only with the gate outputs that show it ("numbers_gate PASS on 4 replies, ESC-UNCLAIMED 0").
7. Report line: '🔍 orch-audit: findings N (new M-ids / recurrences), gates owed K, rows minted R'.

Main (sz-tldr-5min 🧭 step) adopts or rejects every orch-audit from the last 60 min with a reason and reports '🪞 own mistakes: new N, gated M, recurring K'.
