# INSTRUCTION_PARITY — every core rule × every teammate (Teamwork lane)

Updated 2026-12-12 01:06 EST, TEAMWORK-AUDIT-0050. The rule text is in plans/hq/CORE_RULES.md.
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
| R2 ✅ Fixed + Check | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ❌ | ❌ |
| R3 fix review | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | n/a | n/a | ✅ | ❌ |
| R4 lessons TEACH/LEARN + Applied-by | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 🔧 | ✅ | ❓ |
| R5 moving numbers | ✅ | ❌ | ✅ | 🔧 | 🔧 | 🔧 | ✅ | 🔧 | ✅ | ❌ | ❌ |
| R6 honesty from files | ✅ | ✅ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❌ |
| R7 shared rows, 1 row = 1 change | ✅ | ❌ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | n/a | ✅ | ✅ | ❌ |
| R8 no packet chains | ❌ | ❌ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❌ |
| R9 decide default, never blocked | ❌ | ❌ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ❌ | ❌ |
| R10 measured autoscaler | ✅ | ✅ | 🔧 | n/a | 🔧 | n/a | 🔧 | n/a | ✅ | n/a | ❌ |
| R11 batching/quota | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| R12 overrun → raise limit | ❌ | ❌ | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 | ✅ | ❓ |
| R13 same-run teaching (Noema) | ✅ | ✅ | 🔧 | ✅ | 🔧 | ✅ | ✅ | n/a | ✅ | ✅ | n/a |
| R14 HQ mailbox | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 🔧 | ✅ | ✅ |
| R15 voice note | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | n/a | n/a | ✅ | ❓ |


**Counts (Ravi side, 10 columns, n/a excluded):**
- Missing before: **71**.
- Missing after: **11**.

**Still missing (owner):**
- sz-tldr-5min: R8, R9, R12.
- sz-manifesto-hourly: R5, R7, R8, R9, R12.

Ravi owns these two bodies and edits them often. They were left for his next body edit (add the same '📐 CORE RULES' step) so his edits don't get clobbered.

**Teamwork cron:** R2, R5, R9 are this lane's own fix at its next run.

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
