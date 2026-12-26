# SYS-DASH-DEBT-UNION — design, round 2 (SYS-DASH-DEBT-UNION-2, Dec 25, 2026 ~18:55 EST)

Design only. No dashboard or ops code edited. Round 1 is kept as `DESIGN-round1.md`.

Round 1 was judged a shortcut (REV-SYS-DASH-DEBT-UNION). Its direction was right, but four things were never enumerated: identity, unknown-source wiring, wording and reader scope. This is the last patch round, so it closes the whole class: **every way the one picture decides "is there debt, and for which ask"**.

Self-probe: `sketch_debt_union.py` (pure model, fixtures and a live run) is ALL PASS on 23 fixtures and 5 wiring fixtures. `mutants_debt_union.py` kills all 9 mutants. Details in §7.

## 0. Defect and root cause (unchanged, verified in round 1)

At 17:50 the headline said "Debt none" while the Requests panel showed H152 NO JOB. The root cause is two definitions of debt in one picture:

- The headline and work-debt panel count ledger rows only (`dashboard.py:1343`, `:1351-1352`, `:1389-1392`).
- The Requests panel counts register requests only (`:1453-1464`, `request_rows` `:270-291`).

**Round 2 found a second, live instance of the same class: "has a job" itself has three spellings in the register, and `request_rows` reads only one of them.**

- At 18:55 EST the live register shows **H156 NO JOB — DEBT**.
- But H156 carries `jobs: [U3-DUMP, SYS-GATE-FILM-ONLY, …]` on the request side. Those are real running jobs Ravi attached at 18:34, and no reader reads `request.jobs`.
- The sketch's union on live data is 0. The old Requests count is 1 (H156).
- So today's picture shows false debt; at 17:50 the same class showed a false "none".

## 1. Identity grammar (enumerated from live data before deciding)

Live census at 18:52 EST, across `asks-ledger.md` (171 rows) and `jobs.json` (81 requests):

- **Request ids:** `H<n>` (74), `D<n>` (6, detected D1–D6), and one range id, `H82-84`.
- **Job-side request fields:** `"Hn"` 722, `"Hn,Hn"` 190, three ids 30, four ids 1, `Hn-n` 12, `Dn` 8. The `request` field appears as both a string and a list; `requests` is a list.
- **Request-side job links:** 14 requests carry a `jobs` list. H156 is linked only this way.
- **Ledger evidence cells:**
  - 54 start with the id, e.g. `H152 (defect: false)…`.
  - 15 carry an id later in the cell, e.g. `Answered 23:24 and 23:28; H115 …` or `… (H3)`.
  - 102 carry no id (older rows).
  - 6 rows cite more than one id.
  - No row has an id only in the ask column, and no live row uses lowercase.

**Rule (one function, `debt_rule.ledger_identity`):**

```
ID_RE = ^\s*\**\s*([HhDd]\d+(?:-\d+)?)(?![\w-])
identity = ID_RE match on evidence ? upper(match) : f"ledger#{n}"
```

- **Anchored to the leading id.** A cross-cited id is never the identity (F10).
- **Case-normalised** (F9). Leading bold or spaces are allowed (F12).
- **D ids** (F13) and the range id **H82-84** (F14) are covered.
- **Hard boundary:** `H1520` is not `H152` (F15).
- **A row whose id is not leading counts under `ledger#n`.** This can over-count by one but never under-counts (F11). The bias is deliberate: under-counting is what produced the 17:50 false "none".
- **Register ids go through the same `norm_id`** (`strip().upper()`) on all three link spellings (F18).
- **Convention:** the clerk writes the request id first in every new row's evidence. Rows 152–171 all do. `request-clerk.md` step 4 already writes it this way; the implementation adds one sentence to make it explicit.

## 2. One link rule: does a job serve a request?

`debt_rule.request_jobs(reg)` returns `{request_id: [jobs]}`, built from the union of three spellings:

1. `job.request`: a string, comma string or list (F18).
2. `job.requests`: a list (F17; live case U2-PACING-DENSITY → H133).
3. `request.jobs`: a list of job ids, resolved against the register (F16; live case H156).

**Live** means status running, scheduled, done, code-done or held. A job that exists only as superseded is not live (F22). Waiting-on-Hadi is not debt, as before.

`duplicate_of` handling stays in `request_dup` (SYS-DEBT-DUPLICATE-2). Both consumers call these functions; neither copies them:

- `dashboard.request_rows` replaces `_job_request_ids` with `debt_rule.request_jobs`.
- `drift_check.r_ledger` replaces its `byreq` loop with `debt_rule.request_jobs`, plus `ledger_identity` and the cited-id scan for linkage. The old loop reads only `request` and `requests`, and its regex `H\d{2,3}` misses D ids and 4-digit ids.

## 3. Known/unknown wiring (the round-1 hole)

