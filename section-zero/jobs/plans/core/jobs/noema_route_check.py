#!/usr/bin/env python3
"""noema_route_check.py -- C476: nothing waits on Noema as a person.

Hadi 2026-12-19 16:42: "it's going to be only on you running everything.
Including the reviews." Noema stopped; Ravi runs everything through side
chats and independent non-maker workers. This gate fails when work is
still ROUTED to Noema as owner:

  * an open ask of kind NOEMA, or whose text assigns/waits on her;
  * an enabled (non-runonce) cron body that instructs discussing with,
    waiting for, messaging, or counting her as a reviewing/working side,
    or that still offers NOEMA as an ask kind;
  * a census file still counting her workers as pending capacity;
  * a non-terminal job instance whose owner/assignee/held-on field
    names her (--instances, off by default: 1k+ files).

Lane-B copies labelled side=noema / -noema- in instance ids are NOT
routing: Ravi lanes A/B run both copies, so those labels stay. Historical
citations (Noema n-####), negations ("Noema stopped", "nothing waits on
Noema", "never NOEMA") and removal instructions ("reassign Noema-owned
X to Ravi") are not routing either. Evaluation is per clause, so a
historical citation in one clause cannot hide routing in the next.

Exit 0 clean, 1 findings (each printed), 2 unreadable input.
`--line` one-line form for wakeup reports. `--selftest` planted cases.
Wired into supervision_check.py (the ops check every sprint wake runs).
"""
import glob
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
CRONS = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/crons")

# A clause is exempt when it only records history, negation, the lane-B
# label, or an instruction to REMOVE Noema routing.
EXEMPT = [
    r"noema (has )?stopped", r"nothing (waits|is routed|routes)[^.]*noema",
    r"never noema", r"not (wait|waiting|routed)[^.]*noema",
    r"no queue waits on noema", r"notes? to noema.{0,20}not work",
    r"not work:[^.]*noema", r"side\s*=\s*noema", r"-noema-",
    r"noema (copy|copies)\b", r"noema-[a-z]*\d", r"noema n-\d+",
    r"\(noema [^)]*n-\d+", r"agreed with noema n-\d+",
    r"(reassign|remove|delete|close|reject)[^.]*noema-owned",
    r"noema-owned[^.]*(reassign|to ravi|absorbed)",
    r"kinds?[^.]*never noema", r"ravi.only[^.]*noema (stopped|has stopped)",
]
# A clause routes work to Noema as a person when it matches any of these.
ROUTING = [
    (r"\bkind\b[^.]*\bnoema\b", "NOEMA offered as an ask kind"),
    (r"mint\|worker\|noema|worker\|noema\|", "NOEMA offered as an ask kind"),
    (r"discuss (with|this with) noema", "discuss with Noema"),
    (r"agreed with noema(?!\s*n-\d)", "agreement with Noema required"),
    (r"noema'?s (list|view|opinion|approval|review|sign-?off|stamp)",
     "Noema's view/list/review awaited"),
    (r"noema (reviewing|owns|owned|pending)\b", "Noema as owner/reviewer"),
    (r"noema-owned (gap|review|ask|item|work)", "Noema-owned work"),
    (r"\bboth leads\b", "both leads (Noema is one of them)"),
    (r"inbox_ravi", "inbox note written to Noema"),
    (r"noema side\b", "Noema side counted as capacity"),
    (r"\(ravi, noema\)|ravi (and|vs\.?|/) noema (worker|review|side)",
     "Noema counted as a working side"),
    (r"wait(ing|s)? (on|for) noema", "waiting on Noema"),
    (r"(ask|send|route|assign|message|escalate)[^.]{0,40}\bto noema\b",
     "work sent to Noema"),
    (r"ask noema to", "ask Noema to act"),
    (r"noema (must|should|will|needs to|to) "
     r"(review|fix|run|stamp|approve|check|sign)", "Noema to act"),
    (r"if she needs|message her directly|never message her",
     "live channel to Noema assumed"),
    (r"noema note id sent", "report expects a note sent to Noema"),
    (r"stuck[^.]*noema view", "stuck on Noema view"),
]
EXEMPT_RE = [re.compile(p, re.I) for p in EXEMPT]
ROUTING_RE = [(re.compile(p, re.I), why) for p, why in ROUTING]


