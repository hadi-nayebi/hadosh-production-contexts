"""Mutants of the sketch: each must make at least one fixture FAIL."""
import re, sys, os, io, contextlib, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sketch_debt_union as S
sys.path.insert(0, S.OPS)
orig = {k: getattr(S, k) for k in ("ledger_identity", "norm_id", "request_jobs", "register_debt_ids", "debt_union", "requests_line", "chip", "LIVE")}
def m_unanchored(row):
    m = re.search(r"\b[HD]\d+\b", row.get("evidence") or ""); return m.group(0) if m else f"ledger#{row['n']}"
def m_nocase(s): return str(s).strip()
def m_no_reqside(reg):
    out = {}
    for j in reg.get("jobs", []):
        for rid in set(S._split(j.get("request")) + S._split(j.get("requests"))): out.setdefault(rid, []).append(j)
    return out
def m_no_requests_field(reg):
    out = {}
    for j in reg.get("jobs", []):
        for rid in S._split(j.get("request")): out.setdefault(rid, []).append(j)
    for r in reg.get("requests", []):
        for jid in r.get("jobs") or []:
            jj = [x for x in reg["jobs"] if x["id"] == jid]; out.setdefault(S.norm_id(r["id"]), []).extend(jj)
    return out
def m_error_ok(reg):
    if reg is None: return None
    r = dict(reg); r.pop("error", None); return orig["register_debt_ids"](r)
def m_known_ignores_drift(led, lk, ids, drift=()):
    c, a, b, d = orig["debt_union"](led, lk, ids, drift or []); return (c if (lk and ids is not None) else None), a, b, d
def m_ledger_only_line(u):
    c, _, reg, lonly = u
    return "Debt ?" if c is None else ("every request has a job" if not reg else f"{len(reg)} request(s) with no job")
def m_none_is_zero(u): return "Debt none" if not u[0] else f"Debt {u[0]}"
MUT = [("unanchored regex", "ledger_identity", m_unanchored), ("no case norm", "norm_id", m_nocase),
       ("no request.jobs link", "request_jobs", m_no_reqside), ("no job.requests link", "request_jobs", m_no_requests_field),
       ("error register read as known", "register_debt_ids", m_error_ok), ("drift None ignored", "debt_union", m_known_ignores_drift),
       ("requests line register-only", "requests_line", m_ledger_only_line), ("None chip reads none", "chip", m_none_is_zero),
       ("superseded counted live", "LIVE", ("running", "scheduled", "done", "code-done", "held", "superseded"))]
surv = 0
for name, attr, val in MUT:
    for k, v in orig.items(): setattr(S, k, v)
    setattr(S, attr, val)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): bad = S.run_fixtures()
    fails = [l.split()[0] for l in buf.getvalue().splitlines() if " FAIL" in l and "PASS" not in l.split("(old")[0][-6:]]
    print(f"{name:32} fixtures failing: {bad:2} {fails[:6]}")
    surv += bad == 0
print("ALL MUTANTS KILLED" if not surv else f"{surv} SURVIVORS")
sys.exit(1 if surv else 0)