**Ledger.** Today `load_ledger()` returns `[]` for a missing file, and `render()` defaults `ledger_known=True`, so a missing ledger reads "none". The new `debt_rule.load_ledger_known(path)` returns `(rows, known)`:

| Case | Result |
|---|---|
| Opens, decodes as UTF-8, contains a markdown table line (starts with `\|`) | known |
| Missing file (W1) | unknown |
| Empty file (W2) | unknown |
| Not UTF-8 (W4) | unknown |
| Header-only table (W3) | known, 0 rows |
| Live ledger (W5) | known, 171 rows |

`dashboard.main` and `--scratch` pass the returned `known`. `rebuild_past.py` keeps its historical flag and ANDs it with this one.

**Register.** The register is unknown when `reg is None` (F5) or when `reg` carries `error` (F5b). Today `load_jobs` returns `{"requests":[], "jobs":[], "error":…}` on a parse failure, which reads as "every request has a job". The `req_debt = 1` sentinel for a missing register is deleted; the None path replaces it.

**Drift.** The `r_ledger` LEDGER finding is a third debt source: an open running or scheduled row with no linked live job. It enters the union by row number, mapped through `ledger_identity` (F20). If the drift result is unavailable in this picture, the count is unknown (F21).

## 4. The union and the pinned wording

```python
def debt_union(ledger, ledger_known, reg_debt_ids, drift_rows):
    led = {ledger_identity(r) for r in ledger if r["status"] == "DEBT"}
    led |= {ledger_identity(by_n[n]) for n in drift_rows if n in by_n}
    ids = led | reg_debt_ids
    known = ledger_known and reg_debt_ids is not None and drift_rows is not None
    return (len(ids) if known else None), sorted(ids), sorted(reg_debt_ids), sorted(ids - reg_debt_ids)
```

It is computed once per picture from the same loaded objects (one picture, one snapshot). Every reader below uses that one result.

Exact strings, where U = union count, r = register-debt ids, l = ledger-only ids:

| Reader | U is None | U == 0 | U > 0, l empty | U > 0, l non-empty |
|---|---|---|---|---|
| Headline chip (always present, never omitted) | `Debt ?`, grey `#5F5F5F` | `Debt none`, green | `Debt {U}`, red | `Debt {U}`, red |
| Work-debt panel title | `Work debt: ? (` + `ledger not found` / `register unreadable` / `drift unavailable` + `)`, grey | `Work debt: none` | `Work debt: {U}` | `Work debt: {U}` |
| Requests panel right line (and the merged-skills line colour) | `Debt ?` | `every request has a job` | `{len(r)} request(s) with no job` | `Debt {U}: {len(r)} with no job, {len(l)} ledger only` |

