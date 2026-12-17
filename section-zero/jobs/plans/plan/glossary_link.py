#!/usr/bin/env python3
"""glossary_link.py — failure -> glossary concept regression helper (suggest only).

Hadi 2026-12-16 19:59: "when you discover problems in your jobs failing or any other issues
investigate the gap glossary... and address those within that context. You have created that
context for a reason use it."

Given a job instance that went BLOCKED / REJECTED / KILLED, find the glossary concept of its
type (concept term == type_id, e.g. C407 OPS-LANE-RESPOND) and the concept its failure reason
touches (token match), and print the `glossary_tools.py set` line to run. It never edits
glossary.json: main or the spec-gap job applies the suggestion (T set keeps the evidence rules).

  glossary_link.py <instance-id|path> [...]     # suggest per failed instance
  glossary_link.py --since 2026-12-16T20:00     # every instance whose history moved to a
                                                # failure state at/after that UTC time
  glossary_link.py --selftest
Env GLINK_INSTANCES (instances dir) and ASKS_GLOSSARY (glossary path) override for tests.
"""
import os, re, sys, json, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PLANS, "hq"))
import asks  # noqa: E402  (shared glossary loader + closest())

FAIL = ("BLOCKED", "REJECTED", "KILLED")
# Infra failure (Noema n-2325 auto-regress plant): the run died of its environment,
# not of the concept's mechanism, so it must NOT downgrade a glossary concept.
# A concept failure (check/evidence/mechanism wrong) still suggests the regress.
# Numeric codes need HTTP-status context: a bare count ("512 assets missing",
# "403 panels unregistered") is a concept failure, not infra, and must still
# suggest the regress (objquest110 plant).
INFRA = re.compile(r"\b(timeout|timed out|quota|rate.?limit|network|dns|"
                   r"connection (refused|reset|error)|oom|out of memory|disk full|"
                   r"no space left|fetch failed|push failed|server error)\b"
                   r"|\b(?:http|status|code|error)[:# ]*(?:403|429|5\d\d)\b"
                   r"|\b(?:403|429|5\d\d)[ ]+(?:forbidden|too many requests|bad gateway|"
                   r"service unavailable|gateway timeout|internal server error)\b", re.I)
HIST = re.compile(r"^- (\d{4}-\d\d-\d\dT[\d:]+)\S*\s+(\S+)->(BLOCKED|REJECTED|KILLED)\s*(.*)$")


def inst_dir():
    return os.environ.get("GLINK_INSTANCES") or os.path.join(PLANS, "job_instances")


def path_of(x):
    if os.path.exists(x):
        return x
    p = os.path.join(inst_dir(), x if x.endswith(".md") else x + ".md")
    return p if os.path.exists(p) else None


def parse(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    fm = txt.split("\n---", 2)[0] if txt.startswith("---") else txt
    get = lambda k: (re.search(r"^%s:\s*(.*)$" % k, fm, re.M) or [None, ""])[1].strip().strip("'\"")
    fails, skip = [], False
    for l in txt.splitlines():
        if re.match(r"^[A-Za-z_]+:", l):
            skip = l.startswith(("reverted_history:", "reverted_reviews:"))  # undone moves never count
        m = None if skip else HIST.match(l)
        if m:
            fails.append(m.groups())
    return {"iid": os.path.basename(path)[:-3], "type": get("type_id"), "lifecycle": get("lifecycle"),
            "held_on": get("held_on"), "fails": fails}


def concept_by_term(term):
    for c in asks.concepts():
        if c.get("term") == term:
            return c
    # A-306: a renamed type matches its concept through aliases (C406
    # OPS-LANE-TLDR alias OPS-LANE-WAKEUP), never a NEW: proposal.
    for c in asks.concepts():
        if term and term in [a.strip() for a in re.split(r"[,;]", str(c.get("aliases") or "")) if a.strip()]:
            return c
    return None


def concept_by_id(cid):
    for c in asks.concepts():
        if c["id"] == cid:
            return c
    return None


def suggest(info):
    """Returns list of output lines for one instance."""
    out = []
    life = info["lifecycle"]
    last = info["fails"][-1] if info["fails"] else None
    if life not in FAIL and not last:
        return ["%s: lifecycle %s, no failure in history — nothing to link" % (info["iid"], life or "?")]
    state = life if life in FAIL else last[2]
    when = last[0] if last else "?"
    reason = (last[3] if last else "") or info["held_on"] or "(no reason recorded)"
    reason = re.sub(r"\s+", " ", reason)[:160]
    ev = "%s %s %s: %s" % (info["iid"], state, when, reason)
    tc = concept_by_term(info["type"])
    targets = []
    if tc:
        targets.append(("type", tc))
    else:
        out.append("%s: type %s has NO glossary concept — propose NEW:%s (asks.py --concept NEW:%s)" % (
            info["iid"], info["type"] or "?", info["type"], info["type"]))
    near = asks.closest(reason, 1)
    if near and (not tc or near[0][1] != tc["id"]):
        rc = concept_by_id(near[0][1])
        if rc:
            targets.append(("reason", rc))
    if INFRA.search(reason):
        for why, c in targets:
            out.append("%s [%s\u2192%s] infra failure \u2014 no downgrade; cite only: --concept %s \u00b7 %s" % (
                c["id"], why, c.get("term"), c["id"], ev))
        return out
    for why, c in targets:
        st = c.get("status")
        if st == "IMPLEMENTED":
            out.append("%s [%s→%s] python3 plan/glossary_tools.py set %s PARTIAL %s" % (
                c["id"], why, c.get("term"), c["id"], json.dumps("regressed: " + ev)))
        else:
            out.append("%s [%s→%s] already %s — no status move; cite in finding/ask: --concept %s · %s" % (
                c["id"], why, c.get("term"), st, c["id"], ev))
    return out


def scan_since(iso):
    hits = []
    d = inst_dir()
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".md"):
            continue
        info = parse(os.path.join(d, fn))
        if any(f[0] >= iso for f in info["fails"]):
            hits.append(info)
    return hits


