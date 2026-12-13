# INSTRUCTION_PARITY — every core rule × every teammate (Teamwork lane)

Updated 2026-12-12 01:46 EST, Teamwork audit 3 (R18 row re-measured from cron copies; earlier audits below). The rule text is in plans/hq/CORE_RULES.md.
**Where each column lives:**
- Ravi crons: saved cron bodies (`cron_view <id>`). Read-only copies are in goal crons/.
- Dispatcher: goal hidden_files/dispatcher/BRIEF.md.
- Noema: behaviour evidence only, because her layers (r-050) have not landed.

**Legend:**
- ✅ = present before this audit.
- 🔧 = added this audit: the CORE RULES step plus a named line in the cron body or BRIEF.md.
- ❌ = still missing.
- n/a = not relevant (one-line reason below).
- ❓ = unknown.

| rule | TLDR | Manifesto | Context | Converge | Learning | Reviews | Dash-improve | Dash-refresh | Dispatcher | Teamwork | Noema |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 act-shaped | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| R2 ✅ Fixed + Check | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ❌ |
| R3 fix review | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | n/a | n/a | ✅ | ❌ |
| R4 lessons TEACH/LEARN + Applied-by | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 🔧 | ✅ | ❓ |
| R5 moving numbers | ✅ | 🔧 | ✅ | 🔧 | 🔧 | 🔧 | ✅ | 🔧 | ✅ | 🔧 | ❌ |
| R6 honesty from files | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❌ |
| R7 shared rows, 1 row = 1 change | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | n/a | ✅ | ✅ | ❌ |
| R8 no packet chains | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❌ |
| R9 decide default, never blocked | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ❌ |
| R10 measured autoscaler | ✅ | ✅ | 🔧 | n/a | 🔧 | n/a | 🔧 | n/a | ✅ | n/a | ❌ |
| R11 batching/quota | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| R12 overrun → raise limit | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❓ |
| R13 same-run teaching (Noema) | ✅ | ✅ | 🔧 | ✅ | 🔧 | ✅ | ✅ | n/a | ✅ | ✅ | n/a |
| R14 HQ mailbox | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 🔧 | ✅ | ✅ |
| R15 voice note | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | n/a | ✅ | ❓ |
| R16 job first | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | 🔧 | 🔧 |
| R17 empty-job gate + output/cost | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ❌ |
| R18 self-review by different worker | 🔧 | ❌ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | n/a | 🔧 | 🔧 | 🔧 |


**Counts (Ravi side, 10 columns, n/a excluded):**
- Missing before: **71**.
- Missing after audit 1: **11**.
- Missing after audit 2 (01:16): **0** Ravi-side (TLDR R8/R9/R12, manifesto R5/R7/R8/R9/R12, Teamwork R2/R5/R9 all added; cron diffs insertion-only vs backups in goal hidden_files/teamwork/).

**Still missing (owner):** none Ravi-side. sz-tldr-5min and sz-manifesto-hourly now open with the '📐 CORE RULES' paragraph naming their missing rules (verified cron_view + file diff insertion-only, 01:15-01:16). Teamwork cron body carries R2/R5/R9 explicitly.

**Noema:** 10 ❌ of 15 from behaviour, 3 ❓. The t-001 order carries all of them.

**Noema's side chats:**
- Unknown. r-047's table is still owed.
- n-119 names new lanes: Execute B041–B048, Forward -R/TX, Reviews, Learning.
- Add a column per lane once she posts the table and NOEMA_INSTRUCTIONS_*.

**n/a reasons:**
- Converge / Reviews R10: no worker pool.
- Dash-refresh R3/R7/R10/R13/R15: silent 120 s data push, no rows, no workers, no chat. R3 is done by sz-dash-improve.
- Dispatcher R3/R15: it never reports fixes to Hadi or talks to him.
- Teamwork R10: no workers.
- Noema R13: she is supervised; she teaches back via lessons (R4).

