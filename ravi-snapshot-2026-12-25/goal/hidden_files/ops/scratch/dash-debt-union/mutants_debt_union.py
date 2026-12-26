"""Mutants of the round-3 sketch: each must make at least one fixture / classification / problem check FAIL."""
import re, sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sketch_debt_union as S
sys.path.insert(0, S.OPS)
NAMES = ("ledger_identity", "norm_id", "register_debt", "register_debt_ids", "debt_union", "requests_line", "chip",
         "STATUS_CLASS", "SEP", "TOKEN_RE", "_tokens", "classification_problems", "REQ_CLOSED")
orig = {k: getattr(S, k) for k in NAMES}


def run_all():
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        try:
            bad = S.run_fixtures() + S.problem_fixtures() + S.classification_fixtures()
        except Exception as e:          # a crash is a kill too (named)
            return 1, [f"CRASH {type(e).__name__}: {e}"]
    fails = [l[:40] for l in buf.getvalue().splitlines() if "FAIL" in l.split("(old")[0]]
    return bad, fails


def m_unanchored(row):
    m = re.search(r"\b[HD]\d+\b", row.get("evidence") or ""); return m.group(0) if m else f"ledger#{row['n']}"


def m_nocase(s): return str(s).strip()


def wrap_reg(fn):
    def reg(r):
        res = fn(r); return res
    return reg


def m_hand_list():                                    # round-2 cause: hand list without waiting_blender_admission
    d = dict(orig["STATUS_CLASS"]); d.pop("waiting_blender_admission"); return d


def m_default_serves():                               # silent default: new statuses auto-serve
    class D(dict):
        def __contains__(self, k): return True
        def __getitem__(self, k): return dict.get(self, k, S.SERVES)
    return D(orig["STATUS_CLASS"])


def m_superseded_serves():
    d = dict(orig["STATUS_CLASS"]); d["superseded"] = S.SERVES; return d


def m_drop_unparsed(v, where, problems, kind):        # silently unlink bad tokens
    return orig["_tokens"](v, where, [], kind)


def m_no_reqside(reg):
    if reg is None or reg.get("error"): return orig["register_debt"](reg)
    r = {"requests": [{k: v for k, v in q.items() if k != "jobs"} if isinstance(q, dict) else q for q in reg.get("requests", [])],
         "jobs": reg.get("jobs", [])}
    return orig["register_debt"](r)


def m_keyerror(reg):                                  # request without id crashes like round 2
    if reg is not None and not reg.get("error"):
        for r in reg.get("requests", []): r["id"]
    return orig["register_debt"](reg)


def m_noid_skipped(reg):                              # request without id silently skipped, count stays known
    if reg is None or reg.get("error"): return orig["register_debt"](reg)
    r = dict(reg); r["requests"] = [q for q in reg.get("requests", []) if isinstance(q, dict) and isinstance(q.get("id"), str)]
    return orig["register_debt"](r)


def m_range_expand(v, where, problems, kind):          # range H82-84 expanded into members
    out = []
    for t in orig["_tokens"](v, where, problems, kind):
        m = re.fullmatch(r"([HD])(\d+)-(\d+)", t) if kind == "request" else None
        out += [f"{m.group(1)}{n}" for n in range(int(m.group(2)), int(m.group(3)) + 1)] if m else [t]
    return out


def m_classification_ok(statuses): return []


def m_error_ok(reg):
    if reg is None: return orig["register_debt"](reg)
    r = dict(reg); r.pop("error", None); return orig["register_debt"](r)


def m_ledger_only_line(u):
    c, _, reg, lonly = u
    return "Debt ?" if c is None else ("every request has a job" if not reg else f"{len(reg)} request(s) with no job")


def m_none_is_zero(u): return "Debt none" if not u[0] else f"Debt {u[0]}"


MUT = [("unanchored regex", "ledger_identity", m_unanchored), ("no case norm", "norm_id", m_nocase),
       ("hand status list w/o waiting_blender_admission", "STATUS_CLASS", m_hand_list()),
       ("unclassified status defaults to serves", "STATUS_CLASS", m_default_serves()),
       ("superseded counted serving", "STATUS_CLASS", m_superseded_serves()),
       ("classification check always clean", "classification_problems", m_classification_ok),
       ("comma-only separator", "SEP", re.compile(r",")),
       ("bad tokens silently dropped", "_tokens", m_drop_unparsed),
       ("loose token grammar (search not whole)", "TOKEN_RE", re.compile(r"[HhDd]\d+")),
       ("range id expanded to members", "_tokens", m_range_expand),
       ("no request.jobs link", "register_debt", m_no_reqside),
       ("request without id -> KeyError", "register_debt", m_keyerror),
       ("request without id skipped silently", "register_debt", m_noid_skipped),
       ("error register read as known", "register_debt", m_error_ok),
       ("request 'done' not closing", "REQ_CLOSED", set()),
       ("requests line register-only", "requests_line", m_ledger_only_line),
       ("None chip reads none", "chip", m_none_is_zero)]
surv = 0
for name, attr, val in MUT:
    for k, v in orig.items(): setattr(S, k, v)
    setattr(S, attr, val)
    if attr == "register_debt":
        S.register_debt_ids = lambda reg, f=val: f(reg)["ids"]
    bad, fails = run_all()
    print(f"{name:48} failing: {bad:2} {fails[:3]}")
    surv += bad == 0
for k, v in orig.items(): setattr(S, k, v)
print("ALL MUTANTS KILLED" if not surv else f"{surv} SURVIVORS")
sys.exit(1 if surv else 0)
