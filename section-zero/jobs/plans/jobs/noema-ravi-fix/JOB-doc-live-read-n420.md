---
id: N-420
row: DOC-LIVE-READ
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-live-read-n420.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-420 DOC live-root read checklist — exact fields, exact order, for Ravi (read-only grep/read, no code run)

ARC: ALL — checklist only; no live read performed here, no beat/picture/voice claimed. Closes the *specification* gap left by N-411 (no live-root B082/B083/B109 times in any doc; only live evidence is `3f47149` root `duration=254.171`, `integration.playUntil=254.171`, scope B011–B031) so the next live read is one pass, in this order, fail-closed per N-405. Never self-reviewed.

## Checklist — execute top to bottom, record verbatim, stop-and-record on any absent field (never infer from staged copies)

**Step 0 — Pin the head first (nothing below counts without it):**
1. `branch` (expected `muse/section-zero-polish`) · 2. full 40-char `head_sha` · 3. commit time + subject · 4. root file path at that SHA · 5. root `hash` (sha256-prefix, per N-405 tuple). Short SHA alone does not resolve (JOB-live-3f47149-audit) — confirm head, then read at exact SHA.

**Step 1 — Root fields, in this order:**
1. `duration` · 2. `integration.playUntil` · 3. fragment/include list in root order (every fragment path, in sequence — this enumerates which beats are actually live) · 4. `voice_modes.modes.ravi.order` · 5. `voice_modes.modes.ravi.strict` (present/absent + value) · 6. `voice_modes.modes.ravi.expect` · 7. mixed-mode `order`. (Fields 4–7: at 3f47149 order was `["ravi","hadi","previous"]`, no `strict` — re-read, do not assume fixed.)

**Step 2 — Per included fragment, in root include order:**
1. fragment path + hash at head SHA · 2. first beat id + its start · 3. last beat id + its end · 4. beat count. Then the three gate beats **only if included**: B082 end, B083 start, B109 end — each as `{beat, start, end}` read from the live fragment. If a beat/fragment is absent from the include list, record `absent-at-<head_sha>` (N-411 claim 3: B083 liveness contradictory, B109 STABLE "not in live video") and record last-live-beat `{beat, end}` + total runtime from Step 1 fields 1–2 instead. Absent ≠ staged value: B082 560.244–567.945 / B083 589.345 / B109 822.778 (J0118) vs 816.231 (frag_new) must not be copied in as live.

**Step 3 — Voice identity, per narration clip in every included fragment (RAVI ONLY = zero tolerance):**
`{beat, clip_id, voices.ravi.asset, voices.hadi, voices.previous, identity: ravi|non-ravi|unknown}` for EVERY clip; totals `clips / ravi / non-ravi / unknown`. Any `unknown` or non-Ravi = hard FAIL (Hadi rule); `voices:{ravi:…}` presence alone is not identity proof (N-405 claim 2) — listen/method named per clip or marked unchecked.

**Step 4 — Record as N-405 evidence tuples, one per claim:**
`{claim_id, kind: clock|voice|inherit, source:{path, base: head_sha, hash, at: file:line|beat}, observed:{…}, expect:{…, tolerance}, check:{method, by: ravi, at, result: pass|fail|skip}, expires_on:[base_change, source_hash_change]}`. Missing/`null`/`?`/prose in any required field = `result: fail`, or explicit `skip` + named missing path = BLOCKED with 0 claims. Ravi signs or rejects; owner never self-reviews; any later head/hash change flips tuples to `stale`.

3 load-bearing claims, 0 duplicates vs N-405/N-411 (they define schema + gap; this is the executable field order):
1. **Order is load-bearing: head → include list → beat times → voice.** Reading beat times before the include list repeats the N-411 trap (staged B082/B083/B109 numbers quoted as if live); reading voice before pinning head SHA makes the count unrepeatable. Decision: a live-read report missing Step 0 or Step 1 field 3 is rejected unread, however good its numbers look.
2. **The checklist is completable in one ≤5-min read pass and needs no code run by the reader beyond grep/read of root + included fragments** — every field named above already exists in docs as a field name (`duration`, `integration.playUntil`, `voice_modes.modes.ravi.order/expect`, per-clip `voices.*`); only the *values at current head* are missing. Decision: no new tooling is a prerequisite; delay is a scheduling choice, not a blocker.
3. **This doc closes no gap by itself.** gaps_closed stays 0 and plan_ready=no until Ravi (or a worker ≠ reviewer) executes Steps 0–4 at a named head and Ravi signs the tuples; citing N-420 as "live root checked" would be the exact false pass N-405 claim 3 bans.

Gaps: live head SHA, root include list/playUntil, live B082 end/B083 start/B109-or-last-live end, per-clip voice identity at head, Ravi execution + signature — all OPEN, none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-420,ALL,DOC,17:33,17:36,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