def clauses(text):
    return [c.strip() for c in re.split(r"[.;\n]", text) if c.strip()]


def clause_findings(text):
    """[(why, clause)] for routing clauses in one text blob."""
    out = []
    for c in clauses(text):
        if "noema" not in c.lower() and "both leads" not in c.lower() \
                and "inbox_ravi" not in c.lower() \
                and "message her" not in c.lower() \
                and "if she needs" not in c.lower():
            continue
        if any(r.search(c) for r in EXEMPT_RE):
            continue
        for r, why in ROUTING_RE:
            if r.search(c):
                out.append((why, c[:160]))
                break
    return out


ASK_WHY = {"waiting on Noema", "work sent to Noema", "ask Noema to act",
           "Noema to act", "Noema as owner/reviewer",
           "Noema-owned work"}


def scan_asks(path):
    adds, closed = {}, set()
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("ev") == "add":
                adds[r["id"]] = r
            elif r.get("ev") in ("close", "reject"):
                closed.add(r["id"])
    out = []
    for aid, a in sorted(adds.items()):
        if aid in closed:
            continue
        if a.get("kind") == "NOEMA":
            out.append(f"ask {aid}: open NOEMA-kind ask routes to Noema "
                       f"({a.get('what', '')[:100]})")
            continue
        # An ask's owner is its kind; text flags only explicit routing
        # to her (a WORKER ask mentioning "both leads" is Ravi-owned).
        for why, c in clause_findings(a.get("what", "")):
            if why not in ASK_WHY:
                continue
            out.append(f"ask {aid}: {why} ({c})")
    return out


def scan_crons(crons_dir):
    out = []
    for p in sorted(glob.glob(os.path.join(crons_dir, "**", "*.md"),
                              recursive=True)):
        if os.sep + "runonce" + os.sep in p:
            continue  # past one-shots never fire again
        text = open(p, errors="replace").read()
        if not re.search(r"^enabled:\s*true", text, re.M):
            continue  # disabled body routes nothing
        for why, c in clause_findings(text):
            out.append(f"cron {os.path.basename(p)}: {why} ({c})")
    return out


def scan_census(path):
    if not os.path.exists(path):
        return []
    try:
        c = json.load(open(path))
    except Exception as e:
        return [f"census {os.path.basename(path)}: unreadable ({e})"]
    if c.get("stopped"):
        return []
    total = c.get("total", 0)
    working = sum(w.get("count", 0) for w in c.get("workers", []))
    if total or working:
        return [f"census {os.path.basename(path)}: still counts Noema "
                f"capacity total={total} working={working} "
                f"(mark stopped/0; Ravi runs everything)"]
    return []


TERMINAL = {"DONE", "REJECTED", "INVALIDATED", "SUPERSEDED", "SKIPPED",
            "WITHDRAWN", "RETIRED", "PARKED", "DUPLICATE"}


def scan_instances(instances_dir):
    out = []
    for p in sorted(glob.glob(os.path.join(instances_dir, "*.md"))):
        text = open(p, errors="replace").read(3000)
        lc = re.search(r"^lifecycle:\s*(\S+)", text, re.M)
        if lc and lc.group(1) in TERMINAL:
            continue
        for field in ("owner", "assigned_to", "held_on", "waiting_on",
                      "reviewer"):
            m = re.search(rf"^{field}:\s*(.+)$", text, re.M)
            if m and re.search(r"\bnoema\b", m.group(1), re.I):
                out.append(f"instance {os.path.basename(p)}: {field}="
                           f"{m.group(1).strip()[:60]} routes to Noema")
    return out


def scan(plans=PLANS, crons=CRONS, instances=False):
    out = []
    out += scan_asks(os.path.join(plans, "hq", "asks.jsonl"))
    out += scan_crons(crons)
    out += scan_census(os.path.join(plans, "hq", "census", "noema.json"))
    if instances:
        out += scan_instances(os.path.join(plans, "job_instances"))
    return out


