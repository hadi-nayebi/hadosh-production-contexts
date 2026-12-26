"""SYS-DASH-DEBT-UNION-3 design sketch (redesign) (scratch only; no ops code edited).

Pure-Python model of the proposed ops/debt_rule.py, run on every design
fixture plus the live register/ledger. Prints a table; exit 1 on any
fixture mismatch. Old-behaviour columns reproduce today's dashboard.py
readers so each fixture shows whether the old code fails it.
"""
import json, os, re, sys

OPS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ---- ONE id token grammar, shared by the ledger identity and every link ----
# request ids in jobs.json: H<n> (74), D<n> (6), H82-84 (1 range id, opaque: see DESIGN §2.3)
ID_TOKEN = r"[HhDd]\d+(?:-\d+)?"
ID_RE = re.compile(r"^\s*\**\s*(" + ID_TOKEN + r")(?![\w-])")       # ledger: leading id only
TOKEN_RE = re.compile(ID_TOKEN + r"\Z")                                # link token: whole token
SEP = re.compile(r"[,;\s]+")                                           # one separator set for all links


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


# ---- ONE status classification, checked against the live register vocabulary ----
SERVES, NOT_SERVES = "serves", "not-serves"
# Every member of jobsdb.STATUSES, classified once. Reasons (DESIGN §2.1):
#   scheduled/held/running/waiting_blender_admission: a job exists and is on its way
#   code-done/done: the work was built / delivered for the ask (done = delivered)
#   superseded: replaced; serves nothing by itself (its successor carries the link)
STATUS_CLASS = {"scheduled": SERVES, "held": SERVES, "running": SERVES,
                "waiting_blender_admission": SERVES, "code-done": SERVES, "done": SERVES,
                "superseded": NOT_SERVES}


def classification_problems(statuses):
    """Names every register status without a class and every class for a status the
    register no longer has. Empty list = complete. debt_rule raises at import if not."""
    return ([f"status {s!r} in jobsdb.STATUSES has no debt class" for s in statuses if s not in STATUS_CLASS]
            + [f"debt class for {s!r} which jobsdb.STATUSES does not hold" for s in STATUS_CLASS if s not in statuses])


# request status is free text in the register (live: absent 74, done 4, running 3)
REQ_CLOSED = {"done"}
REQ_OPEN = {None, "running"}


def _tokens(v, where, problems, kind):
    """One grammar for every link value: None | str (split on , ; whitespace) | list of str.
    Anything else, and any token the grammar refuses, is reported by name -- never dropped."""
    if v is None:
        return []
    if isinstance(v, str):
        items = [v]
    elif isinstance(v, (list, tuple)):
        items = list(v)
    else:
        problems.append(f"{where}: {kind} value {v!r} is not a string or list")
        return []
    out = []
    for it in items:
        if not isinstance(it, str):
            problems.append(f"{where}: non-string {kind} entry {it!r}")
            continue
        for t in SEP.split(it.strip()):
            if not t:
                continue
            if kind == "request" and not TOKEN_RE.match(t):
                problems.append(f"{where}: unparsed request token {t!r}")
                continue
            out.append(norm_id(t) if kind == "request" else t)
    return out


def register_debt(reg):
    """{'ids': set|None, 'fatal': [...], 'problems': [...]}.
    fatal (source unknown -> 'Debt ?'): register missing/error, request without id,
    job status outside the classification. problems (reported by name, count stays
    known, can only over-count): unparsed/non-string/dangling/unknown link tokens,
    unknown request status."""
    if reg is None:
        return dict(ids=None, fatal=["register not found"], problems=[])
    if reg.get("error"):
        return dict(ids=None, fatal=[f"register unreadable ({reg['error']})"], problems=[])
    fatal, problems = [], []
    jobs = reg.get("jobs", []) or []
    reqs = reg.get("requests", []) or []
    req_ids = []
    for i, r in enumerate(reqs):
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r.get("id").strip():
            fatal.append(f"request #{i} has no id")
            continue
        req_ids.append(norm_id(r["id"]))
    by_job = {}
    for i, j in enumerate(jobs):
        if not isinstance(j, dict) or not j.get("id"):
            fatal.append(f"job #{i} has no id")
            continue
        if j.get("status") not in STATUS_CLASS:
            fatal.append(f"job {j['id']}: status {j.get('status')!r} has no debt class")
        by_job[j["id"]] = j
    if fatal:
        return dict(ids=None, fatal=fatal, problems=problems)
    known = set(req_ids)
    serving = {}                                  # request id -> set(job ids) that serve it
    for jid, j in by_job.items():
        for k in ("request", "requests"):
            for rid in _tokens(j.get(k), f"job {jid}.{k}", problems, "request"):
                if rid not in known:
                    problems.append(f"job {jid}.{k}: cites {rid}, no such request")
                    continue
                if STATUS_CLASS[j["status"]] == SERVES:
                    serving.setdefault(rid, set()).add(jid)
    for r in reqs:
        rid = norm_id(r["id"])
        for jid in _tokens(r.get("jobs"), f"request {rid}.jobs", problems, "job"):
            if jid not in by_job:
                problems.append(f"request {rid}.jobs: unknown job {jid!r}")
                continue
            if STATUS_CLASS[by_job[jid]["status"]] == SERVES:
                serving.setdefault(rid, set()).add(jid)
    ids = set()
    for r in reqs:
        rid, st = norm_id(r["id"]), r.get("status")
        if st not in REQ_CLOSED | REQ_OPEN:
            problems.append(f"request {rid}: status {st!r} unknown, read as open")
        if st in REQ_CLOSED or "duplicate_of" in r:   # duplicate_of: request_dup in the real build
            continue
        if not serving.get(rid):
            ids.add(rid)
    return dict(ids=ids, fatal=[], problems=problems)


