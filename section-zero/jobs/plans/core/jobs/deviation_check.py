#!/usr/bin/env python3
"""Deviation-object consistency gate (objquest20, r-1293 flaw).

[scoring-by-grep] round-5 scoring searched for gate-shaped words and
missed the existing story-order gate, so C181 -- already closed in
files -- carried a focus slot for a whole round. The deviation
object lives in two truths at once: plan/DEVIATION_TOP10.md (the
merged 10, human table) and plan/deviation_queue.json (the refill
queue). Nothing checked they agree, that a DONE row had actually
left the 10, or that Hadi-gated concepts stayed excluded -- a closed
or gated concept could sit in the focus list while the queue said
otherwise, and re-ranking by reading one file scored the other.

This checker binds the two: exactly 10 sequential table rows, queue
head-10 equals the table's first-id-per-row in order (a paired row
C037/C066 binds by its first id), no duplicate queue ids, no
Hadi-gated id in table or queue, and no row whose status is DONE or
CLOSED (a closed concept must refill out, not hold a slot).
Consumer wiring into pipeline.py --check is owed the pipeline claim
holder (queueR313 pipeline-caughtup at land time); until then this
runs standalone and in the note that quotes a re-rank.

Exit 0 pass, 1 refuse (named), 2 usage.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*(C\d+(?:/C\d+)?)\b[^|]*\|.*\|\s*([^|]*)\|\s*$")
CID = re.compile(r"^C\d+$")


def verdict(plans):
    top_p = os.path.join(plans, "plan", "DEVIATION_TOP10.md")
    q_p = os.path.join(plans, "plan", "deviation_queue.json")
    try:
        top = open(top_p, encoding="utf-8").read()
    except OSError:
        return 1, "REFUSED plan/DEVIATION_TOP10.md absent -- deviation object invisible"
    try:
        q = json.loads(open(q_p, encoding="utf-8").read())
    except Exception:
        return 1, "REFUSED plan/deviation_queue.json absent/unparseable -- refill queue invisible"
    # objquest123 queue-object shape: a non-dict queue crashed verdict
    # with AttributeError instead of refusing, and hadi_gated_excluded
    # spelled as a bare string ("C200") was set()-split into chars
    # {'C','2','0'}, so a Hadi-gated concept sitting in the queue
    # passed as excluded -- excluded means excluded, in list form.
    if not isinstance(q, dict):
        return 1, "REFUSED plan/deviation_queue.json is not a JSON object -- refill queue shape invisible"
    rows = []
    for line in top.splitlines():
        m = ROW.match(line.strip())
        if m:
            rows.append((int(m.group(1)), m.group(2).split("/"), m.group(3).strip()))
    errs = []
    if len(rows) != 10:
        errs.append(f"top10 rows {len(rows)} != 10")
    if [r[0] for r in rows] != list(range(1, len(rows) + 1)):
        errs.append(f"top10 numbering {[r[0] for r in rows]} not sequential from 1")
    flat = [c for _, ids, _ in rows for c in ids]
    if len(flat) != len(set(flat)):
        errs.append("top10 duplicate concept id")
    for n, ids, status in rows:
        if re.match(r"(?i)(DONE|CLOSED)\b", status):
            errs.append(f"row {n} {'/'.join(ids)} status {status!r} -- closed concept "
                        "holds a focus slot; refill it out (scoring-by-grep class, r-1293)")
    queue = q.get("queue") or []
    if not isinstance(queue, list) or not queue or not all(isinstance(c, str) and CID.match(c) for c in queue):
        queue = queue if isinstance(queue, list) else []
        errs.append("queue empty or non-C-id entry")
    if len(queue) != len(set(queue)):
        errs.append("queue duplicate concept id")
    head = [ids[0] for _, ids, _ in rows]
    if queue[:len(head)] != head:
        errs.append(f"queue head {queue[:len(head)]} != top10 {head} -- two truths")
    gated_raw = q.get("hadi_gated_excluded")
    if gated_raw is None:
        gated_raw = []
    if not isinstance(gated_raw, list) or not all(
            isinstance(c, str) and CID.match(c) for c in gated_raw):
        errs.append("hadi_gated_excluded is not a list of C-ids -- gated set unreadable, exclusion cannot bind")
        gated = set()
    else:
        gated = set(gated_raw)
    leak = gated & (set(flat) | set(queue if isinstance(queue, list) else []))
    if leak:
        errs.append(f"hadi-gated {sorted(leak)} in top10/queue -- excluded means excluded")
    if not (isinstance(q.get("t"), str) and q["t"].strip()) or not (
            isinstance(q.get("source"), str) and q["source"].strip()):
        errs.append("queue missing t/source stamp -- unstamped re-rank cannot be quoted")
    # objquest30 headline binding: deviation N/M was quoted 252 in one
    # file and recomputed 253 from glossary (watchdog2118) -- the two
    # deviation truths must carry the same headline or neither is quoted.
    th = re.search(r"[Dd]eviation (\d+)/(\d+)", top)
    qh = re.search(r"[Dd]eviation (\d+)/(\d+)", str(q.get("source") or ""))
    if not th or not qh:
        errs.append("deviation headline missing in top10 or queue source -- unbound headline cannot be quoted")
    elif th.groups() != qh.groups():
        errs.append(f"deviation headline top10 {th.group(1)}/{th.group(2)} != queue {qh.group(1)}/{qh.group(2)} -- two truths")
    elif int(th.group(1)) > int(th.group(2)):
        errs.append(f"deviation headline {th.group(1)}/{th.group(2)} numerator exceeds denominator")
    # queueR375 glossary binding: headline bound to each other (objquest30)
    # still quoted stale 256/425 after glossary moved to 429 concepts --
    # bind to the recomputed truth: deviation = PARTIAL + DESCRIBED-ONLY
    # over all concepts. Absent/unparseable/unknown-status glossary fails
    # closed; a stale headline refuses naming both numbers.
    try:
        gloss = json.loads(open(os.path.join(plans, "plan", "glossary.json"),
                                encoding="utf-8").read())
        concepts = gloss["concepts"]
        known = {"IMPLEMENTED", "PARTIAL", "DESCRIBED-ONLY", "N-A"}
        statuses = [c.get("status") for c in concepts]
        if not concepts or any(st not in known for st in statuses):
            raise ValueError("empty or unknown status")
        truth = (sum(1 for st in statuses if st in ("PARTIAL", "DESCRIBED-ONLY")),
                 len(concepts))
    except Exception:
        errs.append("plan/glossary.json absent/unparseable/unknown-status -- "
                    "deviation headline unbound to glossary truth")
    else:
        if th and (int(th.group(1)), int(th.group(2))) != truth:
            errs.append(f"deviation headline {th.group(1)}/{th.group(2)} != "
                        f"glossary recompute {truth[0]}/{truth[1]} -- stale headline")
    # objquest78 twin binding: DEVIATION_TOP10_ravi.md is the same
    # deviation object in a second truth (round-9 Ravi list = merged
    # order kept). It carried the headline unbound -- r-1494 quoted
    # 260/429 while merged/queue/glossary said 261/429 and nothing
    # refused. A present twin must carry the same headline and the
    # same row ids in order, or neither list is quoted. Absent twin
    # is a layout without a twin, not a drift, and passes.
    twin_p = os.path.join(plans, "plan", "DEVIATION_TOP10_ravi.md")
    if os.path.exists(twin_p):
        twin = open(twin_p, encoding="utf-8").read()
        wh = re.search(r"[Dd]eviation (\d+)/(\d+)", twin)
        if not wh:
            errs.append("deviation headline missing in DEVIATION_TOP10_ravi.md twin -- unbound twin cannot be quoted")
        elif th and wh.groups() != th.groups():
            errs.append(f"deviation headline ravi twin {wh.group(1)}/{wh.group(2)} != top10 {th.group(1)}/{th.group(2)} -- two truths")
        twin_ids = []
        for line in twin.splitlines():
            m = ROW.match(line.strip())
            if m:
                twin_ids.append(m.group(2).split("/")[0])
        if twin_ids != head:
            errs.append(f"ravi twin row ids {twin_ids} != top10 {head} -- twin drifted from merged order")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    return 0, (f"deviation ok: top10 {head} == queue head, queue {len(queue)}, "
               f"gated excluded {sorted(gated)}, stamp {q.get('t')}")


def selftest():
    import tempfile
    ids = [f"C{100 + i}" for i in range(10)]

    def run(rows, queue, gated=(), top_head="Deviation 249/419", q_head="deviation 249/419",
            gloss=(249, 419), twin_head=None, twin_ids=None, q_override=None):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "plan"))
            body = top_head + "\n" + "\n".join(
                f"| {n} | {cid} concept | both | owner | done-when | {st} |"
                for n, cid, st in rows)
            open(os.path.join(td, "plan", "DEVIATION_TOP10.md"), "w").write(body)
            if gloss is not None:
                dev, tot = gloss
                json.dump({"concepts": [{"id": f"C{i}", "status": "PARTIAL" if i < dev else "IMPLEMENTED"}
                                       for i in range(tot)]},
                          open(os.path.join(td, "plan", "glossary.json"), "w"))
            if twin_head is not None:
                tids = twin_ids if twin_ids is not None else [cid.split("/")[0] for _, cid, _ in rows]
                open(os.path.join(td, "plan", "DEVIATION_TOP10_ravi.md"), "w").write(
                    twin_head + "\n" + "\n".join(
                        f"| {i + 1} | {cid} concept | both | owner | done-when | OPEN |"
                        for i, cid in enumerate(tids)))
            json.dump(q_override if q_override is not None else
                      {"t": "2026-12-16T19:05", "source": "plant " + q_head,
                       "hadi_gated_excluded": list(gated), "queue": queue},
                      open(os.path.join(td, "plan", "deviation_queue.json"), "w"))
            return verdict(td)[0]

    honest = [(i + 1, ids[i], "OPEN") for i in range(10)]
    paired = honest[:4] + [(5, "C104/C999", "OPEN")] + honest[5:]
    done = honest[:3] + [(4, ids[3], "DONE gate in files")] + honest[4:]
    cases = [
        ("honest pass", run(honest, ids + ["C200"]) == 0),
        ("paired row binds first id", run(paired, ids + ["C200"]) == 0),
        ("DONE row holds slot refuse", run(done, ids + ["C200"]) == 1),
        ("queue head drift refuse", run(honest, ids[::-1]) == 1),
        ("queue duplicate refuse", run(honest, ids + [ids[0]]) == 1),
        ("gated leak refuse", run(honest, ids + ["C223"], gated=["C223"]) == 1),
        ("nine rows refuse", run(honest[:9], ids[:9]) == 1),
        ("headline mismatch refuse", run(honest, ids + ["C200"], q_head="deviation 253/419") == 1),
        ("headline missing refuse", run(honest, ids + ["C200"], top_head="no headline") == 1),
        ("headline over denominator refuse", run(honest, ids + ["C200"], top_head="Deviation 420/419", q_head="deviation 420/419") == 1),
        ("stale headline vs glossary refuse", run(honest, ids + ["C200"], gloss=(261, 429)) == 1),
        ("glossary absent refuse", run(honest, ids + ["C200"], gloss=None) == 1),
        ("headline matches glossary pass", run(honest, ids + ["C200"], top_head="Deviation 261/429",
                                              q_head="deviation 261/429", gloss=(261, 429)) == 0),
        ("ravi twin matching pass", run(honest, ids + ["C200"], twin_head="Deviation 249/419") == 0),
        ("ravi twin headline drift refuse", run(honest, ids + ["C200"], twin_head="Deviation 260/429") == 1),
        ("ravi twin headline missing refuse", run(honest, ids + ["C200"], twin_head="no headline") == 1),
        ("ravi twin row drift refuse", run(honest, ids + ["C200"], twin_head="Deviation 249/419",
                                           twin_ids=ids[::-1]) == 1),
        # objquest123: gated spelled as bare string set()-split to
        # chars and the gated concept in queue passed; non-dict queue
        # crashed; numeric t stamp passed.
        ("gated bare string refuse", run(honest, ids + ["C200"], q_override={
            "t": "2026-12-16T19:05", "source": "plant deviation 249/419",
            "hadi_gated_excluded": "C200", "queue": ids + ["C200"]}) == 1),
        ("queue non-dict refuse", run(honest, ids, q_override=[1, 2]) == 1),
        ("numeric t stamp refuse", run(honest, ids + ["C200"], q_override={
            "t": 123, "source": "plant deviation 249/419",
            "hadi_gated_excluded": [], "queue": ids + ["C200"]}) == 1),
        ("gated list honest pass", run(honest, ids + ["C200"], gated=["C223"]) == 0),
    ]
    bad = [n for n, ok in cases if not ok]
    print(f"deviation_check selftest {len(cases) - len(bad)}/{len(cases)}"
          + (f" FAIL {bad}" if bad else " PASS"))
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if argv:
        print("usage: deviation_check.py [--selftest]"); return 2
    code, msg = verdict(PLANS)
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
