#!/usr/bin/env python3
"""Deadline-mode gate (C450 / R-112 / A-616).

Hadi 2026-12-17 22:32: "Your core responsibility is to leave zero
bottlenecks... deliver on time"; 22:35: pause the report jobs until
23:30 while a delivery deadline runs. Until now that was prose plus a
one-off pause. This gate makes it mechanical:

  * An active delivery-deadline record lives in hq/DEADLINE.json
    ({"active": {"id","what","until","owner_job"} } or {"active": null}).
  * `check --job <cron-id>` at the TOP of a report job's run refuses
    (exit 1) while a deadline is active: competing report work pauses.
  * Minting, approving, pickup/running, review, cross-review, stars
    and landing are NEVER refused (C439 continuous mint-approve-
    release) -- not even on a malformed record. The deadline's owner
    job and delivery work itself are never refused either.
  * `queues` names the bottleneck queues (awaiting approval,
    claimable-unclaimed, running, waiting review, held) with counts
    and the oldest item in each, from plans/job_instances/*.md, so a
    deadline report names queues instead of saying "blocked".
  * An expired record is inactive. A malformed record refuses report
    jobs (fail closed, file named) and never touches protected work.

Usage:
  deadline_gate.py check --job <id> [--kind report|delivery|mint|
      approve|pickup|review|landing] [--record PATH] [--now ISO]
  deadline_gate.py set --what "..." --until <ISO> --owner-job <id>
      [--id DL-...] [--record PATH]
  deadline_gate.py clear [--record PATH]
  deadline_gate.py status [--record PATH] [--now ISO]
  deadline_gate.py queues [--instances DIR] [--strict]
  deadline_gate.py --selftest
Exit: 0 allow/clean, 1 refused (or queues --strict with a queue > 0),
2 usage / malformed record for a report job.
Hook: plans/hq/DEADLINE_MODE.md (exact line for report cron bodies).
"""
import argparse, datetime, glob, json, os, re, sys, tempfile

HQ = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RECORD = os.path.join(HQ, "DEADLINE.json")
DEFAULT_INSTANCES = os.path.join(os.path.dirname(HQ), "job_instances")

# Protected streams win over report patterns: never paused (C439).
PROTECTED = ("mint", "approve", "approval", "pickup", "lane", "sprint",
             "review", "xrev", "cross-review", "star", "landing",
             "pusher", "delivery", "deliver", "build", "pdf")
REPORT = ("manifesto", "dash", "dashboard", "storage", "teamwork",
          "deviation", "spec-gap", "audit", "report", "tldr",
          "snapshot", "liaison")
PROTECTED_KINDS = {"delivery", "mint", "approve", "pickup", "review",
                   "landing"}


def parse_iso(s):
    dt = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt


def classify(job, kind=None):
    if kind:
        return "protected" if kind in PROTECTED_KINDS else "report"
    j = (job or "").lower()
    if any(p in j for p in PROTECTED):
        return "protected"
    if any(p in j for p in REPORT):
        return "report"
    return "unknown"


def load_record(path):
    """Returns (active_dict_or_None, error_or_None). Missing = inactive."""
    if not os.path.isfile(path):
        return None, None
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return None, f"malformed deadline record {path}: {e}"
    active = data.get("active") if isinstance(data, dict) else None
    if not active:
        return None, None
    if not isinstance(active, dict) or not active.get("until"):
        return None, f"malformed deadline record {path}: active.until missing"
    try:
        parse_iso(active["until"])
    except Exception:
        return None, (f"malformed deadline record {path}: "
                      f"active.until not ISO: {active['until']!r}")
    return active, None