def selftest():
    with tempfile.TemporaryDirectory() as d:
        plans = os.path.join(d, "plans")
        os.makedirs(os.path.join(plans, "hq", "census"))
        crons = os.path.join(d, "crons", "minutely")
        os.makedirs(crons)
        asks = os.path.join(plans, "hq", "asks.jsonl")
        census = os.path.join(plans, "hq", "census", "noema.json")
        cron = os.path.join(crons, "x__interval@5m.md")

        def write(ask_rows, cron_text, census_obj):
            with open(asks, "w") as f:
                for r in ask_rows:
                    f.write(json.dumps(r) + "\n")
            open(cron, "w").write(cron_text)
            json.dump(census_obj, open(census, "w"))

        bad_asks = [
            {"ev": "add", "id": "A-1", "kind": "NOEMA", "what": "review U9"},
            {"ev": "add", "id": "A-2", "kind": "WORKER",
             "what": "wait for Noema to stamp the pair"},
            {"ev": "add", "id": "A-3", "kind": "WORKER",
             "what": "REG43-noema copy can cross-review once side stamp "
                     "lands; nothing waits on Noema"},
            {"ev": "add", "id": "A-4", "kind": "NOEMA", "what": "old"},
            {"ev": "reject", "id": "A-4", "why": "Noema stopped"},
        ]
        bad_cron = ("---\nenabled: true\n---\nDISCUSS WITH NOEMA first. "
                    "KIND = MINT | WORKER | NOEMA | LANE. "
                    "Historical: agreed with Noema n-2217. "
                    "Noema stopped 2026-12-19; nothing is routed to Noema "
                    "in the new body; side=noema copies stay lane B.")
        write(bad_asks, bad_cron, {"total": 1, "workers": [{"count": 1}]})
        got = scan(plans, os.path.join(d, "crons"))
        text = "\n".join(got)
        for needle in ("A-1", "A-2", "discuss with Noema",
                       "NOEMA offered as an ask kind", "census"):
            assert needle in text, (needle, got)
        assert "A-3" not in text and "A-4" not in text, got
        assert "n-2217" not in text, got

        good_cron = ("---\nenabled: true\n---\nNoema stopped 2026-12-19 "
                     "16:42; Ravi runs everything incl. reviews; kinds "
                     "MINT|WORKER|LANE|HADI only, never NOEMA; "
                     "side=noema copies are lane-B copies Ravi runs.")
        write([bad_asks[2]], good_cron,
              {"stopped": True, "total": 0, "workers": []})
        got = scan(plans, os.path.join(d, "crons"))
        assert got == [], got
        # disabled cron with routing text routes nothing
        write([], bad_cron.replace("enabled: true", "enabled: false"),
              {"stopped": True, "total": 0, "workers": []})
        assert scan(plans, os.path.join(d, "crons")) == []
    print("noema_route_check selftest PASS (planted NOEMA ask + waiting "
          "ask + discuss/NOEMA-kind cron + live census flagged; lane-B "
          "label, history, negation, disabled cron and stopped census "
          "clean)")
    return 0


def main(argv):
    if "--selftest" in argv or "selftest" in argv:
        return selftest()
    try:
        findings = scan(instances="--instances" in argv)
    except Exception as e:
        print(f"noema_route_check UNREADABLE: {e}")
        return 2
    if "--line" in argv:
        if findings:
            print(f"noema-route: {len(findings)} wait(s) on Noema — "
                  + "; ".join(findings[:3]))
        else:
            print("noema-route: clean (no ask/cron/census waits on Noema; "
                  "side=noema is lane B)")
    else:
        for f in findings:
            print(f"❌ {f}")
        print(f"noema_route_check: {len(findings)} finding(s)"
              if findings else
              "✅ noema_route_check clean: no open ask, enabled cron or "
              "census routes work to Noema (side=noema = lane B, stays)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