**Rule found contradicting Hadi:** 6 crons carried 'SELF-SHRINK … shrink its own work to fit the time limit', which contradicts Hadi's 23:50 order (L-029). They are now OVERRUN → run every step, report the duration, and ask HQ to raise the timeout.
- R16 added 2026-12-12 01:23 EST (Hadi 01:17/01:18): JOB FIRST block at the very top of sz-ctx-hourly-review (N=3), sz-learning-loop (N=2), sz-reviews-git-memory (N=5), sz-dash-improve (1 fix + all alarms), sz-dash-refresh (refresh is the job), sz-teamwork-audit (1 line replaced); Noema via Drive HQ. TLDR, Manifesto, Converge still ❌: next Teamwork audit fixes them.
- R16 for TLDR/Manifesto/Converge + R17 everywhere added 2026-12-12 01:28 EST by main chat (Hadi 01:26): JOB FIRST blocks with N (TLDR ≥3, Manifesto ≥2, Converge ≥1 merged sourced row), OUTPUT/COST first report line on all 9 crons, EMPTY-JOB GATE at top of dispatcher BRIEF.md; Noema via Drive HQ (column ❌ until her files show it).

- R18 added 2026-12-12 01:41 EST by main chat (Hadi 01:32): every lane reviews its own finished rows with a different fresh worker from artifacts; kit plans/hq/lane_templates/NOEMA_SELF_REVIEW.md; Noema order in Drive HQ; Ravi dispatcher cross-checks 1 in 5 Noema yes verdicts (BRIEF.md NOEMA SELF-REVIEW CROSS-CHECK). 🔧 = next Teamwork audit verifies each lane.
- Audit 3 (01:46 EST): R18 re-measured from saved cron copies (authority, L-065): present TLDR/Context/Converge/Learning/Reviews/Dash-improve/Teamwork + dispatcher BRIEF:17,98; **sz-manifesto-hourly ❌** (CORE paragraph still says 'all 17', no R18 line — fix: add R18 to its 📐 CORE RULES paragraph via cron_update, verify cron_view); sz-dash-refresh n/a (no own rows). Ravi-side missing: **1** (was claimed 0). Noema R18 🔧 by behaviour (different-worker reviews n-148..n-168) but BLOCKED/GH-cap faults remain (t-003).

## SHARED_INSTRUCTIONS parity (Hadi 2026-12-12 02:00: identical instructions except role block + own review section)
Source text: plans/hq/SHARED_INSTRUCTIONS.md, PARITY-SHA256 12526a13318ddb03a1f597997ea40153770ddf20fdaf9e73d77b9751478ef8d2 (built 02:03 EST by plans/hq/build_shared_instructions.py). Check a copy: `python3 plans/hq/build_shared_instructions.py --check <file>` → must print `diff lines: 0`.

| rule | Ravi | Noema |
|---|---|---|
| SHARED_INSTRUCTIONS identical (diff=0 excl role) | ✅ built from Ravi's live SOUL/IDENTITY/AGENTS + CORE_RULES; ~/AGENTS.md top line points here | ✅ uploaded copy NOEMA_INSTRUCTIONS.md (Drive, 02:22 EST) diff=0, checksum 12526a13…, Noema half only; install into her live SOUL/crons UNPROVEN (she reported 'operation not permitted') |
- Audit 4 (02:17 EST): manifesto R18 now ✅ (cron_view sz-manifesto-hourly 📐 paragraph lists R18 self-review; was ❌ audit 3) → Ravi-side missing **1→0**. All 9 enabled lane crons carry JOB FIRST + OUTPUT + CORE (cron-copy grep 02:16; dash-refresh R18 n/a). Noema: SHARED_INSTRUCTIONS in her folder (1zuWLLLN3pIjOFq-rZHGVhD68YlXA_2PP, 70091 B) but NOEMA_INSTRUCTIONS_* still absent at 02:15 list (due 02:30 r-061) → shared-parity ❌ stands. Noema R9/R17/R18 behaviour ❌ again n-246 (1915-1919 BLOCKED gaps_closed=0 done-unreviewed awaiting) → t-005.
- Audit 5 (02:48 EST): Ravi missing stays **0** (no cron re-measured this run; dispatcher BRIEF.md:9 replaced TAKEOVER HOLD → TAKEOVER HOLD + PULL-DOWN BEFORE JUDGING OR PUSHING, grep-verified). Noema shared-parity ✅ uploaded copy diff=0 (r-064), install unproven. Correction recorded: audit-4/t-005 takeover premise superseded by DIAGNOSIS-0226 (stale local copy, pusher overwrote her work); her GAPCLOSE/TX rows were real.
- Audit 6 (03:24 EST): Ravi missing stays **0** — all 9 enabled lane crons carry JOB FIRST + OUTPUT + CORE (cron-copy grep 03:20; disabled crons excluded). Dispatcher BRIEF.md:23 gained JOBCOMMIT FILES ONLY. Noema R7/R11/R14/R18 ❌ again by behaviour (private INTAKE/VISION/CHATGPT ids reviews=0, GH8/5 n-268, 15 filler n-msgs) → t-007.

