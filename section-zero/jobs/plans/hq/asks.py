#!/usr/bin/env python3
"""asks.py — TLDR ASK ledger (Hadi 2026-12-16 17:56, D49; spec hq/ASK_CONTRACT.md).

Append-only event ledger hq/asks.jsonl. Every scheduled TLDR job turns problems it
cannot fix itself into asks for Ravi-main (MINT|WORKER|NOEMA|LANE|HADI), tagged with
the supervising responsibility that failed. Main closes an ask only with an action id.

  asks.py add --job J --kind K --resp R --what "..." --evidence "..." [--concept C110|NEW:<term>]
      -> A-<n>  (r-1315/n-2315: every ask names its glossary C-id or proposes
      NEW:<term>; missing/unknown concept WARNS in this phase, malformed refuses.
      Refuse-on-missing only after one clean cycle both sides.)
  asks.py seen --job J                  # one run of J happened (ages its asks)
  asks.py open --job J                  # open asks of J with age; REPEATED at >=2 runs
  asks.py close A-<n> <evidence>        # refuses empty / noted / verifying / will ...
  asks.py reject A-<n> "<why>"
  asks.py lens --job J --next           # rotate production>growth>communication>allocation>truth
  asks.py score                         # per RESP open/closed/repeated + median close minutes
  asks.py --selftest
Env ASKS_LEDGER overrides the ledger path (tests).
"""
import json, os, re, sys, statistics, tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ["MINT", "WORKER", "NOEMA", "LANE", "HADI"]
RESPS = ["production", "growth", "communication", "allocation", "truth"]
REPEAT_RUNS = 2
WEASEL = re.compile(r"^\s*(noted|verifying|verify|will\b|will do|todo|later|ack|acknowledged|ok|looking|checking|tbd|pending)", re.I)
CONCEPT = re.compile(r"^(C\d{3,4}|NEW:.{3,})$")
ACTION_ID = re.compile(r"([0-9a-f]{7,40}|[A-Z]+-\d{3,4}[a-z]?|r-\d+|n-\d+|[A-Z][A-Z0-9-]+-(ravi|noema)-[A-Za-z0-9]+|worker[:\s]\S+|[A-Za-z0-9_.\-/]+\.(md|py|json))")


def ledger():
    return os.environ.get("ASKS_LEDGER") or os.path.join(HERE, "asks.jsonl")


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load():
    p = ledger()
    if not os.path.exists(p):
        return []
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def append(ev):
    ev.setdefault("ts", now())
    with open(ledger(), "a") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    return ev


def state(events):
    asks, seen = {}, {}
    for i, e in enumerate(events):
        t = e.get("ev")
        if t == "add":
            asks[e["id"]] = dict(e, status="open", idx=i)
        elif t == "seen":
            seen.setdefault(e["job"], []).append(i)
        elif t in ("close", "reject") and e.get("id") in asks:
            asks[e["id"]].update(status="closed" if t == "close" else "rejected",
                                 closed_ts=e["ts"], closed_by=e.get("evidence") or e.get("why"))
    for a in asks.values():
        a["age_runs"] = sum(1 for i in seen.get(a["job"], []) if i > a["idx"])
    return asks


def mins(a, b=None):
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    t0 = datetime.strptime(a, fmt)
    t1 = datetime.strptime(b, fmt) if b else datetime.now(timezone.utc).replace(tzinfo=None)
    return round((t1 - t0).total_seconds() / 60)


def next_id(events):
    n = [int(e["id"][2:]) for e in events if e.get("ev") == "add"]
    return "A-%d" % (max(n) + 1 if n else 1)


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def known_concepts():
    """Glossary C-ids beside this file (../plan/glossary.json); empty if absent."""
    try:
        g = json.load(open(os.path.join(HERE, "..", "plan", "glossary.json")))
        return {c.get("id") for c in g.get("concepts", [])}
    except Exception:
        return set()


def cmd_add(job, kind, resp, what, evidence, concept=None):
    kind, resp = kind.upper(), resp.lower()
    if kind not in KINDS:
        raise SystemExit("REFUSED kind %s not in %s" % (kind, KINDS))
    if resp not in RESPS:
        raise SystemExit("REFUSED resp %s not in %s" % (resp, RESPS))
    if not what.strip() or not evidence.strip():
        raise SystemExit("REFUSED what and evidence are required")
    concept = (concept or "").strip() or None
    if concept and not CONCEPT.match(concept):
        raise SystemExit("REFUSED concept %r not C<nnn> or NEW:<term> (r-1315)" % concept)
    if not concept:
        print("WARN ask without --concept C<nnn>|NEW:<term>: glossary not consulted "
              "(r-1315 warn phase; refuse after one clean cycle)", file=sys.stderr)
    elif concept.startswith("C") and known_concepts() and concept not in known_concepts():
        print("WARN concept %s not in glossary.json (r-1315 warn phase)" % concept,
              file=sys.stderr)
    ev = load()
    for a in state(ev).values():
        if a["status"] == "open" and a["job"] == job and norm(a["what"]) == norm(what):
            return a["id"], False
    aid = next_id(ev)
    ev_add = {"ev": "add", "id": aid, "job": job, "kind": kind, "resp": resp,
              "what": what.strip(), "evidence": evidence.strip()}
    if concept:
        ev_add["concept"] = concept
    append(ev_add)
    return aid, True


