# ASK CONTRACT — every scheduled TLDR job (Hadi 2026-12-16 17:56, D49)

Why: each TLDR is a slice of Ravi-main's supervising done for him. Its report must make his flaws visible and hand him the exact action, so main's reply is orchestration (mint, worker, Noema, side chat), not commentary.

## 1. Every report ends with a 🎯 ASKS block (max 5, newest problems first)
One line per ask, registered in the ledger with `python3 P/hq/asks.py add`:

`🎯 A-<id> <KIND> · <what exactly> · evidence: <file/commit/number> · flaw: <RESP>`

KIND (the only avenues main has):
- `MINT` — a pending job instance to mint (type, side, input, priority). Default for any gap a type already covers.
- `WORKER` — a side-quest worker main launches (one deliverable, done-when, planted test).
- `NOEMA` — a question/decision to put to Noema (design row, contest, her owed action).
- `LANE` — a side-chat lane action (cadence, lane map, reactivate, unblock picker).
- `HADI` — only a source/story/taste decision that feeds many jobs; one at a time.

RESP (which of Ravi's responsibilities failed, SOUL "I supervise"):
`production` (graduated work not minted/picked/flowing) · `growth` (types not graduating/improving) · `communication` (Noema/Hadi not in the loop) · `allocation` (lanes idle, wrong owner, side quest missing) · `truth` (a number/report/claim that is wrong or stale).

## 2. Open asks are re-shown until closed
Before writing, run `python3 P/hq/asks.py open --job <job>`. Every ask this job raised earlier that main has not closed is re-printed with its age; age ≥ 2 runs of this job = `🔴 REPEATED`, and it also goes on the job's ⚠️ line as a supervising flaw of main ("main left A-<id> open <age>"). A repeated ask is never reworded into a new one.

## 3. Main closes asks only with an action id
In `[RAVI → <JOB>]` main writes `closed: A-<id>→<commit|instance|r-note|worker>` and runs `python3 P/hq/asks.py close <id> <evidence>`. "Noted", "verifying", "will do" do not close. Reject needs a reason: `asks.py reject <id> "<why>"`.

## 4. Each run widens what is visible
Every run, the job checks ONE responsibility lens it did not check in its previous run (rotate production → growth → communication → allocation → truth, from `asks.py lens --job <job> --next`) and states it: `🔍 lens: <RESP> — <one finding or "clean">`. A lens that finds nothing three times in a row for this job is noted as maturing; a finding becomes an ask.

## 5. Flaw scoreboard
`python3 P/hq/asks.py score` prints open/closed/repeated asks per RESP and median close time; the dashboard shows it as a time-series (open asks by RESP, stacked) so the weakest supervising area is visible as a chart, not text.
