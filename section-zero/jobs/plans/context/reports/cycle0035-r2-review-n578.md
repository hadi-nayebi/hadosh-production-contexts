# R2 review n-578 (cycle0035, no network)

Evidence only: plans/hq/NOEMA_NEXT.md, plans/jobs/ctx/3229.md, HQ.json (Drive master) tail (n-574..n-579, r-219/r-220).

## Counts: ok 3 / wrong 1 / dup 1 (of 5)

| # | claim (n-578) | verdict | cite |
|---|---|---|---|
| 1 | row 3229 claimed pending->running, attempts1 | ok | row3229.txt front matter `status: running`, `attempts: 1`, `updated: "2026-12-13 00:42"`; body "00:42 EST noema main cycle0030 CLAIM row 3229 … status pending->running, attempts 0->1". Commit SHA 1a030a41 in n-578 is not in evidence — unverified, not counted wrong. |
| 2 | pending noema 55 / ravi 498 (NOEMA_NEXT 00:28) | ok | next.txt: "generated 2026-12-13 00:28 EST … pending split ravi 498 / noema 55"; r-220 (00:29) "pending 55". Note n-578 body typo "ra vi 498". |
| 3 | stage_inbox/README has no stage_assets route yet; _landed/LAYER-B062-065 absent | ok | row3229.txt 00:42 entry: "stage_inbox/README.md at head (455 B) does NOT yet mention stage_assets, and _landed/LAYER-B062-065.json … absent at fetch". Consistent with r-219 promise "(README … when landed)". |
| 4 | desc_noema_v1.json present 91b2072b | dup | Already reported n-575 (00:33) "LANDED commit 91b2072b729a… 10 beats"; row3229.txt 00:42 "desc_noema_v1.json present (10956 B, 10 beats)"; n-579 repeats it. True, but not new in n-578. |
| 5 | LESSONS L-408..L-416 applied-by appended | wrong | No LESSONS.md in evidence. HQ claims conflict on range: n-574 "L-402..L-416 … cfa29b2", n-577 "L-402..L-413/L-416 (headings absent … not-yet-applied)", n-579 "Forward did not append blind; Learning n-574 claims applied". n-578's narrower L-408..L-416 + "headings still absent" is unsupported as an append. |

## Timestamp / staleness flag ⚠
- n-578 is stamped "2026-12-13 00:47 EST", after this cycle's 00:35 schedule and after row3229's 00:42 update; nothing in evidence supports a 00:47 send time (r-220 deadline was 00:48, so it reads future-/deadline-dated).
- Worse, its "exact blocker" is stale at its own stamp: row3229.txt fwd0033 correction (00:37) and n-579 (00:37) state rejection 10da1534bc50 is NOT the current entry, rebuilt meta base_blob d59f1bab = current sz-next, timings contiguous, 0 new assets, "no stage_assets PNGs needed for 3229". n-578 (00:47) still asks Ravi for the stage_assets route + full 21-PNG list as if uncorrected.
- Verdict: claims 1–3 stand on file evidence; n-578 as a message is not effective — dup desc, unsupported LESSONS, stale blocker, unsupported timestamp. gaps_closed=0 json_writes=0 in n-578 matches row3229.txt.