def cmd_seen(job):
    append({"ev": "seen", "job": job})


def cmd_open(job):
    rows = []
    for a in sorted(state(load()).values(), key=lambda x: x["idx"]):
        if a["status"] == "open" and (job is None or a["job"] == job):
            rep = a["age_runs"] >= REPEAT_RUNS
            rows.append((a, rep))
    return rows


def fmt_open(a, rep):
    return "%s%s %s · %s · evidence: %s · flaw: %s · age %d runs / %dm" % (
        "🔴 REPEATED " if rep else "", a["id"], a["kind"],
        ("[%s] " % a["concept"] if a.get("concept") else "") + a["what"], a["evidence"],
        a["resp"], a["age_runs"], mins(a["ts"]))


def cmd_close(aid, evidence):
    if not evidence or not evidence.strip():
        raise SystemExit("REFUSED close needs action evidence (commit|instance|r-note|worker)")
    if WEASEL.search(evidence) or not ACTION_ID.search(evidence):
        raise SystemExit("REFUSED '%s' is not an action id (commit|instance|r-note|worker)" % evidence)
    st = state(load())
    if aid not in st:
        raise SystemExit("REFUSED unknown %s" % aid)
    if st[aid]["status"] != "open":
        raise SystemExit("REFUSED %s already %s" % (aid, st[aid]["status"]))
    append({"ev": "close", "id": aid, "evidence": evidence.strip()})


def cmd_reject(aid, why):
    if not why or len(why.strip()) < 8:
        raise SystemExit("REFUSED reject needs a reason")
    st = state(load())
    if aid not in st or st[aid]["status"] != "open":
        raise SystemExit("REFUSED %s not open" % aid)
    append({"ev": "reject", "id": aid, "why": why.strip()})


def cmd_lens(job):
    last = None
    for e in load():
        if e.get("ev") == "lens" and e.get("job") == job:
            last = e["resp"]
    nxt = RESPS[(RESPS.index(last) + 1) % len(RESPS)] if last in RESPS else RESPS[0]
    append({"ev": "lens", "job": job, "resp": nxt})
    return nxt


def cmd_score():
    st = state(load())
    out = {}
    for r in RESPS:
        xs = [a for a in st.values() if a["resp"] == r]
        cl = [mins(a["ts"], a["closed_ts"]) for a in xs if a["status"] == "closed"]
        out[r] = {"open": sum(a["status"] == "open" for a in xs),
                  "closed": len(cl),
                  "rejected": sum(a["status"] == "rejected" for a in xs),
                  "repeated": sum(a["status"] == "open" and a["age_runs"] >= REPEAT_RUNS for a in xs),
                  "median_close_min": statistics.median(cl) if cl else None}
    return out


