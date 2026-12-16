#!/usr/bin/env python3
"""OPS-LANE-RESPOND v11 response binding (Noema r8 owner fix, dev1504).

  resp_bind_check.py TLDR RESP            write-time binding (before the resp commit queues)
  resp_bind_check.py TLDR RESP --landed   re-check after landing (sprint / scoring a landed pair)
  resp_bind_check.py --selftest           planted pass/fail cases

r8-2 (a-line done bound to something landed): `a<k>: done queued` and
`a<k>: done deadbeefdead` both sealed in v10. v11 done cites the jobcommit
job id that carried the action: `a<k>: done queued <JOBID>` while the queue
drains, `a<k>: done <JOBID>` once landed. Bare `queued` and bare shas refuse.
The resp's own action (team/HQ/resp commit) cites the resp's own job id, so
write-time cannot require the ledger entry yet (queued is not landed); the
--landed re-check requires every done JOBID in plans/jobs/ledger/*.json, so a
fake id refuses deterministically on the sprint's re-check.
r8-4 (step 5 communication bound): the resp carries exactly one each of
  team_post: plans/hq/team_ravi/<file>.md   file exists, kind: end-of-run,
                                            from: <lane>, re/body names the TLDR stem
  hq_pointer: <id>                          id exists in plans/hq/HQ.json and that
                                            message names the TLDR stem
  voice_note: <name>.mp3                    shape only: the mp3 is a side-chat
                                            attachment outside the git tree, so
                                            existence is heard by the lead/sprint,
                                            never proven here (stated, not hidden)
Paths resolve from the jobs root (plans/...) or the plans root (hq/...).
"""
import glob, json, os, re, sys, tempfile

JOBID = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+")
A_DONE = re.compile(r"done (?:queued )?(\S+)")


def _resolve(path, roots):
    cands = [path]
    if path.startswith("plans/"):
        cands.append(path[len("plans/"):])
    else:
        cands.append("plans/" + path)
    for root in roots:
        for c in cands:
            p = os.path.join(root, c) if root else c
            if os.path.isfile(p):
                return p
    return None


def _roots(resp_path):
    # resp ancestors first (the materialized pair's own tree), cwd last:
    # a same-named file in the cwd tree must not shadow the pair's tree.
    roots = []
    d = os.path.dirname(os.path.abspath(resp_path))
    for _ in range(6):
        roots.append(d)
        d = os.path.dirname(d)
    roots.append("")
    return roots


def _one(lines, key):
    return [x[len(key) + 2:].strip() for x in lines if x.startswith(key + ": ")]