def selftest():
    base = os.path.expanduser("~/workspace/scratch")
    d = tempfile.mkdtemp(dir=base if os.path.isdir(base) else None)
    gp = os.path.join(d, "glossary.json")
    json.dump({"concepts": [
        {"id": "C407", "term": "OPS-LANE-RESPOND", "status": "PARTIAL", "aliases": "", "definition": "side-chat reviews"},
        {"id": "C375", "term": "ASSET-ADOPT", "status": "IMPLEMENTED", "aliases": "", "definition": "register asset"},
        {"id": "C201", "term": "Pusher", "status": "IMPLEMENTED", "aliases": "", "definition": "push queue merge conflict"},
        {"id": "C406", "term": "OPS-LANE-TLDR", "status": "PARTIAL", "aliases": "OPS-LANE-WAKEUP", "definition": "side-chat wake"},
    ]}, open(gp, "w"))
    os.environ["ASKS_GLOSSARY"], os.environ["GLINK_INSTANCES"] = gp, d
    asks._GL.clear()

    def mk(name, typ, life, hist):
        open(os.path.join(d, name + ".md"), "w").write(
            "---\ntype_id: %s\nlifecycle: %s\nheld_on: ''\n---\nrun_history:\n%s\n" % (typ, life, hist))

    mk("ASSET-ADOPT-U7T-ravi-R6", "ASSET-ADOPT", "BLOCKED",
       "- 2026-12-17T00:30:00+00:00 CLAIMED->BLOCKED evidence REF.md cites basename only")
    mk("OPS-LANE-RESPOND-X-ravi-R1", "OPS-LANE-RESPOND", "REJECTED",
       "- 2026-12-17T00:10:00+00:00 SUBMITTED->REJECTED push queue merge conflict lost seal")
    mk("NEWTYPE-U1-ravi-R1", "NEWTYPE", "KILLED", "- 2026-12-16T10:00:00+00:00 CLAIMED->KILLED timeout")
    open(os.path.join(d, "PDF-X-ravi-R1.md"), "w").write(
        "---\ntype_id: ASSET-ADOPT\nlifecycle: SUBMITTED\n---\nrun_history:\n- 2026-12-17T00:05:00+00:00 CLAIMED->SUBMITTED ok\n"
        "reverted_history:\n- 2026-12-17T00:06:00+00:00 CLAIMED->KILLED kill race\nkill_reverted: x\n")
    mk("ASSET-ADOPT-U6T-ravi-R5", "ASSET-ADOPT", "DONE", "- 2026-12-17T00:20:00+00:00 SUBMITTED->DONE ok")
    mk("ASSET-ADOPT-U8T-ravi-R1", "ASSET-ADOPT", "KILLED",
       "- 2026-12-17T00:40:00+00:00 CLAIMED->KILLED timeout: github quota 403 rate limit")
    mk("ASSET-ADOPT-U9T-ravi-R1", "ASSET-ADOPT", "REJECTED",
       "- 2026-12-17T00:41:00+00:00 SUBMITTED->REJECTED register check failed: asset path not in registry")
    mk("ASSET-ADOPT-U10T-ravi-R1", "ASSET-ADOPT", "REJECTED",
       "- 2026-12-17T00:42:00+00:00 SUBMITTED->REJECTED register check failed: 512 assets missing from registry")
    mk("ASSET-ADOPT-U11T-ravi-R1", "ASSET-ADOPT", "KILLED",
       "- 2026-12-17T00:43:00+00:00 CLAIMED->KILLED github HTTP 503 service unavailable")
    ok = fail = 0

    def check(n, c):
        nonlocal ok, fail
        ok, fail = (ok + 1, fail) if c else (ok, fail + 1)
        if not c:
            print("FAIL", n)

    a = suggest(parse(path_of("ASSET-ADOPT-U7T-ravi-R6")))
    check("IMPLEMENTED type concept -> set PARTIAL suggested", any("set C375 PARTIAL" in l and "BLOCKED" in l for l in a))
    b = suggest(parse(path_of("OPS-LANE-RESPOND-X-ravi-R1")))
    check("PARTIAL type concept -> no move, cite", any(l.startswith("C407") and "already PARTIAL" in l for l in b))
    check("reason concept found and regressed", any("set C201 PARTIAL" in l for l in b))
    c = suggest(parse(path_of("NEWTYPE-U1-ravi-R1")))
    check("type without concept -> NEW proposal", any("propose NEW:NEWTYPE" in l for l in c))
    mk("OPS-LANE-WAKEUP-ravi-R3", "OPS-LANE-WAKEUP", "REJECTED", "- 2026-12-16T09:12:00+00:00 SUBMITTED->REJECTED lane mismatch")
    w = suggest(parse(path_of("OPS-LANE-WAKEUP-ravi-R3")))
    check("renamed type matches concept by alias, no NEW (A-306)",
          not any("propose NEW:OPS-LANE-WAKEUP" in l for l in w) and any(l.startswith("C406") for l in w))
    e = suggest(parse(path_of("ASSET-ADOPT-U6T-ravi-R5")))
    check("DONE instance not linked", "nothing to link" in e[0])
    s = [i["iid"] for i in scan_since("2026-12-17T00:00")]
    check("since scan picks recent failures only", s == ["ASSET-ADOPT-U10T-ravi-R1", "ASSET-ADOPT-U11T-ravi-R1", "ASSET-ADOPT-U7T-ravi-R6", "ASSET-ADOPT-U8T-ravi-R1", "ASSET-ADOPT-U9T-ravi-R1", "OPS-LANE-RESPOND-X-ravi-R1"])
    check("reverted kill not linked", "nothing to link" in suggest(parse(path_of("PDF-X-ravi-R1")))[0])
    infra = suggest(parse(path_of("ASSET-ADOPT-U8T-ravi-R1")))
    check("infra failure does not downgrade IMPLEMENTED concept",
          any("infra failure" in l and "no downgrade" in l for l in infra)
          and not any("set C375 PARTIAL" in l for l in infra))
    concept_fail = suggest(parse(path_of("ASSET-ADOPT-U9T-ravi-R1")))
    check("concept failure downgrades IMPLEMENTED concept",
          any("set C375 PARTIAL" in l for l in concept_fail))
    check("bare 512 count is concept failure, downgrades",
          any("set C375 PARTIAL" in l for l in suggest(parse(path_of("ASSET-ADOPT-U10T-ravi-R1")))))
    check("HTTP 503 status is infra, no downgrade",
          any("infra failure" in l for l in suggest(parse(path_of("ASSET-ADOPT-U11T-ravi-R1"))))
          and not any("set C375 PARTIAL" in l for l in suggest(parse(path_of("ASSET-ADOPT-U11T-ravi-R1")))))
    check("suggest never writes glossary", json.load(open(gp))["concepts"][1]["status"] == "IMPLEMENTED")
    del os.environ["ASKS_GLOSSARY"], os.environ["GLINK_INSTANCES"]
    asks._GL.clear()
    print("SELFTEST %s %d/%d" % ("PASS" if not fail else "FAIL", ok, ok + fail))
    return 0 if not fail else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    if argv[0] == "--selftest":
        return selftest()
    if argv[0] == "--since":
        infos = scan_since(argv[1])
        if not infos:
            print("no failures since", argv[1])
    else:
        infos = []
        for x in argv:
            p = path_of(x)
            if not p:
                print("%s: instance not found" % x); continue
            infos.append(parse(p))
    for i in infos:
        for line in suggest(i):
            print(line)
    if infos:
        print("# suggest only: confirm no later pass supersedes the failure, then main/spec-gap runs the set line")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