def check(job, kind=None, record=DEFAULT_RECORD, now=None):
    """Returns (exit_code, message)."""
    now = parse_iso(now) if now else datetime.datetime.now(
        datetime.timezone.utc)
    cls = classify(job, kind)
    active, err = load_record(record)
    if err:
        if cls == "protected":
            return 0, f"ALLOW {job} (protected stream; {err})"
        return 2, f"REFUSE {job}: {err} -- fix the record, then rerun"
    if not active or parse_iso(active["until"]) <= now:
        return 0, f"ALLOW {job}: no active delivery deadline"
    if cls == "protected":
        return 0, (f"ALLOW {job}: protected stream never pauses "
                   f"(deadline {active.get('id','?')} until {active['until']})")
    if job and job == active.get("owner_job"):
        return 0, f"ALLOW {job}: owns deadline {active.get('id','?')}"
    if cls == "unknown":
        return 0, (f"ALLOW {job}: UNKNOWN class -- flag it; deadline "
                   f"{active.get('id','?')} ({active.get('what','')}) "
                   f"until {active['until']} is active")
    return 1, (f"REFUSE {job}: competing report work pauses while "
               f"delivery deadline {active.get('id','?')} "
               f"({active.get('what','')}) runs until {active['until']} "
               f"(C450/R-112). Mint/approve/pickup/review/landing "
               f"continue; name bottleneck queues with: "
               f"deadline_gate.py queues")


QUEUE_OF = [
    ("waiting-review", {"SUBMITTED", "IN_REVIEW"}),
    ("running", {"CLAIMED", "RUNNING"}),
    ("claimable-unclaimed", {"CLAIMABLE"}),
    ("held", {"HELD", "BLOCKED"}),
    ("awaiting-approval", {"MINTED", "PENDING", "DRAFT"}),
]


def queues(instances=DEFAULT_INSTANCES):
    """Named bottleneck queues: {queue: [(age_key, instance_id), ...]}."""
    out = {name: [] for name, _ in QUEUE_OF}
    for path in sorted(glob.glob(os.path.join(instances, "*.md"))):
        try:
            head = open(path, encoding="utf-8", errors="ignore").read(30000)
        except OSError:
            continue
        # lifecycle governs; instance files also carry a type-level
        # `status: draft-for-review` earlier in the front matter.
        m = (re.search(r"^lifecycle:\s*\"?([A-Za-z_-]+)", head, re.M)
             or re.search(r"^status:\s*\"?([A-Za-z_-]+)", head, re.M))
        if not m:
            continue
        state = m.group(1).upper()
        for name, states in QUEUE_OF:
            if state in states:
                ts = re.search(r"^(?:held_since|submitted_at|claimed_at|minted_at|created_at|updated_at|created|updated):\s*['\"]?(20\d\d-\S+)",
                               head, re.M)
                iid = re.search(r"^(?:instance_id|id):\s*['\"]?([A-Za-z0-9_.\-]+)",
                                head, re.M)
                if ts:
                    when = ts.group(1).strip(chr(39) + chr(34))
                else:  # no stamp in file: file mtime is the age floor
                    when = datetime.datetime.fromtimestamp(
                        os.path.getmtime(path), datetime.timezone.utc
                    ).strftime("%Y-%m-%dT%H:%M:%SZ") + "(mtime)"
                out[name].append((when,
                                  iid.group(1) if iid else
                                  os.path.basename(path)[:-3]))
                break
    for name in out:
        out[name].sort()
    return out


def queues_lines(instances=DEFAULT_INSTANCES):
    q = queues(instances)
    lines = []
    for name, _ in QUEUE_OF:
        items = q[name]
        oldest = f", oldest {items[0][1]} since {items[0][0]}" if items else ""
        lines.append(f"BOTTLENECK {name}: {len(items)}{oldest}")
    return lines, sum(len(v) for v in q.values())