def check(tldr_path, resp_path, landed=False, ledger_dir=None, hq_path=None):
    errs = []
    t = open(tldr_path).read()
    r = open(resp_path).read()
    L = r.splitlines()
    roots = _roots(resp_path)
    stem = os.path.basename(tldr_path)
    stem = stem[:-3] if stem.endswith(".md") else stem
    lane_m = re.match(r"\[LANE RESPONSE\] (\S+) [0-9]{4}$", L[0]) if L else None
    lane = lane_m.group(1) if lane_m else ""

    # --- a-lines (r8-2) ---
    acts = re.findall(r"^([0-9]+)\. ", t.split("\nactions:\n", 1)[1], re.M) if "\nactions:\n" in t else []
    none_acts = "actions: none" in t.splitlines()
    alines = [x for x in L if re.match(r"a[0-9]+: ", x)]
    jobids = []
    if none_acts:
        if alines:
            errs.append(f"a-lines present but TLDR actions: none ({len(alines)})")
    elif len(alines) != len(acts) or not acts:
        errs.append(f"a-line count {len(alines)} != TLDR actions {len(acts)}")
    else:
        for i, line in enumerate(alines):
            body = line[len(f"a{i + 1}: "):] if line.startswith(f"a{i + 1}: ") else None
            if body is None:
                errs.append(f"a-line {i + 1} out of order: {line!r}")
            elif body.startswith("routed "):
                if len(body[len("routed "):].strip()) < 3:
                    errs.append(f"a-line {i + 1} routed with no destination: {line!r}")
            else:
                m = A_DONE.fullmatch(body)
                jid = m.group(1) if m else ""
                # TLDR- ids keep their documented families (TLDR-HHMM, TLDR-B/P HHMM);
                # an invented TLDR-X family is not a job id (lane_pair_check plant).
                bad_tldr = jid.startswith("TLDR-") and not re.fullmatch(r"TLDR-[BP]?[0-9]{4}[a-z]?", jid)
                if not m or bad_tldr or not JOBID.fullmatch(jid) or not any(c.isdigit() for c in jid):
                    errs.append(f"a-line {i + 1} done not bound to a jobcommit job id "
                                f"(want 'done queued <JOBID>' or 'done <JOBID>'; bare queued/sha refuse): {line!r}")
                else:
                    jobids.append(m.group(1))
    if landed and jobids:
        ldir = ledger_dir or _resolve_dir("plans/jobs/ledger", roots) or _resolve_dir("jobs/ledger", roots)
        if not ldir:
            errs.append("landed re-check: plans/jobs/ledger not found from resp path or cwd")
        else:
            blob = ""
            for f in glob.glob(os.path.join(ldir, "*.json")):
                try:
                    blob += open(f, errors="replace").read()
                except OSError:
                    pass
            for jid in jobids:
                if f'"{jid}"' not in blob:
                    errs.append(f"done {jid} not in plans/jobs/ledger (queued never landed, or fake id)")

    # --- step 5 communication (r8-4) ---
    tp = _one(L, "team_post")
    if len(tp) != 1 or not re.fullmatch(r"(plans/)?hq/team_ravi/[A-Za-z0-9._-]+\.md", tp[0] if tp else ""):
        errs.append(f"need exactly one team_post: plans/hq/team_ravi/<file>.md line, got {tp}")
    else:
        p = _resolve(tp[0], roots)
        if p is None:
            errs.append(f"team_post file {tp[0]} not in tree")
        else:
            txt = open(p, errors="replace").read()
            if not re.search(r"^kind: end-of-run$", txt, re.M):
                errs.append(f"team_post {tp[0]} is not kind: end-of-run")
            want_from = "".join(c for c in lane.lower() if c.isalnum() or c == "-")
            if want_from and not re.search(rf"^from: {re.escape(want_from)}$", txt, re.M):
                errs.append(f"team_post {tp[0]} from: is not {want_from} (the responding lane)")
            if stem not in txt:
                errs.append(f"team_post {tp[0]} does not name the TLDR stem {stem} (post with --re {stem})")
    hq = _one(L, "hq_pointer")
    if len(hq) != 1 or not re.fullmatch(r"\S+", hq[0] if hq else ""):
        errs.append(f"need exactly one hq_pointer: <HQ.json message id> line, got {hq}")
    else:
        hp = hq_path or _resolve("plans/hq/HQ.json", roots)
        if hp is None:
            errs.append("hq_pointer unproven: plans/hq/HQ.json not found from resp path or cwd")
        else:
            try:
                msgs = json.load(open(hp)).get("messages", [])
            except Exception as e:
                msgs, errs = [], errs + [f"HQ.json unreadable: {e}"]
            hit = [m for m in msgs if isinstance(m, dict) and m.get("id") == hq[0]]
            if not hit:
                errs.append(f"hq_pointer {hq[0]} not in HQ.json")
            elif stem not in json.dumps(hit[0]):
                errs.append(f"hq_pointer {hq[0]} message does not name the TLDR stem {stem}")
    vn = _one(L, "voice_note")
    if len(vn) != 1 or not re.fullmatch(r"[A-Za-z0-9._-]+\.mp3", vn[0] if vn else ""):
        errs.append(f"need exactly one voice_note: <name>.mp3 line, got {vn}")
    return errs