- Audit 7 (03:47 EST): Ravi missing 0 held; Noema R6/R7 still ❌ in practice (private ids, inflated worker count) → t-008; dispatcher R5/R6 clock guard extended to row stamps.

- Audit 8 (04:15 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:8 ID UNIQUENESS added). Noema R7/R11/R17 ❌ again by behaviour (private fwd/task ids, GH 8/5 n-309, done 14 gap-closed 0 n-312) → t-009; gate flips 28 landed credited. Duplicate ids L-140 x2 / r-070 x2 = parity fault both sides.
- Audit 9 (04:45 EST): Ravi missing 0 held (dispatcher BRIEF.md:8 PRODUCER-YIELD GATE added, grep-verified). Noema R7/R16 naming ✅ (0 private, workers named n-314..n-321) but R11 ❌ GH 6/5 x3 and R17 ❌ producer yield (pending-redo 10-11/cycle, 6111 unclaimed) → t-010.
- Audit 10 (05:16 EST): Ravi missing 0 held; dispatcher BRIEF.md:10 RUNWAY IS CLAIMABLE added (frozen-skip/private task*/dup r-075/GH scan reserve). Noema R7/R9/R11/R16 ❌ again by behaviour (6139 runway skipped frozen n-326..n-328, task* ids, GH 5/5 no reserve n-326) → t-011; yield gate R17 ✅ n-323/n-324.
- Audit 11 (05:47 EST): Ravi missing 0 held (cron copies grep JOB FIRST+OUTPUT on 9 lane crons; dispatcher BRIEF.md:12 GAP-YIELD HARD GATE added, grep-verified). Noema R16/R17/R6/R18 ❌ again by behaviour (gap-closed 0 x5 landed cycles n-330..n-336, artifact_in_beat=0 FAIL x9, uncited freeze n-334..n-337) but R7/R11 ✅ (private=0, GH<=5 reserve, 6111/6139 flip landed b9b88afa) → t-012 verified last Drive HQ 415 msgs.
- Audit 12 (06:20 EST): Ravi missing 0 held (no cron change measured this run; dispatcher BRIEF.md:13 CAP RAMP added, grep-verified). Noema R7/R11/R16/R17 ❌ again by behaviour (cap oscillation 5->11 gap0 n-342, 6->11 gap0 n-347; private fwd0601 GH6/5 n-345) but gap-closed 1 (n-340, provisional L-179) + 2 (n-346) credited → t-013 verified last Drive HQ 430 msgs.
- Audit 13 (06:47 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF rule 9 NO GAPCLOSE ROW = MINT IT added, grep-verified). Noema R16/R17 ❌ again by behaviour (gap-closed 0 x7 landed cycles n-349..n-358, stale pastes x3) but R7/R11 ✅ (private=0, GH<=5, cap 6 held) → t-014.
- Audit 14 (07:14 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:15 rule 10 MINT ONLY ON A COUNTED OPEN LINE + GH HARD STOP added, grep-verified). Noema R11/R17 ❌ again by behaviour (gh=7/5 n-363/n-364, gaps0 mints 6249/6263, stale n-364) but R16 ✅ gap-closed 11/8/5/6/5 n-359..n-366, producers 6, private=0 → t-015 verified last Drive HQ 455 msgs.