def selftest():
    n = 0
    def ok(cond, label):
        nonlocal n
        assert cond, label
        n += 1
    with tempfile.TemporaryDirectory() as d:
        rec = os.path.join(d, "DEADLINE.json")
        now = "2026-12-19T20:00:00+00:00"
        # no record -> report allowed
        ok(check("sz-manifesto-hourly", record=rec, now=now)[0] == 0,
           "no record allows report")
        # active deadline -> report refused, protected never refused
        json.dump({"active": {"id": "DL-1", "what": "U9 PDF to Hadi",
                              "until": "2026-12-19T23:30:00+00:00",
                              "owner_job": "sz-pdf-delivery"}},
                  open(rec, "w"))
        code, msg = check("sz-manifesto-hourly", record=rec, now=now)
        ok(code == 1 and "DL-1" in msg and "23:30" in msg,
           "active deadline refuses competing report, named")
        ok(check("sz-dash-refresh", record=rec, now=now)[0] == 1,
           "dashboard refused")
        for job in ("sz-mint", "sz-approve-pass2", "lane-pickup",
                    "sz-lane-wake", "cross-review", "pusher-landing"):
            ok(check(job, record=rec, now=now)[0] == 0,
               f"protected never pauses: {job}")
        ok(check("anything", kind="mint", record=rec, now=now)[0] == 0,
           "explicit mint kind allowed")
        ok(check("anything", kind="report", record=rec, now=now)[0] == 1,
           "explicit report kind refused")
        ok(check("sz-pdf-delivery", record=rec, now=now)[0] == 0,
           "deadline owner allowed")
        code, msg = check("sz-mystery", record=rec, now=now)
        ok(code == 0 and "UNKNOWN" in msg, "unknown allowed but flagged")
        # expired -> allowed
        ok(check("sz-manifesto-hourly", record=rec,
                 now="2026-12-20T00:00:00+00:00")[0] == 0,
           "expired deadline allows report")
        # malformed -> report fail-closed, protected untouched
        open(rec, "w").write("{not json")
        ok(check("sz-manifesto-hourly", record=rec, now=now)[0] == 2,
           "malformed record refuses report")
        ok(check("sz-mint", record=rec, now=now)[0] == 0,
           "malformed record never blocks minting")
        # queues: planted instances named with counts + oldest
        inst = os.path.join(d, "inst"); os.mkdir(inst)
        for iid, lc, ts in [("A-1", "SUBMITTED", "2026-12-19T10:00"),
                            ("A-2", "IN_REVIEW", "2026-12-19T09:00"),
                            ("B-1", "CLAIMABLE", "2026-12-19T11:00"),
                            ("C-1", "DONE", "2026-12-19T08:00")]:
            open(os.path.join(inst, "file-" + iid + ".md"), "w").write(
                f"---\nstatus: draft-for-review\ninstance_id: {iid}\n"
                f"lifecycle: {lc}\nsubmitted_at: {ts}\n---\n")
        lines, total = queues_lines(inst)
        ok(total == 3, "queues count open only")
        ok(any("waiting-review: 2" in l and "oldest A-2" in l
               for l in lines), "waiting-review named with oldest")
        ok(any("claimable-unclaimed: 1" in l for l in lines),
           "claimable queue named")
    print(f"deadline_gate selftest PASS {n}/{n} (planted deadline "
          f"refuses report, protected streams never pause, queues named)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("check", "set", "clear", "status", "queues"):
        p = sub.add_parser(name)
        p.add_argument("--record", default=DEFAULT_RECORD)
        p.add_argument("--now")
        if name == "check":
            p.add_argument("--job", required=True)
            p.add_argument("--kind")
        if name == "set":
            p.add_argument("--what", required=True)
            p.add_argument("--until", required=True)
            p.add_argument("--owner-job", required=True)
            p.add_argument("--id", default="DL-1")
        if name == "queues":
            p.add_argument("--instances", default=DEFAULT_INSTANCES)
            p.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd == "check":
        code, msg = check(a.job, a.kind, a.record, a.now)
        print(msg)
        return code
    if a.cmd == "set":
        if parse_iso(a.until) <= datetime.datetime.now(
                datetime.timezone.utc):
            print(f"REFUSE set: --until {a.until} is not in the future")
            return 2
        with open(a.record, "w") as f:
            json.dump({"active": {"id": a.id, "what": a.what,
                                  "until": a.until,
                                  "owner_job": a.owner_job}}, f, indent=1)
            f.write("\n")
        print(f"deadline {a.id} active until {a.until}: {a.what} "
              f"(report jobs refuse; mint/approve/pickup continue)")
        return 0
    if a.cmd == "clear":
        with open(a.record, "w") as f:
            json.dump({"active": None}, f, indent=1)
            f.write("\n")
        print("deadline cleared: report jobs allowed")
        return 0
    if a.cmd == "status":
        active, err = load_record(a.record)
        if err:
            print(err); return 2
        print(json.dumps({"active": active}, indent=1))
        return 0
    if a.cmd == "queues":
        lines, total = queues_lines(a.instances)
        print("\n".join(lines))
        return 1 if (a.strict and total) else 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
