# SYS-DASH-DEBT-UNION — design, round 3 REDESIGN (SYS-DASH-DEBT-UNION-3, Dec 25, 2026 ~19:00 EST)

Design + sketch only. No dashboard or ops code edited. Round 1 kept as `DESIGN-round1.md`, round 2 as `DESIGN-round2.md` (sketch/mutants round 2 kept as `*-round2.py`).

**Why a redesign, not a patch (change 4, Hadi yes 18:32 EST).** Round 2 was rejected (REV-SYS-DASH-DEBT-UNION-2) after round 1. Everything round 2 got right is kept unchanged (§1 identity, §3 known/unknown wiring, §4 union and pinned strings, §5 reader scope). The structural cause the reviewer named was *hand-copied lists*: job live-ness came from a typed tuple `LIVE=(running, scheduled, done, code-done, held)` instead of the register's own closed vocabulary, so the live status `waiting_blender_admission` (RD-KIT-GRID today) read as NO JOB — DEBT, and a `waiting-on-hadi` job status that the register cannot hold was tested (dead branch). Links were split on commas only, and anything the split could not read was silently unlinked; a request without an id crashed with a bare KeyError. Round 3 removes the cause instead of adding the missing spelling:

1. **One status classification over the register's closed vocabulary** (`jobsdb.STATUSES`, imported live). Completeness is asserted both ways, so a status added to or removed from the register fails by name before the dashboard can count with it (§2.1).
2. **One id-token grammar** shared by the ledger identity and every link spelling; every token it refuses, every non-string entry, every dangling or unknown reference is reported by name. Nothing is silently unlinked (§2.2).
3. **Malformed register records make the source unknown by name** (`Debt ?` with the reason), never a crash and never a plausible number (§2.4).

Self-probe: `sketch_debt_union.py` ALL PASS on 38 fixtures (F1–F37 + F5b), the problem-name check, 4 classification fixtures (C1–C4, C1 on the live `jobsdb.STATUSES`) and 5 wiring fixtures. `mutants_debt_union.py` kills all 17 mutants, including the exact round-2 cause. Details §7.

## 0. Defect and root cause (unchanged, verified in round 1)

At 17:50 the headline said "Debt none" while the Requests panel showed H152 NO JOB. The root cause is two definitions of debt in one picture:

- The headline and work-debt panel count ledger rows only (`dashboard.py:1343`, `:1351-1352`, `:1389-1392`).
- The Requests panel counts register requests only (`:1453-1464`, `request_rows` `:270-291`).

**Round 2 found a second, live instance of the same class: "has a job" itself has three spellings in the register, and `request_rows` reads only one of them.**

- At 18:55 EST the live register showed **H156 NO JOB — DEBT** (stale since U3-DUMP got job-side H156/H157; shape fixtured, §7).
- But H156 carries `jobs: [U3-DUMP, SYS-GATE-FILM-ONLY, …]` on the request side. Those are real running jobs Ravi attached at 18:34, and no reader reads `request.jobs`.
- The sketch's union on live data is 0. The old Requests count is 1 (H156).
- So today's picture shows false debt; at 17:50 the same class showed a false "none".

## 1. Identity grammar (enumerated from live data before deciding)

Live census at 18:52 EST (round 2; rechecked 19:00 EST, §2.2), across `asks-ledger.md` (171 rows) and `jobs.json` (81 requests):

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

### 2.1 Status classification (replaces the hand `LIVE` tuple and the waiting-on-Hadi job branch)

```python
import jobsdb
SERVES, NOT_SERVES = "serves", "not-serves"
STATUS_CLASS = {"scheduled": SERVES, "held": SERVES, "running": SERVES,
                "waiting_blender_admission": SERVES, "code-done": SERVES, "done": SERVES,
                "superseded": NOT_SERVES}
_p = classification_problems(jobsdb.STATUSES)   # both directions, by name
if _p: raise ImportError("debt_rule: " + "; ".join(_p))
```