def _resolve_dir(path, roots):
    for root in roots:
        p = os.path.join(root, path) if root else path
        if os.path.isdir(p):
            return p
    return None


def selftest():
    with tempfile.TemporaryDirectory() as d:
        lane_dir = os.path.join(d, "plans/hq/lane_tldr/Context")
        team_dir = os.path.join(d, "plans/hq/team_ravi")
        ledger = os.path.join(d, "plans/jobs/ledger")
        for x in (lane_dir, team_dir, ledger):
            os.makedirs(x)
        tldr = os.path.join(lane_dir, "20261216-1502.md")
        resp = os.path.join(lane_dir, "20261216-1502-resp.md")
        open(tldr, "w").write("[LANE TLDR]\npicked: X\ncommit: queued TLDR-1502\n\nactions:\n1. do a thing\n2. post team/HQ\n")
        open(os.path.join(team_dir, "context-20261216-1505__context__1505.md"), "w").write(
            "---\nid: context-20261216-1505\nfrom: context\nto: main\nkind: end-of-run\n"
            "re: 20261216-1502\nrows: -\nneeds_main: no\nat: x\n---\nContext 1502 accept.\n")
        open(os.path.join(d, "plans/hq/HQ.json"), "w").write(json.dumps({"messages": [
            {"id": "ctx-lane-20261216-1502-resp", "lane": "Context", "tldr": "20261216-1502",
             "resp": "plans/hq/lane_tldr/Context/20261216-1502-resp.md"}]}))
        open(os.path.join(ledger, "20261216-150624.json"), "w").write(
            json.dumps([{"job_id": "TLDR-1502", "files": ["hq/lane_tldr/Context/20261216-1502-resp.md"]}]))
        good = ("[LANE RESPONSE] Context 1505\nre: 20261216-1502\ndecision: accept\nflow: none\n"
                "a1: done queued TLDR-1502\na2: routed owner\n"
                "team_post: plans/hq/team_ravi/context-20261216-1505__context__1505.md\n"
                "hq_pointer: ctx-lane-20261216-1502-resp\n"
                "voice_note: ravi-20261216-1505-context.mp3\n")
        cases = [
            ("good pair, write-time", good, False, 0),
            ("good pair, landed re-check (job id in ledger)", good, True, 0),
            ("PLANT a1 done queued, no job id (r8-2)", good.replace("done queued TLDR-1502", "done queued"), False, 1),
            ("PLANT a1 done deadbeefdead, bare sha (r8-2)", good.replace("done queued TLDR-1502", "done deadbeefdead"), False, 1),
            ("PLANT fake job id passes write-time, refuses landed (r8-2)",
             good.replace("TLDR-1502", "FAKE-9999"), True, 1),
            ("PLANT no team post / HQ / voice lines (r8-4)",
             "".join(x for x in good.splitlines(True)
                     if not x.startswith(("team_post:", "hq_pointer:", "voice_note:"))), False, 1),
            ("PLANT hq_pointer id not in HQ.json (r8-4)",
             good.replace("ctx-lane-20261216-1502-resp", "ctx-lane-9999-resp"), False, 1),
            ("PLANT team_post file missing (r8-4)",
             good.replace("context-20261216-1505__context__1505.md", "context-9999__context__9999.md"), False, 1),
        ]
        bad = 0
        for name, text, landed, want in cases:
            open(resp, "w").write(text)
            errs = check(tldr, resp, landed=landed)
            got = 1 if errs else 0
            if got != want:
                bad += 1
                print(f"FAIL {name}: {errs}")
        print(f"resp_bind_check selftest {len(cases) - bad}/{len(cases)}")
        return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    args = [a for a in sys.argv[1:] if a != "--landed"]
    if len(args) != 2:
        sys.exit(__doc__)
    e = check(args[0], args[1], landed="--landed" in sys.argv)
    for x in e:
        print("REFUSE", x)
    if not e:
        print("resp-bind OK" + (" (landed)" if "--landed" in sys.argv else ""))
    sys.exit(1 if e else 0)
