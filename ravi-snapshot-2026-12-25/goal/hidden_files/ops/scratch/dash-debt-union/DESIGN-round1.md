# SYS-DASH-DEBT-UNION — design (read-only round, CI freeze)

Defect (dashboard Dec 25, 2026 17:50): headline chip said "Debt none" while the
Requests panel flagged H152 NO JOB. Lesson (worker_ops, same hour): headline
debt count is the union of ledger DEBT rows and requests with no live job;
panels in one picture never disagree on debt.

## The two code sites (dashboard.py, read Dec 25 ~18:17 EST)

1. Ledger-only count, used by headline + work-debt panel:
   - `dashboard.py:1343` `debt_n = sum(r["status"] == "DEBT" for r in ledger)`
   - headline chip `:1352` `"Debt " + (str(debt_n) if debt_n else "none")`
   - work-debt panel `:1384-1392` colour + `Work debt: {debt_n}` / `none`
   Ledger rows come from `load_ledger()` (`:90-108`): dicts {n, asked, ask,
   status, evidence}; the request id (e.g. H152) appears only inside the
   evidence text, there is no id field.
2. Register-only count, used by Requests panel:
   - `request_rows(reg)` (`:270-291`) sets per-request `debt` = no live job
     (running/scheduled/done/code-done/held), not waiting-on-Hadi, request
     not done, not a closed duplicate.
   - `dashboard.py:1453` `req_debt = sum(r["debt"] for r in req_rows) if reg is not None else 1`
   Diagnosis orders already read both sources separately (`:393-399`
   register debt, `:501-503` ledger DEBT) — orders are not the defect;
   only the counts/colours disagree.

Root cause: two definitions of "debt" in one picture. The 17:50 live shape:
ledger 0 DEBT (clerk had not marked row 166 DEBT), register H152 debt=1
(trace jobs linked to H148, none to H152) → headline none, panel debt.

## Union rule (implement after CI freeze / U3-DUMP admission)

One pure helper, computed once per picture from the same loaded objects
(DASH-PROBLEM-STALE: one picture, one snapshot):

```python
def debt_union(ledger, req_rows, reg_known=True, ledger_known=True):
    """Debt identities from both sources. Returns (count, ids) or
    (None, ids) when a source is unknown — unknown never reads 'none'."""
    ids = set()
    for r in ledger:
        if r["status"] == "DEBT":
            m = re.search(r"\bH\d+\b", r.get("evidence", ""))
            ids.add(m.group(0) if m else f"ledger#{r['n']}")
    for r in req_rows:
        if r["debt"]:
            ids.add(r["id"])
    known = reg_known and ledger_known
    return (len(ids) if known else None), sorted(ids)
```

- Identity dedup: the same ask flagged by both sources (ledger evidence
  naming H152 + register H152 debt) counts ONCE. A ledger DEBT row naming
  no request id counts under its own `ledger#n` identity.
- Headline chip, work-debt panel colour/title, and Requests panel all read
  this one result. Requests panel may keep its per-request rows; its count
  line uses the union count (wording: "N request(s) with no job" stays only
  if it equals the register subset — safer: title count = union, rows show
  which source flagged each).
- Unknown source (reg is None / ledger missing): count is None → chip and
  panels read "Debt ?" / "Work debt: not tracked yet" (existing
  ledger_known wording), never "none". Today's `req_debt = 1` sentinel for
  missing register is replaced by the None path.
- No layout change (Hadi Dec 24 dashboard rule): same chips/panels, only
  the number and colour source changes.

## Known-bad fixtures (new test_dash_debt_union.py, added to CI CHECKS same hour)

Pure-function fixtures on debt_union + one wiring assert that headline,
work-debt panel and requests count all call it (grep/AST, no second sum):

1. Headline-none + panel-debt (the 17:50 shape): ledger rows all
   running/done (0 DEBT), req_rows=[{id:H152, debt:True}] → count 1,
   ids [H152]. Old code: headline 0/none — must FAIL on old code.
2. Both debt, same ask: ledger DEBT row evidence "H152 …", req H152
   debt → count 1 (dedup), not 2.
3. Both debt, different asks: ledger DEBT row evidence "H140 …" (or no id
   → ledger#n), req H152 debt → count 2.
4. Neither: ledger 0 DEBT, all req debt False → count 0, ids [] ("none"
   is then true everywhere).
5. Unknown register: reg_known=False, ledger 0 DEBT → count None, never 0.
6. Unknown ledger: ledger_known=False, req debt 1 → count None, ids [H152]
   still listed.
7. Ledger DEBT with no H-id in evidence → identity ledger#n counted.
8. Empty inputs both known → 0 (not None): empty is known-zero, distinct
   from unknown.

Self-probe classes (worker_build): declared-but-missing = fixture 5/6;
set equality both ways = fixtures 2/3 (delete either source's flag, count
drops; invent one, count rises); empty evidence = fixture 8. Known-bad
catalogue: run known_bad_shapes.assert_all_fail on debt_union if its input
shape fits; otherwise name why not in the build evidence.

## Implementation steps (post-freeze build job)

1. Add debt_union + rewire the three readers (1343/1352, 1384-1392, 1453);
   delete the `req_debt = 1` sentinel.
2. test_dash_debt_union.py with fixtures 1-8; prove fixture 1 fails on the
   pre-change dashboard.py (scratch copy, ROLES-FIX pattern).
3. Add test to kit/ci.py CHECKS same hour; run suite under cpu.lock.
4. Next scheduled dashboard: headline, work-debt panel, requests count
   agree; record proof in register.