def register_debt_ids(reg):
    return register_debt(reg)["ids"]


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


def work_title(u, ledger_known, reg_fatal, drift_known=True):
    """reg_fatal = register_debt(reg)['fatal'] (named reasons)."""
    c = u[0]
    if c is None:
        why = ((["ledger not found"] if not ledger_known else []) + list(reg_fatal)
               + (["drift unavailable"] if not drift_known else []))
        return f"Work debt: ? ({'; '.join(why)})"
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


# ---- old behaviour (dashboard.py today; old model only, not the rule) ----
OLD_LIVE = ("running", "scheduled", "done", "code-done", "held")


def _old_split(v):
    if v is None:
        return []
    parts = v.split(",") if isinstance(v, str) else list(v)
    return [norm_id(p) for p in parts if str(p).strip()]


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


# ---- round 3 (redesign) fixtures: status classification, link grammar, ids ----
PROB = {}   # fixture name -> substrings that must appear in register_debt problems/fatal


def F(name, led, lk, reg, drift, wc, wchip, wline, probs=()):
    FIX.append((name, led, lk, reg, drift, wc, wchip, wline))
    PROB[name] = list(probs)


F("F23 only job waiting_blender_admission serves", [], True,
  {"requests": [R("H9")], "jobs": [J("RD", "waiting_blender_admission", "H9")]}, [], 0, "Debt none", "every request has a job")
F("F24 space-separated 'H1 H2'", [], True, {"requests": [R("H1"), R("H2")], "jobs": [J("A", "running", "H1 H2")]}, [],
  0, "Debt none", "every request has a job")
F("F25 semicolon 'H1;h2'", [], True, {"requests": [R("H1"), R("H2")], "jobs": [J("A", "running", "H1;h2")]}, [],
  0, "Debt none", "every request has a job")
F("F26 list with non-string entry", [], True, {"requests": [R("H1")], "jobs": [J("A", "running", ["H1", 7])]}, [],
  0, "Debt none", "every request has a job", ["non-string request entry 7"])
F("F27 request.jobs given as string 'A, B'", [], True,
  {"requests": [R("H5", jobs="A, B")], "jobs": [J("A", "superseded"), J("B", "running")]}, [], 0, "Debt none", "every request has a job")
F("F28 request.jobs unknown job id", [], True, {"requests": [R("H5", jobs=["ZZ"])], "jobs": []}, [],
  1, "Debt 1", "1 request(s) with no job", ["unknown job 'ZZ'"])
F("F29 request without id -> unknown, named", [], True, {"requests": [{"text": "x"}], "jobs": []}, [],
  None, "Debt ?", "Debt ?", ["request #0 has no id"])
F("F30 member H83 of opaque range H82-84 -> dangling, named", [], True,
  {"requests": [R("H82-84")], "jobs": [J("A", "running", "H83")]}, [], 1, "Debt 1", "1 request(s) with no job",
  ["cites H83, no such request"])
F("F31 unparsed token 'H-152' named, request reads debt", [], True,
  {"requests": [R("H152")], "jobs": [J("A", "running", "H-152")]}, [], 1, "Debt 1", "1 request(s) with no job",
  ["unparsed request token 'H-152'"])