| Status (jobsdb.STATUSES, live 18:59: done 642, superseded 195, held 56, scheduled 21, running 5, code-done 3, waiting_blender_admission 1) | Class | Reason |
|---|---|---|
| scheduled | serves | a job exists, waiting only on dependencies inside focus |
| held | serves | a job exists with a named hold reason (out of focus / its unit's turn); the ask is tracked, not dropped |
| running | serves | live worker |
| waiting_blender_admission | serves | built job waiting for the one Blender slot; the round-2 false debt |
| code-done | serves | built for the ask, awaiting review |
| done | serves | **delivered**: Hadi's rule is "running, scheduled or done"; a done job means the ask was answered, so it is not debt |
| superseded | not serves | replaced; serves nothing by itself. Its successor carries its own link, and if the successor never linked the request, the request correctly reads debt (F22) |

- Classification is one table, written once, checked against the live register vocabulary. It is deliberately **not** auto-derived (`superseded` = not, everything else = serves): a silent default would classify a future status like `cancelled` or `paused` as serving without anyone deciding it. Instead `classification_problems` names it (C2: `status 'paused' in jobsdb.STATUSES has no debt class`) and `debt_rule` refuses to import; the test fails by name in CI.
- The reverse direction is checked too (C3): a class for a status the register no longer holds is named.
- At read time, a job whose status is outside the table (hand-edited register; `jobsdb.validate` already refuses it on write) makes the register source **unknown**, named: `job A: status 'paused' has no debt class` → `Debt ?` (F32).
- **Dropped:** the `waiting-on-hadi` job-status branch. `jobsdb.STATUSES` cannot hold it (dead code). The ledger's own `waiting-on-hadi` row status (`dashboard.load_ledger:102`) is a ledger status and is unaffected; `_waits_on_hadi` keeps reading it (§5 #8).
- Requests carry a free-text `status` (live: absent 74, done 4, running 3). `done` closes; absent and `running` are open; any other value is read **open** (over-count, safe) and named: `request H1: status 'closed' unknown, read as open` (F33). Not closing the vocabulary in `jobsdb` is listed in §8.

### 2.2 One id-token grammar for the ledger and every link

```python
ID_TOKEN = r"[HhDd]\d+(?:-\d+)?"
ID_RE    = re.compile(r"^\s*\**\s*(" + ID_TOKEN + r")(?![\w-])")   # ledger: leading id only (§1)
TOKEN_RE = re.compile(ID_TOKEN + r"\Z")                            # link token: the whole token
SEP      = re.compile(r"[,;\s]+")                                  # one separator set
```

`_tokens(value, where, problems, kind)` is the only parser for `job.request`, `job.requests` (kind request) and `request.jobs` (kind job):

| Value shape | Result |
|---|---|
| `None` / absent | no links |
| string | split on `,` `;` whitespace (F18 comma+spaces, F24 spaces, F25 semicolon; case-normalised) |
| list/tuple | each string element split the same way (F17, live `requests` 26, `request` list 11) |
| non-string element in a list | named: `job A.request: non-string request entry 7` (F26); other elements still link |
| any other type (dict, int) | named: `... value {...} is not a string or list` (F34) |
| request token that is not one whole `ID_TOKEN` | named: `unparsed request token 'H-152'` (F31), `'H152x'` (F37); not linked → the request reads debt (safe direction) |
| request token naming no request in the register | named: `job A.request: cites H83, no such request` (F30) |
| `request.jobs` as a string | split the same way (F27) |
| `request.jobs` id naming no job | named: `request H5.jobs: unknown job 'ZZ'` (F28); request reads debt |

Live census 19:00 EST (923 jobs, 81 requests): job-side `request` str 898, list 11; `requests` list 26; 0 non-string entries, 0 unparsed tokens, 0 dangling request ids, 0 unknown `request.jobs` ids, 0 job ids containing a separator (so splitting `request.jobs` on whitespace/`;` cannot cut a job id).

Problems of this kind do **not** make the count unknown: each can only hide a link, so the count can only go up (over-count, the safe direction), and each is named. In the implementation they surface as one order line each in the existing orders list (`DO NOW: Ravi fix link {problem} through jobsdb. Done when the problem is absent.`), no new panel (Hadi's dashboard-layout rule).

### 2.3 Range ids (`H82-84`): opaque, with named dangling members

The register holds `H82-84` as **one request** with one text; there are no H82/H83/H84 requests. All 12 live job citations and the ledger use the same `H82-84` spelling, which links whole (F35, F14). Expanding the range into members would invent three requests the register does not hold and make one ask count up to three times; the union counts register requests, so opaque is the correct identity. A citation of a member (`H83`) is not silently ignored: it is a dangling request token and is reported by name (F30), and the range request reads debt until linked correctly (safe). Mutant "range expanded to members" is killed (F35).

### 2.4 Where the links are combined

`register_debt(reg)` returns `{ids, fatal, problems}`:

- `fatal` (source unknown → `ids=None` → `Debt ?`, reason shown in the work-debt title): register missing, register carrying `error`, **request without a string id** (`request #0 has no id`, F29/F36 — no KeyError), job without id, job status outside the classification.
- `problems`: §2.1 request-status and §2.2 link problems.
- `ids`: open requests (not `done`, not `duplicate_of`) with no serving job by any of the three link spellings.

Both consumers call these functions; neither copies them: `dashboard.request_rows` (replaces `_job_request_ids` and its own status checks) and `drift_check.r_ledger` (replaces its `byreq` loop and `H\d{2,3}` regex).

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

**Register.** The register is unknown when `reg is None` (F5), when `reg` carries `error` (F5b), or when any record is malformed per §2.4 (F29, F32, F36); the work-debt title then names the first reasons, e.g. `Work debt: ? (request #0 has no id)`. Today `load_jobs` returns `{"requests":[], "jobs":[], "error":…}` on a parse failure, which reads as "every request has a job". The `req_debt = 1` sentinel for a missing register is deleted; the None path replaces it.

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
| Work-debt panel title | `Work debt: ? (` + `ledger not found` / each `fatal` reason from §2.4 / `drift unavailable`, joined by `; ` + `)`, grey | `Work debt: none` | `Work debt: {U}` | `Work debt: {U}` |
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
| 8 | `_waits_on_hadi :194-199` | ledger statuses only | **IN**: adds precondition `U == 0` (None → False). Never prints WAITING ON HADI while a request has no job. Reads the *ledger* waiting-on-hadi row status, which is real; the dead *job*-status branch is gone (§2.1) |
| 9 | `drift_diag :1046-1050` → `r_ledger` LEDGER debt finding (`drift_check.py:816-863`) | own linkage (`request` + `requests`, `H\d{2,3}`) | **IN** as a union source (§3) and through the link rule (§2). Order text unchanged |
| 10 | `daily.py:132` "DEBT now: N" (daily picture, ledger history) | ledger snapshots over time | **OUT** of the union, because past register states can't be replayed per snapshot. Wording becomes `Ledger DEBT now: N` so it never claims to be the union |
| 11 | `rebuild_past.py:117-133` | historical `ledger_known` | **IN** for wiring only (the ANDed flag); past pictures are not recounted |
| 12 | `skills_panel.py:121,184` "no job" | worker with no job | **OUT**: not request debt |
| 13 | `drift_check r_promises :790-799` severity debt | overdue promises | **OUT** of the count: a promise, not an ask without a job. Stays an order |
| 14 | `roles/request-clerk.md` `asks_without_job`, `debt_rows` | writes ledger DEBT (a source, not a reader) | **OUT** of code; one sentence added: "evidence cell starts with the request id" |
| 15 | `collect.py`, `constraint_panel.py`, `focus.py`, `roles/*.py` | no debt reads found | none |

## 6. Implementation steps (after SYS-GATE-FILM-ONLY and SYS-CI-SNAPSHOT land)

1. **New module `ops/debt_rule.py`** (request_dup precedent): `ID_TOKEN/ID_RE/TOKEN_RE/SEP`, `norm_id`, `ledger_identity`, `STATUS_CLASS` + `classification_problems` with the import-time raise against `jobsdb.STATUSES`, `_tokens`, `register_debt`, `load_ledger_known`, `debt_union`, the three wording functions. Port the sketch functions as they are.
2. **Rewire** readers 1–9 and 11 from §5, change reader 10's wording. Delete the `req_debt = 1` sentinel, `_job_request_ids`, every `status in (...)` live-ness tuple used for request debt in `dashboard.py` (`:288` `live`/`cnt["waiting-on-hadi"]`) and the `r_ledger` byreq loop. Emit `register_debt(...)["problems"]` as order lines (§2.2).
3. **New `ops/test_debt_rule.py`:** fixtures F1–F37, F5b, W1–W5, C1–C4, the problem-name check and the 17 mutants. Wiring asserts: (a) AST: outside `debt_rule`, no `status == "DEBT"` sum, `r["debt"]` sum, or tuple literal of job statuses used for request linkage remains in `dashboard.py` / `daily.py` / `drift_check.py` (exceptions: per-status ledger bar, per-row NO JOB label); (b) `--scratch` render on the live register: chip, work-debt title and Requests line from the same union; (c) F1, F16 and F23 fail on the pre-change `dashboard.py` in a scratch copy.
4. **Add the test to `kit/ci.py` CHECKS as tier report** (dashboard check, not film; change 1).
5. **Check the next scheduled dashboard:** chip, work-debt panel and Requests line agree; RD-KIT-GRID's requests (if any) and H156 do not show NO JOB. Record the proof in the register.

## 7. Self-probe evidence (round 3, 19:00 EST)

**`sketch_debt_union.py`: ALL PASS.**
- 38 debt fixtures F1–F37 + F5b (round-2 F1–F22 unchanged and still passing; new F23–F37). The old-behaviour column (approximate model of today's code) fails 28 of them, including F23 (waiting_blender_admission false debt), F24/F25 (space/semicolon), F27 (request.jobs string), F29/F36 (no id).
- Problem-name check: every fixture that expects a named problem gets it, and every fixture that expects none gets none (F1 correctly names its dangling `H148`).
- C1 live `jobsdb.STATUSES` fully classified; C2 added status named; C3 removed status named; C4 superseded is the only not-serving class.
- W1–W5 wiring unchanged, PASS.

**`mutants_debt_union.py`: all 17 killed** — unanchored regex; no case norm; **hand status list without waiting_blender_admission (the round-2 cause; killed by F23 and live C1)**; unclassified status defaulting to serves; superseded counted serving; classification check always clean; comma-only separator; bad tokens silently dropped; loose token grammar; range expanded to members; no request.jobs link; request without id → KeyError (crash named); request without id silently skipped; error register read as known; request done not closing; register-only Requests line; None chip reading none.

**Live run 19:00 EST:** ledger 171 rows, known; register 923 jobs / 81 requests; fatal none; link problems 0; union **0**, chip `Debt none`, line `every request has a job`. Old Requests count also 0 now (U3-DUMP carries job-side H156/H157 since 18:55), so the round-2 "live H156 false debt" is stale; the request-side-only shape stays real and fixtured (F16, F27).

## 8. Not covered (named limits)

- **`duplicate_of`:** skipped by presence in the sketch; the build keeps `request_dup.duplicate_state` (reviewed, SYS-DEBT-DUPLICATE-2).
- **Over-count by design:** a DEBT row whose id is not leading counts separately (F11); link problems can hide a link and raise the count (§2.2). Both named, both safe direction.
- **Request status is not a closed vocabulary in `jobsdb`.** The rule handles it (unknown → open, named), but closing it at the write edge like `STATUSES`/`TYPES` would be a separate `jobsdb` job; not done here (design-only, no ops edits).
- **`jobsdb.validate` does not check link references** (dangling request ids, unknown `request.jobs` ids). The rule names them at read time; a write-edge refusal is a separate job.
- **Daily history plot** not recounted (§5 #10), wording only.
- Sketch fixtures are pure-model; the real proof is `test_debt_rule.py` on the implemented module plus the pre-change failures (§6 step 3c).