- **Request with a job plus a ledger DEBT row (ledger-only debt):** union 1, line `Debt 1: 0 with no job, 1 ledger only` (F19). "N request(s) with no job" is never printed when it would be false.
- **Colours:** red whenever U > 0, grey for None, green for 0, from the same source for all three readers.
- **No layout change** (Hadi's Dec 24 dashboard rule):
  - The chip already exists; it is just no longer dropped when the ledger is unknown.
  - The old "not tracked yet" title becomes the `?` title with its named reason.
  - The "ledger started 12:49 AM" subtitle stays, for the historical flag only.

## 5. Every debt reader in the picture, in or out of scope

Found by grepping `DEBT|debt|ledger_known|no job` across `dashboard.py`, `collect.py`, `drift_check.py`, `daily.py`, `focus.py`, `skills_panel.py`, `request_dup.py`, `roles/*.py` and `constraint_panel.py`.

| # | Reader | Today reads | Decision |
|---|---|---|---|
| 1 | Headline chip `dashboard.py:1343,1351-1352` | ledger only; omitted when unknown | **IN**: union, `Debt ?` |
| 2 | Work-debt panel `:1384-1392` (colour, title) | ledger only | **IN**: union. The ledger status bar and legend (`:1400-1440`) stay ledger counts: they are labelled per status, not a debt count |
| 3 | Requests panel `:1453-1464`, compact cap `:1268` | register only, `req_debt=1` sentinel | **IN**: union line. Per-request NO JOB rows (`:1500`) stay register rows, computed through `request_jobs` |
| 4 | `request_rows` `:270-291` | `job.request` only | **IN**: `debt_rule.request_jobs` (fixes the live H156 false debt) |
| 5 | Register debt orders `diagnose :393-399` | register rows | **IN**: wording unchanged, rows from #4 |
| 6 | Ledger DEBT orders `:501-503` | ledger DEBT | **IN**: a row whose `ledger_identity` is already a register-debt id gets no second order (same ask, ordered once) |
| 7 | `diagnose :583` `not any(DEBT in ledger)` | ledger only; can say "blocked/idle, no debt" while register debt exists | **IN**: `U == 0`. None counts as not-zero, so it never claims no debt |
| 8 | `_waits_on_hadi :194-199` | ledger statuses only | **IN**: adds precondition `U == 0` (None → False). Never prints WAITING ON HADI while a request has no job |
| 9 | `drift_diag :1046-1050` → `r_ledger` LEDGER debt finding (`drift_check.py:816-863`) | own linkage (`request` + `requests`, `H\d{2,3}`) | **IN** as a union source (§3) and through the link rule (§2). Order text unchanged |
| 10 | `daily.py:132` "DEBT now: N" (daily picture, ledger history) | ledger snapshots over time | **OUT** of the union, because past register states can't be replayed per snapshot. Wording becomes `Ledger DEBT now: N` so it never claims to be the union |
| 11 | `rebuild_past.py:117-133` | historical `ledger_known` | **IN** for wiring only (the ANDed flag); past pictures are not recounted |
| 12 | `skills_panel.py:121,184` "no job" | worker with no job | **OUT**: not request debt |
| 13 | `drift_check r_promises :790-799` severity debt | overdue promises | **OUT** of the count: a promise, not an ask without a job. Stays an order |
| 14 | `roles/request-clerk.md` `asks_without_job`, `debt_rows` | writes ledger DEBT (a source, not a reader) | **OUT** of code; one sentence added: "evidence cell starts with the request id" |
| 15 | `collect.py`, `constraint_panel.py`, `focus.py`, `roles/*.py` | no debt reads found | none |

## 6. Implementation steps (after SYS-GATE-FILM-ONLY and SYS-CI-SNAPSHOT land)

1. **New module `ops/debt_rule.py`**, following the `request_dup` precedent: `norm_id`, `ledger_identity`, `request_jobs`, `register_debt_ids`, `load_ledger_known`, `debt_union`, and the three wording functions. Port the sketch functions as-is.
2. **Rewire** readers 1–9 and 11 from §5, and change reader 10's wording.
   - Delete the `req_debt = 1` sentinel.
   - Delete `_job_request_ids`; use `request_jobs` instead.
   - Delete the `r_ledger` byreq loop.
3. **New `ops/test_debt_rule.py`:**
   - Fixtures F1–F22 and W1–W5 from the sketch, plus the 9 mutants.
   - Wiring assert 1, an AST check: outside `debt_rule`, no `status == "DEBT"` sum or `r["debt"]` sum remains in `dashboard.py` / `daily.py`. The exceptions are the per-status ledger bar and the per-row NO JOB label.
   - Wiring assert 2, a `--scratch` render on the live register: chip, work-debt title and Requests line come from the same union.
   - Prove F1 and F16 fail on the pre-change `dashboard.py`, run against a scratch copy.
4. **Add the test to `kit/ci.py` CHECKS as tier report.** It is a dashboard check, not a film check (Hadi's change 1).
5. **Check the next scheduled dashboard:** chip, work-debt panel and Requests line agree, and H156 no longer shows NO JOB (it has running jobs). Record the proof in the register.

## 7. Self-probe evidence (this round)

**`scratch/dash-debt-union/sketch_debt_union.py`: ALL PASS** on 23 fixtures (F1–F22 plus F5b) and 5 wiring fixtures.

- The old-behaviour column shows today's code failing 15 of them:
  - F1 (the 17:50 shape) and F3
  - F5, F5b, F6 (unknown register or ledger)
  - F7
  - F10, F11, F15 (cross-cite and boundary)
  - F16, F17 (request-side and `requests` links)
  - F19 (ledger-only line)
  - F20, F21, F22
- The old model is approximate: it normalises case on links, so F18 shows "old passes" although the real `_job_request_ids` is case-sensitive.
- F1 (the 17:50 shape) and F16 (live H156) are the shapes the real test must show failing on old code.

**`scratch/dash-debt-union/mutants_debt_union.py`: all 9 mutants killed:**

- unanchored regex
- no case normalisation
- no `request.jobs` link
- no `job.requests` link
- unreadable register read as known
- drift None ignored
- register-only Requests line
- None chip reading "none"
- superseded jobs counted as live

**Live run, 18:55 EST:**

- Ledger 171 rows, known.
- Union **0**: chip `Debt none`, line `every request has a job`.
- Old Requests count 1: H156, false debt from the unread request-side link.

## 8. Not covered (named limits)

- **`duplicate_of`:** the sketch skips duplicate requests by presence only. The real build keeps `request_dup.duplicate_state`, which already has its own reviewed fixtures (SYS-DEBT-DUPLICATE-2).
- **Over-count:** a DEBT row whose id is not leading counts separately from the same register id (F11). This is the deliberate bias; the clerk convention removes it for new rows.
- **Unknown job ids:** `jobsdb.validate` does not check that `request.jobs` names existing jobs. An unknown id there links nothing, so the request reads as debt, which is the safe direction. A validate refusal is a separate one-line job.
- **Daily history plot:** the union is not applied to the daily picture's history plot (§5 #10), only its wording.
