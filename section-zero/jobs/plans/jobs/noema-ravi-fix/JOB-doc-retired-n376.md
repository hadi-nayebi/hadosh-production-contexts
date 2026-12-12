---
id: N-376
row: DOC-RETIRED-B001-B111
beat: B001-B111
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:28 EST"
attempts: 1
report: JOB-doc-retired-n376.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:26"
end: "17:28"
branch: muse/sz-jobs
---

# N-376 DOC retired/cut beat inventory B001–B111 (read-only grep/read, no code run)

Scope/method: grep `retired|phantom|cut B0|cut B1` over JOB-ctx-w-b*.md + JOB-ctx-code-b*.md in ravi-fix (context docs cited therein: `jobs/B087-107.md`, `plans/context/*`, final_script.json, `B066-070.md`). Inventory only; no beat revived, no JSON writes.

3 load-bearing claims, 0 duplicates:

1. **Retired/cut set = 7 ids, all in B090–B104; never reuse, author no JSON/nodes/audio for them.**
   | Beat | Status / successor | Source in JOB docs |
   |---|---|---|
   | B090 | retired; tokens split → B094e | JOB-ctx-code-b090-n350.md:25 citing `jobs/B087-107.md` §0.6; JOB-ctx-w-b090-n287.md:25 (HQ order hq-20261211-1251) |
   | B091 | retired → ness highway b094e–h | JOB-ctx-code-b091-n351.md:25 / JOB-ctx-w-b091-n288.md:25 citing `B087-107.md:53` §0.6 |
   | B098 | retired; chapter step gone, book one line at B099 | JOB-ctx-code-b098-n358.md:25 citing `B087-107.md:15,53`; JOB-ctx-w-b098-n295.md:23 (HQ order) |
   | B100 | cut (Hadi 00:33 "Yes to all five"); 12,288 → B092b | JOB-ctx-w-b100-n297.md:25 citing `B087-107.md:16,53,66`; JOB-ctx-code-b100-n360.md:27 |
   | B101 | cut, same ARC-LOCK; B102 kept | JOB-ctx-w-b101-n298.md:23 (ARC-LOCK in `plans/context/B099.md`, `B102.md:21`) |
   | B103 | cut, same ARC-LOCK; JSON jumps B102→B105 | JOB-ctx-code-b103-n363.md:25; JOB-ctx-w-b103-n300.md:41 |
   | B104 | cut/retired, same ARC-LOCK | JOB-ctx-w-b104-n301.md:18,24 |
   Canonical list, repeated identically: `B087-107.md` §0.6 retired B090, B091, B098, B100, B101, B103, B104 (JOB-ctx-w-b092-n289.md:24, JOB-ctx-code-b096-n356.md:27). Decision: rows for these 7 = skip-retired; audits belong on successors (B094e, b094e–h, B099, B092b/B102), not on the retired ids.

2. **B069/B070 are a different class: zero-length phantom ids, not in the §0.6 retired list — keep ids, allocate 0s.** final_script jumps B068 (start 473.16, dur 6.13) → B071 (start 479.29), 473.16+6.13=479.29, grep B069|B070 = 0 hits, no `plans/context/B069.md`/`B070.md` (JOB-ctx-w-b069-n266.md claim 1; JOB-ctx-w-b070-n267.md claim 1). `B066-070.md:93`: stretch b066-072 = B066/B067/B068/B071/B072, "B069 and B070 keep their zero-length ids, so the ids stay stable" (JOB-ctx-code-b069-n329.md:29). Decision: do not renumber/delete (shifts neighbours), do not assign duration/pulses/camera, and do not import computer beat 69/70 / voice69/70.wav (language-space, different clock — N-266 claim 3, N-267 claim 3). Closure-vs-restore ruling is Ravi/Hadi's; until then plan_ready=no for both.

3. **No other retired/cut beat in B001–B111 is sourced in the JOB docs, and stale collections are the resurrection risk.** Grep hits outside claims 1–2 are explicit NOT-retired guards: B092, B093, B094, B095–B097, B099, B105–B107 kept (JOB-ctx-w-b092-n289.md:24, b093-n290.md:25, b094-n291.md:24, b096-n293.md:25, b097-n294.md:24, b099-n296.md:25, b105-n302.md:22, b106-n303.md:18) — do not close them as retired. But stale boundaries would resurrect cut beats if built literally: B092.md `collection: b091-095` (JOB-ctx-code-b092-n352.md:27), B096.md `collection: b096-100` vs intended b095-097a (JOB-ctx-code-b096-n356.md:27), B099 stretch `b095-099` + "chapters into a book" note vs B098 retired (JOB-ctx-code-b099-n359.md:24), and split_config's promised fragment `_readme` retired listing absent in b102-107.json (JOB-ctx-code-b100-n360.md:27). Decision: PLAN/CODE must target §0.7 stretches, fix collection fields, and add the retired list to fragment _readmes before trusting boundaries.

Gaps: root-timeline removal of retired beats unverified (noted N-351/N-358), B069/B070 closure ruling open, fragment _readme audit trail missing, plan_ready=no (inventory, not a beat plan), json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-376,B001-B111,DOC,17:26,17:28,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
