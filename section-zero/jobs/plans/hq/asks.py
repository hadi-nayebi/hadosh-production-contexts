#!/usr/bin/env python3
"""asks.py — TLDR ASK ledger (Hadi 2026-12-16 17:56, D49; spec hq/ASK_CONTRACT.md).

Append-only event ledger hq/asks.jsonl. Every scheduled TLDR job turns problems it
cannot fix itself into asks for Ravi-main (MINT|WORKER|LANE|HADI; NOEMA refused since 2026-12-19 16:42, Noema stopped, Ravi runs everything), tagged with
the supervising responsibility that failed. Main closes an ask only with an action id.

  asks.py add --job J --kind K --resp R --what "..." --evidence "..." --concept C###|NEW:<term>  (required, strict)  -> A-<n>
  asks.py concept A-<n> C###|NEW:<term>  # append-only: tag an ask with its glossary concept
  asks.py suggest "<text>"              # 3 closest glossary concepts by token match
  asks.py backfill [--write]            # best concept for every open untagged ask
  asks.py seen --job J                  # one run of J happened (ages its asks)
  asks.py open --job J                  # open asks of J with age; REPEATED at >=2 runs
  asks.py close A-<n> <evidence>        # refuses empty / noted / verifying / will ...
  asks.py reject A-<n> "<why>"
  asks.py lens --job J --next           # rotate production>growth>communication>allocation>truth
  asks.py score                         # per RESP open/closed/repeated + median close minutes
  asks.py --selftest
Env ASKS_LEDGER overrides the ledger path (tests); ASKS_GLOSSARY the glossary path.

Glossary link (Hadi 2026-12-16 19:59: "investigate the gap glossary... and address those
within that context. You have created that context for a reason use it"): an ask names the
plan/glossary.json concept it touches. Strict mode (Noema n-2324/n-2325, Hadi 2026-12-16
20:16, r-1321): a missing or unknown C### REFUSES, naming the 3 closest concepts;
NEW:<term> is a valid tag (passes, and the stored NEW: tag queues the glossary add).
"""
import glob, json, os, re, subprocess, sys, statistics, tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ["MINT", "WORKER", "LANE", "HADI"]  # NOEMA removed C476: Noema stopped 2026-12-19 16:42, Ravi runs everything incl. reviews
RESPS = ["production", "growth", "communication", "allocation", "truth"]
REPEAT_RUNS = 2
WEASEL = re.compile(r"^\s*(noted|verifying|verify|will\b|will do|todo|later|ack|acknowledged|ok|looking|checking|tbd|pending)", re.I)
ACTION_ID = re.compile(r"([0-9a-f]{7,40}|[A-Z]+-\d{3,4}[a-z]?|r-\d+|n-\d+|[A-Z][A-Z0-9-]+-(ravi|noema)-[A-Za-z0-9]+|worker[:\s]\S+|[A-Za-z0-9_.\-/]+\.(md|py|json))")


def ledger():
    return os.environ.get("ASKS_LEDGER") or os.path.join(HERE, "asks.jsonl")


def glossary_path():
    return os.environ.get("ASKS_GLOSSARY") or os.path.join(HERE, "..", "plan", "glossary.json")


_GL = {}


def concepts():
    p = glossary_path()
    if p not in _GL:
        try:
            with open(p) as f:
                _GL[p] = json.load(f).get("concepts", [])
        except (OSError, ValueError):
            _GL[p] = []
    return _GL[p]


STOP = set("the a an and or of to in on for is are be by with at from as it its this that not no "
           "into than then via per same both side sides one two ravi noema main mint run runs".split())


def toks(s):
    return {w for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", (s or "").lower())
            if len(w) > 2 and w not in STOP and not w.isdigit()}


def closest(text, n=3):
    """Closest concepts: term/alias tokens weigh 3, definition 1, plus a bonus when the
    exact term (e.g. a type name) appears in the text."""
    t, low, out = toks(text), (text or "").lower(), []
    for c in concepts():
        if c.get("status") == "N-A":
            continue
        term = c.get("term", "")
        head = toks(term + " " + (c.get("aliases") or ""))
        sc = 3 * len(t & head) + len(t & toks(c.get("definition", "")))
        if term and len(term) > 4 and re.search(r"(?<![a-z0-9-])" + re.escape(term.lower()) + r"(?![a-z0-9-])", low):
            sc += 10
        if sc:
            out.append((sc, c["id"], term))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out[:n]