def selftest():
    d = tempfile.mkdtemp(dir=os.path.expanduser("~/workspace/scratch") if os.path.isdir(os.path.expanduser("~/workspace/scratch")) else None)
    os.environ["ASKS_LEDGER"] = os.path.join(d, "asks.jsonl")
    ok = fail = 0

    def check(name, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("FAIL", name)

    def refuses(fn, *a):
        try:
            fn(*a)
            return False
        except SystemExit as e:
            return str(e).startswith("REFUSED")

    a1, new1 = cmd_add("sz-dashboard-30min", "MINT", "production", "mint PANEL R1 both sides", "PIPELINE.md prod 0/h")
    check("add returns A-1", a1 == "A-1" and new1)
    a2, new2 = cmd_add("sz-dashboard-30min", "mint", "production", "  Mint PANEL  R1 both sides ", "other")
    check("dedupe same job+what open", a2 == "A-1" and not new2)
    a3, _ = cmd_add("sz-tldr-5min", "MINT", "production", "mint PANEL R1 both sides", "x")
    check("same what other job is new", a3 == "A-2")
    check("bad kind refused", refuses(cmd_add, "j", "BUILD", "truth", "w", "e"))
    check("bad resp refused", refuses(cmd_add, "j", "MINT", "vibes", "w", "e"))
    check("empty evidence refused", refuses(cmd_add, "j", "MINT", "truth", "w", " "))
    cmd_seen("sz-dashboard-30min")
    r = dict((a["id"], rep) for a, rep in cmd_open("sz-dashboard-30min"))
    check("age 1 not repeated", r.get("A-1") is False)
    cmd_seen("sz-tldr-5min"); cmd_seen("sz-tldr-5min")
    r = dict((a["id"], rep) for a, rep in cmd_open("sz-dashboard-30min"))
    check("other job's runs don't age it", r.get("A-1") is False)
    cmd_seen("sz-dashboard-30min")
    r = dict((a["id"], rep) for a, rep in cmd_open("sz-dashboard-30min"))
    check("age 2 REPEATED", r.get("A-1") is True)
    check("A-2 repeated after 2 own runs", dict((a["id"], rep) for a, rep in cmd_open("sz-tldr-5min")).get("A-2") is True)
    check("close empty refused", refuses(cmd_close, "A-1", ""))
    check("close 'noted' refused", refuses(cmd_close, "A-1", "noted"))
    check("close 'verifying' refused", refuses(cmd_close, "A-1", "verifying it next run"))
    check("close 'will mint' refused", refuses(cmd_close, "A-1", "will mint it"))
    check("close no action id refused", refuses(cmd_close, "A-1", "done it"))
    check("close unknown refused", refuses(cmd_close, "A-99", "TLDR-1801t"))
    cmd_close("A-1", "PDF-PANEL-IMAGE-U4-ravi-R1 minted TLDR-1801t")
    check("closed not open", "A-1" not in [a["id"] for a, _ in cmd_open(None)])
    check("double close refused", refuses(cmd_close, "A-1", "TLDR-1801t"))
    a4, new4 = cmd_add("sz-dashboard-30min", "MINT", "production", "mint PANEL R1 both sides", "again")
    check("re-add after close is new id", a4 == "A-3" and new4)
    check("reject short reason refused", refuses(cmd_reject, "A-2", "no"))
    cmd_reject("A-2", "duplicate of A-1, same mint")
    check("rejected not open", "A-2" not in [a["id"] for a, _ in cmd_open(None)])
    cmd_close("A-3", "r-1252")
    seq = [cmd_lens("j1") for _ in range(6)]
    check("lens rotates all five then wraps", seq == RESPS + [RESPS[0]])
    check("lens per job", cmd_lens("j2") == "production")
    s = cmd_score()
    check("score production closed 2", s["production"]["closed"] == 2 and s["production"]["rejected"] == 1)
    check("score median numeric", s["production"]["median_close_min"] is not None)
    check("score empty resp", s["truth"] == {"open": 0, "closed": 0, "rejected": 0, "repeated": 0, "median_close_min": None})
    cmd_add("j3", "WORKER", "truth", "w1", "e"); cmd_seen("j3"); cmd_seen("j3")
    check("score repeated count", cmd_score()["truth"]["repeated"] == 1)
    a5, _ = cmd_add("j4", "WORKER", "truth", "review mark missing", "e", concept="C110")
    check("concept C-id stored", state(load())[a5].get("concept") == "C110")
    a6, _ = cmd_add("j4", "WORKER", "truth", "new thing", "e", concept="NEW:review-mark")
    check("concept NEW stored", state(load())[a6].get("concept") == "NEW:review-mark")
    check("bad concept refused", refuses(cmd_add, "j4", "WORKER", "truth", "w", "e", "lifecycle"))
    check("bare NEW refused", refuses(cmd_add, "j4", "WORKER", "truth", "w", "e", "NEW:"))
    a7, _ = cmd_add("j4", "WORKER", "truth", "no concept warn phase", "e")
    check("missing concept still adds (warn phase)", state(load())[a7].get("concept") is None)
    check("open fmt shows concept", "[C110]" in fmt_open(state(load())[a5], False))
    del os.environ["ASKS_LEDGER"]
    print("SELFTEST %s %d/%d" % ("PASS" if not fail else "FAIL", ok, ok + fail))
    return 0 if not fail else 1


def opt(args, name, default=None):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    if argv[0] == "--selftest":
        return selftest()
    c, a = argv[0], argv[1:]
    if c == "add":
        aid, new = cmd_add(opt(a, "--job", ""), opt(a, "--kind", ""), opt(a, "--resp", ""),
                           opt(a, "--what", ""), opt(a, "--evidence", ""),
                           concept=opt(a, "--concept"))
        print(aid if new else "%s (existing open ask, not re-added)" % aid)
    elif c == "seen":
        cmd_seen(opt(a, "--job") or sys.exit("--job required")); print("seen")
    elif c == "open":
        rows = cmd_open(opt(a, "--job"))
        for x, rep in rows:
            print(fmt_open(x, rep))
        if not rows:
            print("no open asks")
    elif c == "close":
        if len(a) < 1:
            raise SystemExit("usage: close A-<n> <evidence>")
        cmd_close(a[0], " ".join(a[1:])); print("closed", a[0])
    elif c == "reject":
        if len(a) < 1:
            raise SystemExit("usage: reject A-<n> <why>")
        cmd_reject(a[0], " ".join(a[1:])); print("rejected", a[0])
    elif c == "lens":
        print(cmd_lens(opt(a, "--job") or sys.exit("--job required")))
    elif c == "score":
        s = cmd_score()
        print("| resp | open | closed | rejected | repeated | median close min |")
        print("|---|---:|---:|---:|---:|---:|")
        for r in RESPS:
            v = s[r]
            print("| %s | %d | %d | %d | %d | %s |" % (r, v["open"], v["closed"], v["rejected"], v["repeated"],
                                                    "-" if v["median_close_min"] is None else v["median_close_min"]))
    else:
        print(__doc__); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