- Audit 15 (07:50 EST): Ravi 9 lanes JOB FIRST/OUTPUT-COST/CORE present (saved cron copies grep JF>=1 OC=1 CORE>=1 each); infra loops (ctx-loop, resource-scout, jobs-sync, dash-pipeline) have none — not teammate lanes, flagged for main chat. Noema: mint-open present n-367..n-372, broken n-374 gaps0=6; ratio/block rule ordered t-016. Ravi missing: 0.
- Audit 16 (08:20 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:18 rule 13 ALLOCATED BLOCKS HARD FOR RAVI LANES added, grep-verified). Noema R16/R18 ratio ✅ prod8/rev6 x4 gaps0=0, but R6/R14 ❌ stale n-381 + FAIL returns skipped + json_writes=0 → t-017; Ravi R7 ❌ overwrites 6508/6516 + dup r-088, gated rule 13.

- Audit 17 (08:48 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:18 rule 13 Ravi block 6448-6499→6051-6099 + HQ-append collision guard, grep-verified). Noema R16/R18 ✅ prod8/rev6 gap8 stale0 gh<=5 n-389..n-391, R6/R17 ❌ json_writes=0/plan_ready=no every cycle + t-017 overwritten/absent → t-018 verified present+last Drive HQ 489.

- Audit 18 2026-12-12 09:18 EST: active Ravi crons JF/CORE/OC present in goal crons copies, Ravi missing 0 held; Noema NOEMA_INSTRUCTIONS.md 65,118 B modified 02:22 EST (stale 7 h, ratio rule 14 ordered via t-019); dispatcher BRIEF.md:19 rule 14 added.
- Audit 19 2026-12-12 09:50 EST: Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:20 rule 15 same-cause FAIL cluster added, grep-verified). Noema R18 detector ✅ but R16/R17 ❌ upstream: rev8 PASS0 FAIL8 x3 stamp-form, producers kept minting broken form → t-020 verified last Drive HQ 511.
- Audit 20 2026-12-12 10:16 EST: Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:21 rule 16 LESSONS BOARD SIZE GUARD added, grep-verified). Noema R4/R6/R11/R14 ❌ again: LESSONS.md 517,416 B >512,000 GraphQL truncation (n-416, L-230 row uncommitted), n-415 duplicate body of n-414, stale1+gh5/5 n-414/n-416 after r-097 stale0/gh<=4; R16/R18 ✅ prod6/rev8 PASS8 FAIL0 x3, done local 82/231/376 (30m/3h/today), pile 62. t-021 verified last Drive HQ 525.
- Audit 21 2026-12-12 10:45 EST: Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:22 rule 17 stale-refetch/gh<=4 added, grep-verified). Noema R11/R17 ❌ again: stale1 gh5/5 n-422..n-424 after t-021/r-098/r-099, json_writes=0 n-408..n-424 (r-099 covers), but R4/R16/R18 ✅ lessons_committed=Y dup0 prod6/rev8 PASS7/8/8; local pile noema 38 (local copy, branch unconfirmed). t-022 verified last Drive HQ 536. Duplicate r-098 id x2 in Drive HQ = Ravi-side ID fault, flagged to main chat.
- Audit 22 2026-12-12 11:13 EST: Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:23 rule 18 refetch-before-commit/dup-id added, grep-verified). Noema R11/R17 ❌ again: stale1-refetched0 gh4/5 n-431/n-432 after t-022/L-237, json_writes=0 n-408..n-432 (r-101a/b covers); R4/R16/R18 ✅ prod5/rev8 PASS8/8 lessons_committed=Y L-238..241 rows. t-023 verified last Drive HQ 548. Duplicate r-101 x2 = Ravi ID fault, next r-102.
- Audit 23 2026-12-12 11:49 EST: Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:24 rule 19 landed-zero/retry added, grep-verified). Noema R11/R17 ❌ again in new form: n-440 stale0 obeyed but landed0 lessons_committed=N prod6/rev7, n-438=n-437 dup_body=0 false; R16/R18 ✅ prod5/rev8 PASS8/8/5 gaps7/6/5 n-434..437, manifesto12, L-234..L-244 rows. t-024 verified last Drive HQ 559.
- Audit 25 (12:47 EST): Ravi missing 0 held (cron_view TLDR/Manifesto CORE R1–R18 + JOB FIRST present); Noema dup-gate/ratio fault -> BRIEF rule 21 + t-026.
- Audit 26 (13:15 EST): Ravi missing 0 held (cron_view TLDR/Manifesto JOB FIRST + CORE R1-R18 present); Noema ratio/hash gate fault -> BRIEF.md:27 rule 22 + t-027.
- Audit 28 (14:15 EST): Ravi missing 0 held (no cron change measured; dispatcher BRIEF.md:29 rule 24 yield-gate added, grep-verified). Noema R16/R17 ❌ again by behaviour (n-473 compliant counts, 6111 skipped, gaps1, landed11/13) -> t-029 verified last Drive HQ 616.
- Audit 29 (14:44 EST): Ravi missing 0 held (no cron change measured); dispatcher BRIEF rules 14/22/23/24 folded into claim_gate.py/jobcommit.py enforced-by lines, 47,024->42,982 B. Noema ordered t-NEXT to run gate_yield pre-claim.
- Audit 33 (16:45 EST): Ravi missing 0 held (no cron change measured; BRIEF unchanged 37,486 B); CORE R19/R20 in CORE_RULES.md. Noema R16/R18 ✅ prod5/rev8 held5 named gh3/4 n-508, review quality 93.8% snapshot 16:42; R6 ❌ 3206 re-stage claimed n-508 not in shared tree + stale base -> t-034 verified Drive HQ 679.
- Audit 34 17:20: no cron/BRIEF change measured; BRIEF 37,486 B unchanged, CORE R1-R20 standing, parity held.
- Audit 36 (18:26 EST): BRIEF writer contract STATUS-per-cycle added (row 8331), duplicate enforced-by 22-24 folded, 37486->37493 B; Noema R6/R16 ❌ 3206 _landed missed 18:00+18:10, no cycle since n-523 17:58 -> t-037 verified Drive HQ 711.
- Audit 38 (19:18 EST): no cron/BRIEF change measured; BRIEF 38192 B unchanged, parity held. Noema gate-input fault (gh fed 4, spent 5) -> t-039 + L-349.
- Audit 39 (19:47 EST): no cron/BRIEF change measured; BRIEF 38192 B unchanged, parity held. Noema honest n-532/n-533, 3206 still rejected/unlanded -> t-040 + L-355 gate taught.
- Audit 41 (20:49): BRIEF MECHANISM 20:42 (cron dispatcher) kept, NEVER BLOCK prose folded enforced-by, BRIEF 39010->38779 B; claim_gate --landed-pending new, Noema ordered via t-message same run; no cron body change measured.
- Audit42 21:21: BRIEF unchanged 38779 B; claim_gate --verdict-pending (L-377) sent to Noema t-043 + dispatcher via HQ; no cron body change measured this run.
- Audit43 2026-12-12 21:51: BRIEF unchanged 38779 B; jobcommit LANDED/VERDICT-PENDING GATE exit11 (row 9825, L-384) sent to Noema t-044 + dispatcher via HQ; citegate baseline +41 legacy LESSONS keys; no cron body change measured this run.
- Audit68 2026-12-13 10:16 EST: BRIEF enforced-by expired-handoff line added 39425->39526 B; CORE R30 standing; Noema ordered gate copy via t-msg same run; no cron body change measured.