def check_concept(cid, text=""):
    """Returns (ok, refuse_line). Strict: missing/unknown refuses; NEW:<term> passes."""
    if cid and cid.startswith("NEW:") and len(cid) > 5:
        return True, ""
    ids = {c["id"]: c.get("term", "") for c in concepts()}
    if cid and cid in ids:
        return True, ""
    near = ", ".join("%s %s" % (i, t) for _, i, t in closest(text)) or "none"
    why = "unknown concept %s" % cid if cid else "no --concept"
    return False, "REFUSED %s; closest: %s (or NEW:<term>)" % (why, near)


def concept_term(cid):
    if not cid:
        return ""
    if cid.startswith("NEW:"):
        return cid
    for c in concepts():
        if c["id"] == cid:
            return "%s %s [%s]" % (cid, c.get("term", ""), c.get("status", ""))
    return cid + " (unknown)"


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
        elif t == "concept" and e.get("id") in asks:
            asks[e["id"]]["concept"] = e.get("concept")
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


def cmd_add(job, kind, resp, what, evidence, concept=None):
    kind, resp = kind.upper(), resp.lower()
    if kind == "NOEMA":
        raise SystemExit("REFUSED kind NOEMA: Noema stopped 2026-12-19 "
                         "16:42 (C476); route to a Ravi WORKER/LANE ask")
    if kind not in KINDS:
        raise SystemExit("REFUSED kind %s not in %s" % (kind, KINDS))
    if resp not in RESPS:
        raise SystemExit("REFUSED resp %s not in %s" % (resp, RESPS))
    if not what.strip() or not evidence.strip():
        raise SystemExit("REFUSED what and evidence are required")
    ok, refuse = check_concept(concept, what + " " + evidence)
    if not ok:
        raise SystemExit(refuse)
    ev = load()
    for a in state(ev).values():
        if a["status"] == "open" and a["job"] == job and norm(a["what"]) == norm(what):
            return a["id"], False
    aid = next_id(ev)
    rec = {"ev": "add", "id": aid, "job": job, "kind": kind, "resp": resp,
           "what": what.strip(), "evidence": evidence.strip()}
    rec["concept"] = concept
    if concept.startswith("NEW:"):
        print("NEW concept %s queued for glossary add" % concept, file=sys.stderr)
    append(rec)
    return aid, True


def cmd_concept(aid, cid):
    st = state(load())
    if aid not in st:
        raise SystemExit("REFUSED unknown %s" % aid)
    if not cid:
        raise SystemExit("REFUSED concept id required")
    ok, refuse = check_concept(cid, st[aid]["what"] + " " + st[aid]["evidence"])
    if not ok:
        raise SystemExit(refuse)
    if cid.startswith("NEW:"):
        print("NEW concept %s queued for glossary add" % cid, file=sys.stderr)
    if st[aid].get("concept") == cid:
        return False
    append({"ev": "concept", "id": aid, "concept": cid})
    return True


def cmd_backfill(write=False):
    rows = []
    for a, _ in cmd_open(None):
        if a.get("concept"):
            rows.append((a["id"], a["concept"], "kept", a["what"]))
            continue
        near = closest(a["what"] + " " + a["evidence"], 1)
        cid = near[0][1] if near else None
        if cid and write:
            append({"ev": "concept", "id": a["id"], "concept": cid, "by": "backfill"})
        rows.append((a["id"], cid, "backfill" if cid else "none", a["what"]))
    return rows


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
    return "%s%s %s · %s · evidence: %s · flaw: %s · concept: %s · age %d runs / %dm" % (
        "🔴 REPEATED " if rep else "", a["id"], a["kind"], a["what"], a["evidence"],
        a["resp"], concept_term(a.get("concept")) or "NONE", a["age_runs"], mins(a["ts"]))


def plans_root():
    return os.environ.get("ASKS_PLANS_ROOT") or os.path.join(HERE, "..")


