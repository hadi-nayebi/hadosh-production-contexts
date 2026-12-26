"""SYS-DASH-DEBT-UNION-2 design sketch (scratch only; no ops code edited).

Pure-Python model of the proposed ops/debt_rule.py, run on every design
fixture plus the live register/ledger. Prints a table; exit 1 on any
fixture mismatch. Old-behaviour columns reproduce today's dashboard.py
readers so each fixture shows whether the old code fails it.
"""
import json, os, re, sys

OPS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ---- identity grammar (enumerated from live data, see DESIGN.md §1) ----
# request ids in jobs.json: H<n> (74), D<n> (6), H82-84 (1 range id)
ID_RE = re.compile(r"^\s*\**\s*([HhDd]\d+(?:-\d+)?)(?![\w-])")


def norm_id(s):
    return str(s).strip().upper()


def ledger_identity(row):
    """Leading request id of the evidence cell, case-normalised; else ledger#n.
    A non-leading id (cross-cite) never becomes the identity."""
    m = ID_RE.match(row.get("evidence") or "")
    return norm_id(m.group(1)) if m else f"ledger#{row['n']}"


# ---- ledger load with known flag (wiring) ----
def load_ledger_known(path, parse_rows):
    """(rows, known). known iff the file opens, decodes as UTF-8 and holds a
    markdown table (a line starting '|'). Missing/empty/unreadable -> unknown."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        return [], False
    if not any(l.strip().startswith("|") for l in text.splitlines()):
        return [], False
    return parse_rows(text), True


# ---- one link rule: does a job serve a request? (three live spellings) ----
def _split(v):
    if v is None:
        return []
    parts = v.split(",") if isinstance(v, str) else list(v)
    return [norm_id(p) for p in parts if str(p).strip()]


def request_jobs(reg):
    """{request_id: [job,...]} from job.request (str/comma/list), job.requests
    (list) AND request.jobs (list of job ids)."""
    by_job = {j.get("id"): j for j in reg.get("jobs", [])}
    out = {}
    for j in reg.get("jobs", []):
        for rid in set(_split(j.get("request")) + _split(j.get("requests"))):
            out.setdefault(rid, {})[j.get("id")] = j
    for r in reg.get("requests", []):
        for jid in r.get("jobs") or []:
            if jid in by_job:
                out.setdefault(norm_id(r["id"]), {})[jid] = by_job[jid]
    return {k: list(v.values()) for k, v in out.items()}


LIVE = ("running", "scheduled", "done", "code-done", "held")


def register_debt_ids(reg):
    """None when the register is unknown (missing or carries 'error')."""
    if reg is None or reg.get("error"):
        return None
    links = request_jobs(reg)
    ids = set()
    for r in reg.get("requests", []):
        js = links.get(norm_id(r["id"]), [])
        live = any(j.get("status") in LIVE for j in js)
        hadi_wait = any(j.get("status") == "waiting-on-hadi" for j in js)
        if not live and not hadi_wait and r.get("status") != "done" and "duplicate_of" not in r:
            ids.add(norm_id(r["id"]))   # duplicate_of handled by request_dup in the real build
    return ids


def debt_union(ledger, ledger_known, reg_ids, drift_rows=()):
    """(count|None, ids, reg_only, ledger_only). count None when any source unknown."""
    by_n = {r["n"]: r for r in ledger}
    led = {ledger_identity(r) for r in ledger if r["status"] == "DEBT"}
    led |= {ledger_identity(by_n[n]) for n in (drift_rows or []) if n in by_n}
    reg = set(reg_ids or ())
    ids = led | reg
    known = ledger_known and reg_ids is not None and drift_rows is not None
    return (len(ids) if known else None), sorted(ids), sorted(reg), sorted(ids - reg)


# ---- pinned wording ----
def chip(u):
    c = u[0]
    return "Debt ?" if c is None else ("Debt none" if c == 0 else f"Debt {c}")


def work_title(u, ledger_known, reg_known):
    c = u[0]
    if c is None:
        why = [w for w, ok in (("ledger not found", ledger_known), ("register unreadable", reg_known)) if not ok] or ["drift unavailable"]
        return f"Work debt: ? ({', '.join(why)})"
    return "Work debt: none" if c == 0 else f"Work debt: {c}"


def requests_line(u):
    c, _, reg, lonly = u
    if c is None:
        return "Debt ?"
    if c == 0:
        return "every request has a job"
    if not lonly:
        return f"{len(reg)} request(s) with no job"
    return f"Debt {c}: {len(reg)} with no job, {len(lonly)} ledger only"


# ---- old behaviour (dashboard.py today) ----
def old_chip(ledger, ledger_known):
    n = sum(r["status"] == "DEBT" for r in ledger)
    return None if not ledger_known else ("Debt " + (str(n) if n else "none"))   # None = chip omitted


def old_req_line(reg_rows_debt, reg_none):
    d = 1 if reg_none else reg_rows_debt
    return f"{d} request(s) with no job" if d else "every request has a job"


def L(n, st, ev):
    return dict(n=n, asked="", ask="", status=st, evidence=ev)


def R(rid, jobs=None, status=None):
    d = {"id": rid}
    if jobs is not None:
        d["jobs"] = jobs
    if status:
        d["status"] = status
    return d


def J(jid, st, request=None, requests=None):
    d = {"id": jid, "status": st}
    if request is not None:
        d["request"] = request
    if requests is not None:
        d["requests"] = requests
    return d


FIX = []  # (name, ledger, ledger_known, reg, drift_rows, want_count, want_chip, want_req_line)
FIX += [("F1 17:50 shape: ledger 0 DEBT, reg H152 no job", [L(166, "running", "H152 (defect: false)")], True,
         {"requests": [R("H152")], "jobs": [J("T", "running", "H148")]}, [], 1, "Debt 1", "1 request(s) with no job")]
FIX += [("F2 same ask both sources dedup", [L(1, "DEBT", "H152 (x)")], True,
         {"requests": [R("H152")], "jobs": []}, [], 1, "Debt 1", "1 request(s) with no job")]
FIX += [("F3 different asks", [L(1, "DEBT", "H140 (x)")], True,
         {"requests": [R("H152")], "jobs": []}, [], 2, "Debt 2", "Debt 2: 1 with no job, 1 ledger only")]
FIX += [("F4 neither", [L(1, "done", "H1")], True, {"requests": [R("H1")], "jobs": [J("A", "done", "H1")]}, [],
         0, "Debt none", "every request has a job")]
FIX += [("F5 register missing", [], True, None, [], None, "Debt ?", "Debt ?")]
FIX += [("F5b register unreadable (error key)", [], True, {"requests": [], "jobs": [], "error": "bad json"}, [],
         None, "Debt ?", "Debt ?")]
FIX += [("F6 ledger unknown, reg debt", [], False, {"requests": [R("H152")], "jobs": []}, [], None, "Debt ?", "Debt ?")]
FIX += [("F7 ledger DEBT, no id", [L(9, "DEBT", "asked twice, no worker")], True, {"requests": [], "jobs": []}, [],
         1, "Debt 1", "Debt 1: 0 with no job, 1 ledger only")]
FIX += [("F8 empty both known", [], True, {"requests": [], "jobs": []}, [], 0, "Debt none", "every request has a job")]
FIX += [("F9 lowercase h152 vs reg H152", [L(1, "DEBT", "h152 (x)")], True, {"requests": [R("H152")], "jobs": []}, [],
         1, "Debt 1", "1 request(s) with no job")]
FIX += [("F10 row H152 citing H148 + reg H148 debt", [L(1, "DEBT", "H152 (see H148)")], True,
         {"requests": [R("H148"), R("H152", status="done")], "jobs": []}, [], 2, "Debt 2", "Debt 2: 1 with no job, 1 ledger only")]
FIX += [("F11 non-leading id -> ledger#n (over-count, never under)", [L(4, "DEBT", "Answered 23:24; H115 pending")], True,
         {"requests": [R("H115")], "jobs": []}, [], 2, "Debt 2", "Debt 2: 1 with no job, 1 ledger only")]
FIX += [("F12 bold/space leading '**H152** (x)'", [L(1, "DEBT", "  **H152** (x)")], True,
         {"requests": [R("H152")], "jobs": []}, [], 1, "Debt 1", "1 request(s) with no job")]
FIX += [("F13 D-id detected request", [L(1, "DEBT", "D3 (detected)")], True, {"requests": [R("D3")], "jobs": []}, [],
         1, "Debt 1", "1 request(s) with no job")]
FIX += [("F14 range id H82-84", [L(1, "DEBT", "H82-84 (x)")], True, {"requests": [R("H82-84")], "jobs": []}, [],
         1, "Debt 1", "1 request(s) with no job")]
FIX += [("F15 H1520 is not H152 (boundary)", [L(1, "DEBT", "H1520 (x)")], True, {"requests": [R("H152")], "jobs": []}, [],
         2, "Debt 2", "Debt 2: 1 with no job, 1 ledger only")]
FIX += [("F16 request-side link only (live H156)", [], True,
         {"requests": [R("H156", jobs=["U3-DUMP"])], "jobs": [J("U3-DUMP", "running")]}, [], 0, "Debt none", "every request has a job")]
FIX += [("F17 job.requests list link", [], True, {"requests": [R("H133")], "jobs": [J("U2-P", "done", requests=["H133"])]}, [],
         0, "Debt none", "every request has a job")]
FIX += [("F18 comma-string request link ' h101 , H99'", [], True,
         {"requests": [R("H101"), R("H99")], "jobs": [J("J63", "scheduled", " h101 , H99")]}, [], 0, "Debt none", "every request has a job")]
FIX += [("F19 request with job + ledger DEBT (ledger-only)", [L(1, "DEBT", "H160 (x)")], True,
         {"requests": [R("H160")], "jobs": [J("X", "running", "H160")]}, [], 1, "Debt 1", "Debt 1: 0 with no job, 1 ledger only")]
FIX += [("F20 drift LEDGER debt row (running row, no linked job)", [L(170, "running", "H156 (q)")], True,
         {"requests": [R("H156")], "jobs": []}, [170], 1, "Debt 1", "1 request(s) with no job")]
FIX += [("F21 drift result unavailable", [], True, {"requests": [], "jobs": []}, None, None, "Debt ?", "Debt ?")]
FIX += [("F22 superseded-only job is not live", [], True, {"requests": [R("H7")], "jobs": [J("A", "superseded", "H7")]}, [],
         1, "Debt 1", "1 request(s) with no job")]


def run_fixtures():
    bad = 0
    print(f"{'fixture':58} {'count':>5} {'chip':10} {'requests line':40} old_chip   old_req   ok")
    for name, led, lk, reg, drift, wc, wchip, wline in FIX:
        u = debt_union(led, lk, register_debt_ids(reg), drift)
        ok = u[0] == wc and chip(u) == wchip and requests_line(u) == wline
        oc = old_chip(led, lk)
        old_reg_debt = 0 if reg is None else sum(1 for r in reg.get("requests", [])
                                                  if not any(r["id"] in _split(j.get("request")) and j.get("status") in LIVE
                                                             for j in reg.get("jobs", [])) and r.get("status") != "done")
        orl = old_req_line(old_reg_debt, reg is None)
        old_fails = (oc != wchip) or (orl != wline)
        bad += not ok
        print(f"{name[:58]:58} {str(u[0]):>5} {chip(u):10} {requests_line(u)[:40]:40} {str(oc)[:10]:10} {orl[:9]:9} "
              f"{'PASS' if ok else 'FAIL'}{' (old FAILS)' if old_fails else ' (old passes)'}")
    return bad


def wiring_fixtures(tmp):
    import dashboard as D
    parse = lambda text: _parse_with(D, text)
    cases = []
    p = os.path.join(tmp, "missing.md"); cases.append(("W1 missing file", p, False))
    p2 = os.path.join(tmp, "empty.md"); open(p2, "w").close(); cases.append(("W2 empty file", p2, False))
    p3 = os.path.join(tmp, "header.md"); open(p3, "w").write("| # | asked | ask | status | evidence |\n|---|---|---|---|---|\n"); cases.append(("W3 header only = known 0", p3, True))
    p4 = os.path.join(tmp, "bad.md"); open(p4, "wb").write(b"| 1 | \xff\xfe |\n"); cases.append(("W4 not UTF-8", p4, False))
    p5 = os.path.join(OPS, "asks-ledger.md"); cases.append(("W5 live ledger", p5, True))
    bad = 0
    for name, path, want in cases:
        rows, known = load_ledger_known(path, parse)
        ok = known == want
        bad += not ok
        print(f"{name:30} known={known!s:5} rows={len(rows):4} want={want!s:5} {'PASS' if ok else 'FAIL'}")
    return bad


def _parse_with(D, text):
    import tempfile
    old = D.OPS
    with tempfile.TemporaryDirectory() as t:
        open(os.path.join(t, "asks-ledger.md"), "w", encoding="utf-8").write(text)
        D.OPS = t
        try:
            return D.load_ledger()
        finally:
            D.OPS = old


def live():
    import dashboard as D
    rows, known = load_ledger_known(os.path.join(OPS, "asks-ledger.md"), lambda t: _parse_with(D, t))
    reg = D.load_jobs()
    u = debt_union(rows, known, register_debt_ids(reg), [])
    old = sum(r["debt"] for r in D.request_rows(reg))
    print(f"LIVE: ledger rows {len(rows)} known {known}; union {u[0]} ids {u[1]}; chip '{chip(u)}'; "
          f"requests line '{requests_line(u)}'; old Requests count {old} (old ids {[r['id'] for r in D.request_rows(reg) if r['debt']]})")


if __name__ == "__main__":
    sys.path.insert(0, OPS)
    import tempfile
    b = run_fixtures()
    with tempfile.TemporaryDirectory() as t:
        b += wiring_fixtures(t)
    live()
    print("ALL PASS" if not b else f"{b} FAIL")
    sys.exit(1 if b else 0)