F("F32 job status outside classification -> unknown, named", [], True,
  {"requests": [R("H1")], "jobs": [J("A", "paused", "H1")]}, [], None, "Debt ?", "Debt ?", ["status 'paused' has no debt class"])
F("F33 unknown request status read open, named", [], True, {"requests": [R("H1", status="closed")], "jobs": []}, [],
  1, "Debt 1", "1 request(s) with no job", ["status 'closed' unknown"])
F("F34 job.request as dict -> named", [], True, {"requests": [R("H1")], "jobs": [J("A", "running", {"id": "H1"})]}, [],
  1, "Debt 1", "1 request(s) with no job", ["is not a string or list"])
F("F35 range id cited whole links", [], True, {"requests": [R("H82-84")], "jobs": [J("A", "done", "h82-84")]}, [],
  0, "Debt none", "every request has a job")
F("F36 request id not a string -> unknown, named", [], True, {"requests": [{"id": 152}], "jobs": []}, [],
  None, "Debt ?", "Debt ?", ["request #0 has no id"])


PROB["F1 17:50 shape: ledger 0 DEBT, reg H152 no job"] = ["job T.request: cites H148, no such request"]
F("F37 glued token 'H152x' named, not linked", [], True, {"requests": [R("H152")], "jobs": [J("A", "running", "H152x")]}, [],
  1, "Debt 1", "1 request(s) with no job", ["unparsed request token 'H152x'"])


def classification_fixtures():
    import jobsdb
    bad = 0
    cases = [("C1 live jobsdb.STATUSES fully classified", tuple(jobsdb.STATUSES), []),
             ("C2 new status added to register fails by name", tuple(jobsdb.STATUSES) + ("paused",), ["'paused' in jobsdb.STATUSES has no debt class"]),
             ("C3 status removed from register fails by name", tuple(s for s in jobsdb.STATUSES if s != "held"), ["debt class for 'held'"])]
    for name, sts, want in cases:
        p = classification_problems(sts)
        ok = (not p) if not want else all(any(w in x for x in p) for w in want)
        bad += not ok
        print(f"{name:52} problems={p} {'PASS' if ok else 'FAIL'}")
    only_superseded = [s for s, c in STATUS_CLASS.items() if c == NOT_SERVES] == ["superseded"]
    print(f"{'C4 superseded is the only not-serving status':52} {'PASS' if only_superseded else 'FAIL'}")
    return bad + (not only_superseded)


def problem_fixtures():
    bad = 0
    for name, led, lk, reg, drift, *_ in FIX:
        want = PROB.get(name, [])
        res = register_debt(reg)
        got = res["fatal"] + res["problems"]
        ok = all(any(w in g for g in got) for w in want) and (bool(want) or not res["problems"])
        if not ok:
            print(f"{name[:58]:58} problems={got} want={want} FAIL")
        bad += not ok
    print(f"problem names: {'PASS' if not bad else str(bad) + ' FAIL'}")
    return bad


def run_fixtures():
    bad = 0
    print(f"{'fixture':58} {'count':>5} {'chip':10} {'requests line':40} old_chip   old_req   ok")
    for name, led, lk, reg, drift, wc, wchip, wline in FIX:
        u = debt_union(led, lk, register_debt_ids(reg), drift)
        ok = u[0] == wc and chip(u) == wchip and requests_line(u) == wline
        oc = old_chip(led, lk)
        old_reg_debt = 0 if reg is None else sum(1 for r in reg.get("requests", [])
                                                  if not any(r.get("id") in _old_split(j.get("request")) and j.get("status") in OLD_LIVE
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
    res = register_debt(reg)
    u = debt_union(rows, known, res["ids"], [])
    old = sum(r["debt"] for r in D.request_rows(reg))
    print(f"LIVE: ledger rows {len(rows)} known {known}; union {u[0]} ids {u[1]}; chip '{chip(u)}'; "
          f"requests line '{requests_line(u)}'; fatal {res['fatal']}; problems {len(res['problems'])} {res['problems'][:8]}; old Requests count {old} (old ids {[r['id'] for r in D.request_rows(reg) if r['debt']]})")


if __name__ == "__main__":
    sys.path.insert(0, OPS)
    import tempfile
    b = run_fixtures()
    b += problem_fixtures()
    b += classification_fixtures()
    import jobsdb
    assert not classification_problems(jobsdb.STATUSES), classification_problems(jobsdb.STATUSES)  # debt_rule import-time guard
    with tempfile.TemporaryDirectory() as t:
        b += wiring_fixtures(t)
    live()
    print("ALL PASS" if not b else f"{b} FAIL")
    sys.exit(1 if b else 0)