def _queued_job_ids(root):
    """job_ids still sitting in the gitq queue (QUEUED, not landed). The pusher
    keeps an entry queued until its files verify in the landed tree
    (LANDED-VERIFY-1410), so presence here = not yet in git."""
    ids = set()
    for rel in ("context/gitq/QUEUE.jsonl", "context/gitq/INFLIGHT.jsonl"):
        try:
            with open(os.path.join(root, rel)) as f:
                for line in f:
                    try:
                        jid = json.loads(line).get("job_id")
                    except ValueError:
                        jid = None
                    if jid:
                        ids.add(jid)
        except OSError:
            pass
    return ids


def _queued_files(root):
    """rel path -> job_id for files in queued (not landed) gitq entries.
    GAPS-0236 (C418/A-203): a note/instance/path that exists only locally
    because its commit is still queued is not landed evidence."""
    out = {}
    for rel in ("context/gitq/QUEUE.jsonl", "context/gitq/INFLIGHT.jsonl"):
        try:
            with open(os.path.join(root, rel)) as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue
                    for fp in (e.get("files") or []) + (e.get("deletes") or []):
                        out.setdefault(fp, e.get("job_id") or "?")
        except OSError:
            pass
    return out


def _sha_known(root, sha):
    """True/False if the local mirror can judge, None if no mirror.
    No network: git cat-file on the pusher-synced mirror only."""
    repo = os.environ.get("ASKS_REPO") or os.path.join(root, "..", "..", "repo")
    if not os.path.isdir(os.path.join(repo, ".git")):
        return None
    try:
        r = subprocess.run(["git", "-C", repo, "cat-file", "-e", sha + "^{commit}"],
                           capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


def verify_evidence(evidence):
    """C418 gate (GAPS-2136): a close must cite an action id that EXISTS in the
    tree, not merely look like one. Verifiable: r-/n- note file, job instance
    file, a path under plans/, or a jobcommit id recorded in
    context/jobcommit.log. GAPS-0136 (A-92): queued is not landed — a cited
    jobcommit id still in the gitq queue refuses, even beside other tokens;
    in the log and drained from the queue = landed. GAPS-0236 (A-203): the
    same for the cited note/instance/path file itself when it sits in a
    queued entry's file list, and a cited sha must resolve as a commit in
    the local mirror. Returns (ok, detail)."""
    root = plans_root()
    queued = _queued_job_ids(root)
    qfiles = _queued_files(root)

    def queued_file(rel):
        jid = qfiles.get(rel)
        return ("%s still QUEUED in gitq (%s), not landed (queued != landed)" % (rel, jid)) if jid else None
    for tok in sorted(queued):  # literal id match: catches ENG-seal-<ts> forms too
        if re.search(r"\b" + re.escape(tok) + r"\b", evidence):
            return False, "%s still QUEUED in gitq, not landed (queued != landed)" % tok
    for sha in [t for t in re.findall(r"\b([0-9a-f]{7,40})\b", evidence)
                if any(c.isdigit() for c in t) and any(c in "abcdef" for c in t)]:
        if _sha_known(root, sha) is False:
            return False, "%s not a commit in the local mirror (invented or unfetched sha)" % sha
    for tok in re.findall(r"\b([rn]-\d+)\b", evidence):
        box = "inbox_ravi" if tok[0] == "r" else "inbox_noema"
        hits = glob.glob(os.path.join(root, "hq", box, tok + "*.md"))
        if hits:
            rel = os.path.relpath(sorted(hits)[0], root)
            q = queued_file(rel)
            if q:
                return False, q
            return True, tok + " note exists"
        return False, "%s has no note file in hq/%s" % (tok, box)
    for tok in re.findall(r"\b([A-Z][A-Z0-9]+(?:-[A-Z0-9]+)*-(?:ravi|noema)-[A-Za-z0-9]+)\b", evidence):
        if os.path.exists(os.path.join(root, "job_instances", tok + ".md")):
            q = queued_file(os.path.join("job_instances", tok + ".md"))
            if q:
                return False, q
            return True, tok + " instance exists"
        return False, "%s has no job_instances/%s.md" % (tok, tok)
    for tok in re.findall(r"([A-Za-z0-9_.\-/]+\.(?:md|py|json))\b", evidence):
        cand = tok[6:] if tok.startswith("plans/") else tok
        if os.path.exists(os.path.join(root, cand)) or os.path.exists(tok):
            q = queued_file(cand)
            if q:
                return False, q
            return True, tok + " exists"
    for tok in re.findall(r"\b([A-Z][A-Z0-9]*-\d{3,4}[a-z]?)\b", evidence):
        try:
            with open(os.path.join(root, "context/jobcommit.log")) as f:
                if re.search(r"\b" + re.escape(tok) + r"\b", f.read()):
                    return True, tok + " landed (in jobcommit.log, drained from gitq)"
        except OSError:
            pass
        return False, "%s not in jobcommit.log (invented?)" % tok
    shas = [t for t in re.findall(r"\b([0-9a-f]{7,40})\b", evidence)
            if any(c.isdigit() for c in t) and any(c in "abcdef" for c in t)]
    for sha in shas:
        known = _sha_known(root, sha)
        if known is True:
            return True, sha + " commit in local mirror"
        if known is False:
            return False, "%s not a commit in the local mirror (invented or unfetched sha)" % sha
        return False, "%s sha unverifiable (no local mirror)" % sha
    return False, "no verifiable action id (note|instance|path|jobcommit id|sha)"


def cmd_close(aid, evidence):
    if not evidence or not evidence.strip():
        raise SystemExit("REFUSED close needs action evidence (commit|instance|r-note|worker)")
    if WEASEL.search(evidence) or not ACTION_ID.search(evidence):
        raise SystemExit("REFUSED '%s' is not an action id (commit|instance|r-note|worker)" % evidence)
    ok, detail = verify_evidence(evidence)
    if not ok:
        raise SystemExit("REFUSED close evidence unverifiable: %s" % detail)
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
    gp = os.path.join(d, "glossary.json")
    with open(gp, "w") as f:
        json.dump({"concepts": [
            {"id": "C407", "term": "OPS-LANE-RESPOND", "status": "PARTIAL", "aliases": "",
             "definition": "Side-chat agent reviews every job its TLDR job did"},
            {"id": "C375", "term": "ASSET-ADOPT", "status": "PARTIAL", "aliases": "",
             "definition": "register an asset in the registry"},
            {"id": "C050", "term": "video.json", "status": "DESCRIBED-ONLY", "aliases": "",
             "definition": "root json of the video"},
            {"id": "C001", "term": "Section Zero", "status": "N-A", "aliases": "", "definition": "film review"}]}, f)
    os.environ["ASKS_GLOSSARY"] = gp
    os.environ["ASKS_PLANS_ROOT"] = d
    for rel in ("hq/inbox_ravi", "hq/inbox_noema", "job_instances", "context/gitq"):
        os.makedirs(os.path.join(d, rel), exist_ok=True)
    open(os.path.join(d, "hq/inbox_ravi/r-1252.md"), "w").write("note")
    open(os.path.join(d, "job_instances/PDF-PANEL-IMAGE-U4-ravi-R1.md"), "w").write("inst")
    open(os.path.join(d, "context/jobcommit.log"), "w").write("QUEUED TLDR-1801t x\n")
    # GAPS-0136 (C418/A-92): TLDR-1801t starts QUEUED in gitq, drains later
    open(os.path.join(d, "context/gitq/QUEUE.jsonl"), "w").write(
        json.dumps({"job_id": "TLDR-1801t", "files": []}) + "\n")
    _GL.clear()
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

    a1, new1 = cmd_add("sz-dashboard-30min", "MINT", "production", "mint PANEL R1 both sides", "PIPELINE.md prod 0/h", "C407")
    check("add returns A-1", a1 == "A-1" and new1)
    a2, new2 = cmd_add("sz-dashboard-30min", "mint", "production", "  Mint PANEL  R1 both sides ", "other", "C407")
    check("dedupe same job+what open", a2 == "A-1" and not new2)
    a3, _ = cmd_add("sz-tldr-5min", "MINT", "production", "mint PANEL R1 both sides", "x", "C407")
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
    check("close invented jobcommit id refused (C418)", refuses(cmd_close, "A-1", "MAIN-9999z"))
    check("close invented r-note refused (C418)", refuses(cmd_close, "A-1", "r-9999"))
    check("close invented instance refused (C418)", refuses(cmd_close, "A-1", "PDF-PANEL-IMAGE-U9-ravi-R9"))
    check("close worker-only refused (C418)", refuses(cmd_close, "A-1", "worker:abc123"))
    check("close citing QUEUED jobcommit id refused (C418/A-92)",
          refuses(cmd_close, "A-1", "TLDR-1801t"))
    check("queued id beside instance token still refused (C418/A-92)",
          refuses(cmd_close, "A-1", "PDF-PANEL-IMAGE-U4-ravi-R1 minted TLDR-1801t"))
    open(os.path.join(d, "context/gitq/QUEUE.jsonl"), "w").write("")  # pusher drained it = landed
    cmd_close("A-1", "PDF-PANEL-IMAGE-U4-ravi-R1 minted TLDR-1801t")
    check("closed not open", "A-1" not in [a["id"] for a, _ in cmd_open(None)])
    check("double close refused", refuses(cmd_close, "A-1", "TLDR-1801t"))
    a4, new4 = cmd_add("sz-dashboard-30min", "MINT", "production", "mint PANEL R1 both sides", "again", "C407")
    check("re-add after close is new id", a4 == "A-3" and new4)
    check("reject short reason refused", refuses(cmd_reject, "A-2", "no"))
    cmd_reject("A-2", "duplicate of A-1, same mint")
    check("rejected not open", "A-2" not in [a["id"] for a, _ in cmd_open(None)])
    cmd_close("A-3", "r-1252")
    # GAPS-0236 (C418/A-203): queued note/instance/path + invented sha refuse
    a7, _ = cmd_add("j5", "WORKER", "growth", "queued evidence gate", "e", "C407")
    open(os.path.join(d, "hq/inbox_ravi/r-7777.md"), "w").write("queued note")
    open(os.path.join(d, "context/gitq/QUEUE.jsonl"), "w").write(
        json.dumps({"job_id": "GAPS-0236x", "files": ["hq/inbox_ravi/r-7777.md",
                    "job_instances/PDF-PANEL-IMAGE-U4-ravi-R1.md"]}) + "\n")
    check("close citing QUEUED note refused (C418/A-203)", refuses(cmd_close, a7, "r-7777"))
    check("close citing QUEUED instance refused (C418/A-203)",
          refuses(cmd_close, a7, "PDF-PANEL-IMAGE-U4-ravi-R1"))
    check("close citing QUEUED path refused (C418/A-203)",
          refuses(cmd_close, a7, "hq/inbox_ravi/r-7777.md"))
    open(os.path.join(d, "context/gitq/QUEUE.jsonl"), "w").write("")  # drained = landed
    check("drained note passes verify (C418/A-203)", verify_evidence("r-7777")[0])
    os.environ["ASKS_REPO"] = os.path.join(d, "repo2")
    subprocess.run(["git", "init", "-q", os.path.join(d, "repo2")], capture_output=True)
    check("invented sha beside valid note refused (C418/A-203)",
          not verify_evidence("r-7777 landed deadbeef123")[0])
    del os.environ["ASKS_REPO"]
    os.environ["ASKS_REPO"] = os.path.join(d, "no-repo")
    check("close citing sha with no mirror refused (C418/A-203)",
          refuses(cmd_close, a7, "landed abc1234def"))
    try:
        subprocess.run(["git", "init", "-q", os.path.join(d, "repo")], check=True, capture_output=True)
        subprocess.run(["git", "-C", os.path.join(d, "repo"), "-c", "user.email=t@t",
                        "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "x"],
                       check=True, capture_output=True)
        real = subprocess.run(["git", "-C", os.path.join(d, "repo"), "rev-parse", "--short=9", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        os.environ["ASKS_REPO"] = os.path.join(d, "repo")
        check("close citing invented sha refused (C418/A-203)",
              refuses(cmd_close, a7, "landed deadbeef123"))
        cmd_close(a7, "landed " + real)
        check("close citing real sha passes (C418/A-203)",
              a7 not in [a["id"] for a, _ in cmd_open(None)])
    except (OSError, subprocess.CalledProcessError):
        cmd_close(a7, "r-7777")
    del os.environ["ASKS_REPO"]
    seq = [cmd_lens("j1") for _ in range(6)]
    check("lens rotates all five then wraps", seq == RESPS + [RESPS[0]])
    check("lens per job", cmd_lens("j2") == "production")
    s = cmd_score()
    check("score production closed 2", s["production"]["closed"] == 2 and s["production"]["rejected"] == 1)
    check("score median numeric", s["production"]["median_close_min"] is not None)
    check("score empty resp", s["truth"] == {"open": 0, "closed": 0, "rejected": 0, "repeated": 0, "median_close_min": None})
    cmd_add("j3", "WORKER", "truth", "w1", "e", "C407"); cmd_seen("j3"); cmd_seen("j3")
    check("score repeated count", cmd_score()["truth"]["repeated"] == 1)
    # glossary link (Hadi 19:59)
    ok1, w1 = check_concept("C407")
    check("valid concept ok, no refuse", ok1 and w1 == "")
    ok2, w2 = check_concept("C999", "OPS-LANE-RESPOND review stamp missing")
    check("bad id refuses with closest", not ok2 and w2.startswith("REFUSED unknown concept C999") and "C407" in w2)
    ok3, w3 = check_concept("NEW:review-mark-on-instance")
    check("NEW:<term> ok", ok3 and w3 == "")
    check("NEW: bare refused as ok", not check_concept("NEW:")[0])
    near = closest("remint ASSET-ADOPT R6 evidence registry path")
    check("closest lists exact type first", near and near[0][1] == "C375")
    check("closest skips N-A", all(i != "C001" for _, i, _ in closest("Section Zero film review")))
    a5, _ = cmd_add("j4", "MINT", "truth", "responder left no OPS-LANE-RESPOND stamp", "lane resp 1942", "C407")
    check("add stores concept", state(load())[a5].get("concept") == "C407")
    check("add missing concept refused (strict)", refuses(cmd_add, "j4", "MINT", "production", "remint ASSET-ADOPT R6 registry", "blocked"))
    check("add unknown C999 refused (strict)", refuses(cmd_add, "j4", "MINT", "production", "remint ASSET-ADOPT R6 registry", "blocked", "C999"))
    a_new, _ = cmd_add("j4", "MINT", "truth", "brand new gap", "seen", "NEW:brand-new-gap")
    check("add NEW:<term> passes + queues", state(load())[a_new].get("concept") == "NEW:brand-new-gap")
    check("concept unknown C999 refused (strict)", refuses(cmd_concept, a5, "C999"))
    check("concept NEW:<term> passes", cmd_concept(a_new, "NEW:other-gap") and state(load())[a_new]["concept"] == "NEW:other-gap")
    append({"ev": "add", "id": "A-900", "job": "j4", "kind": "MINT", "resp": "production",
            "what": "remint ASSET-ADOPT R6 registry", "evidence": "blocked"})
    a6 = "A-900"
    check("legacy untagged ask present for backfill", a6 in state(load()))
    bf = dict((r[0], r[1]) for r in cmd_backfill(write=True))
    check("backfill maps untagged ask", bf.get(a6) == "C375" and state(load())[a6].get("concept") == "C375")
    check("backfill keeps tagged", bf.get(a5) == "C407")
    check("concept retag appends event", cmd_concept(a6, "C050") and state(load())[a6]["concept"] == "C050")
    check("concept unknown ask refused", refuses(cmd_concept, "A-999", "C050"))
    check("open line shows concept", "concept: C050 video.json" in fmt_open(state(load())[a6], False))
    del os.environ["ASKS_PLANS_ROOT"]
    del os.environ["ASKS_GLOSSARY"]
    _GL.clear()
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
                           opt(a, "--what", ""), opt(a, "--evidence", ""), opt(a, "--concept"))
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
    elif c == "concept":
        if len(a) < 2:
            raise SystemExit("usage: concept A-<n> C###|NEW:<term>")
        print("tagged" if cmd_concept(a[0], a[1]) else "unchanged", a[0], a[1])
    elif c == "suggest":
        for sc, i, t in closest(" ".join(a)):
            print("%s %s (score %d)" % (i, t, sc))
    elif c == "backfill":
        for aid, cid, how, what in cmd_backfill("--write" in a):
            print("%s -> %s (%s) · %s" % (aid, concept_term(cid) or "NONE", how, what[:90]))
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
