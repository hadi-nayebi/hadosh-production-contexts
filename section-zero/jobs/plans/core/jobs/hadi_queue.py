#!/usr/bin/env python3
"""Hadi approval queue: exactly one open item at a time (C306, R-153).

Hadi 2026-12-19 21:12: "I haven't seen the Unit 9 sketch yet what else
I need to approve." / "One at a time." Before this, approvals queued
for Hadi unshown with no record: no file said what was waiting on him,
whether he had seen it, or what choice he was being asked to make, and
the dashboard HADI line was written from memory, not derived.

The one queue is plans/hq/HADI_QUEUE.json. This script is its only
writer and its checker:

  hadi_queue.py check            exit 0 pass, 1 refuse (named)
  hadi_queue.py line             the dashboard/main HADI line, derived
                                 from the queue (never hand-written)
  hadi_queue.py open <id> "<title>" "<choice>" <artifact-path>
                    [--sha256 <hex>] [--shown-at <ISO>] [--at <ISO>]
                                 refuses if an item is already open, or
                                 the artifact has no path/sha/shown time
  hadi_queue.py answer "<Hadi's answer>" [--at <ISO>]
  hadi_queue.py withdraw "<reason>" [--at <ISO>]
  hadi_queue.py --selftest       planted tests

An open item must carry: id, title, the choice named in plain words,
artifact {path, sha256, shown_at} proving Hadi was shown that exact
bytes, and opened_at. Answering/withdrawing moves it to history with
answered_at + answer; only then may the next item open. Nothing else
queues behind it: a second open is refused here, so a second approval
cannot be presented until the first is answered or withdrawn.

How readers use it: main, before presenting any approval, runs
`hadi_queue.py line`; if it names an open item, that item is the only
one presented (re-shown if needed) until answered. The dashboard HADI
line is the verbatim output of `hadi_queue.py line`. Protocol detail:
plans/hq/HADI_QUEUE.md.
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
QUEUE_REL = os.path.join("hq", "HADI_QUEUE.json")
SHA = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def parse_ts(v):
    if not isinstance(v, str) or not v.strip():
        return None
    try:
        return dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        return None


def now_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def item_errors(item, where, strict_artifact):
    errs = []
    if not isinstance(item, dict):
        return [f"{where} is not an object"]
    if not isinstance(item.get("id"), str) or not ID.match(item["id"]):
        errs.append(f"{where} id missing/invalid")
    for k in ("title", "choice"):
        if not isinstance(item.get(k), str) or not item[k].strip():
            errs.append(f"{where} {k} missing -- the choice must be named")
    art = item.get("artifact")
    if strict_artifact:
        if not isinstance(art, dict):
            errs.append(f"{where} has no shown artifact -- Hadi cannot approve what he has not seen")
        else:
            if not isinstance(art.get("path"), str) or not art["path"].strip():
                errs.append(f"{where} artifact.path missing")
            if not isinstance(art.get("sha256"), str) or not SHA.match(art["sha256"]):
                errs.append(f"{where} artifact.sha256 missing/not 64-hex -- shown bytes unpinned")
            if parse_ts(art.get("shown_at")) is None:
                errs.append(f"{where} artifact.shown_at missing/unparseable")
        if parse_ts(item.get("opened_at")) is None:
            errs.append(f"{where} opened_at missing/unparseable")
    elif art is not None and not isinstance(art, dict):
        errs.append(f"{where} artifact is not an object")
    return errs


def verdict_data(q):
    errs = []
    if not isinstance(q, dict):
        return ["queue is not a JSON object"]
    if q.get("concept") != "C306" or q.get("rule") != "R-153":
        errs.append("queue concept/rule is not C306/R-153 -- wrong file or unbound")
    open_item = q.get("open", "MISSING")
    if open_item == "MISSING":
        errs.append("queue has no 'open' key -- state invisible")
        open_item = None
    if isinstance(open_item, list):
        errs.append(f"{len(open_item)} open items -- exactly one Hadi item at a time (R-153)")
        open_item = open_item[0] if open_item else None
    history = q.get("history")
    if not isinstance(history, list):
        errs.append("history is not a list")
        history = []
    ids = []
    if open_item is not None:
        errs += item_errors(open_item, "open item", strict_artifact=True)
        if isinstance(open_item, dict):
            ids.append(open_item.get("id"))
    for i, h in enumerate(history):
        where = f"history[{i}]"
        # Pre-queue history may lack a pinned artifact (recorded as a
        # note); everything opened through this writer is strict, and
        # answer fields are always required.
        errs += item_errors(h, where, strict_artifact=False)
        if isinstance(h, dict):
            ids.append(h.get("id"))
            if h.get("status") not in ("answered", "withdrawn"):
                errs.append(f"{where} status {h.get('status')!r} -- a history item still open is a second queue")
            if parse_ts(h.get("answered_at")) is None:
                errs.append(f"{where} answered_at missing/unparseable")
            if not isinstance(h.get("answer"), str) or not h["answer"].strip():
                errs.append(f"{where} answer missing")
            o, a = parse_ts(h.get("opened_at")), parse_ts(h.get("answered_at"))
            if o and a and a < o:
                errs.append(f"{where} answered before it opened")
    dup = [i for i in ids if i and ids.count(i) > 1]
    if dup:
        errs.append(f"duplicate item id(s) {sorted(set(dup))}")
    return errs


def load(plans=PLANS):
    p = os.path.join(plans, QUEUE_REL)
    try:
        return json.loads(open(p, encoding="utf-8").read()), None
    except OSError:
        return None, f"REFUSED {QUEUE_REL} absent -- what waits on Hadi is invisible"
    except ValueError as e:
        return None, f"REFUSED {QUEUE_REL} unparseable: {e}"


def save(q, plans=PLANS):
    p = os.path.join(plans, QUEUE_REL)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(q, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, p)


def check(plans=PLANS):
    q, err = load(plans)
    if err:
        return 1, err
    errs = verdict_data(q)
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    o = q.get("open")
    return 0, (f"OK hadi_queue: 1 open ({o['id']})" if o
               else f"OK hadi_queue: none open, {len(q.get('history', []))} answered/withdrawn")


def line(plans=PLANS):
    q, err = load(plans)
    if err:
        return 1, "HADI: queue unreadable -- " + err
    errs = verdict_data(q)
    if errs:
        return 1, "HADI: queue refused -- " + "; ".join(errs)
    o = q.get("open")
    if not o:
        last = q["history"][-1] if q.get("history") else None
        tail = f" (last answered: {last['title']}, {last['answered_at']})" if last else ""
        return 0, f"HADI: nothing waiting on Hadi{tail}"
    return 0, (f"HADI: 1 waiting -- {o['title']} · choice: {o['choice']} · "
               f"shown {o['artifact']['shown_at']} · {o['artifact']['path']} "
               f"sha256:{o['artifact']['sha256'][:12]} · opened {o['opened_at']}")


def open_item(q, item):
    errs = verdict_data(q)
    if errs:
        return "queue already refused: " + "; ".join(errs)
    if q.get("open"):
        return (f"second item refused: {q['open']['id']} ({q['open']['title']}) is still "
                f"waiting on Hadi -- one at a time (R-153); answer or withdraw it first")
    errs = item_errors(item, "new item", strict_artifact=True)
    if errs:
        return "; ".join(errs)
    if any(h.get("id") == item["id"] for h in q.get("history", [])):
        return f"id {item['id']} already in history"
    q["open"] = item
    return None


def close_item(q, answer, at, status):
    errs = verdict_data(q)
    if errs:
        return "queue already refused: " + "; ".join(errs)
    if not q.get("open"):
        return "nothing open to close"
    if not answer.strip() or parse_ts(at) is None:
        return "answer and a parseable timestamp are required"
    item = dict(q["open"], status=status, answered_at=at, answer=answer)
    q.setdefault("history", []).append(item)
    q["open"] = None
    return None


def sha_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def selftest():
    base = {"concept": "C306", "rule": "R-153", "open": None, "history": []}
    good = {"id": "hq-1", "title": "U9 sketch", "choice": "approve or correct",
            "artifact": {"path": "x.png", "sha256": "a" * 64,
                         "shown_at": "2026-12-19T21:12:00-05:00"},
            "opened_at": "2026-12-19T21:12:00-05:00"}
    cases = []
    def case(name, cond):
        cases.append((name, bool(cond)))
    import copy
    case("empty queue passes", not verdict_data(copy.deepcopy(base)))
    q = copy.deepcopy(base); case("open first ok", open_item(q, copy.deepcopy(good)) is None)
    case("one open passes", not verdict_data(q))
    case("second open refused", open_item(q, dict(good, id="hq-2")) is not None)
    case("answer ok", close_item(q, "correct the camera", "2026-12-19T21:26:00-05:00", "answered") is None)
    case("next opens after answer", open_item(q, dict(good, id="hq-2")) is None)
    two = copy.deepcopy(base); two["open"] = [good, dict(good, id="hq-2")]
    case("two-open file refused", any("exactly one" in e for e in verdict_data(two)))
    noart = copy.deepcopy(base); noart["open"] = dict(good, artifact=None)
    case("open without shown artifact refused", verdict_data(noart))
    nosha = copy.deepcopy(base); nosha["open"] = dict(good, artifact={"path": "x.png", "shown_at": good["opened_at"]})
    case("open without sha refused", verdict_data(nosha))
    nochoice = copy.deepcopy(base); nochoice["open"] = dict(good, choice=" ")
    case("open without named choice refused", verdict_data(nochoice))
    hist_open = copy.deepcopy(base)
    hist_open["history"] = [dict(good, status="open", answered_at=good["opened_at"], answer="x")]
    case("history item still open refused", verdict_data(hist_open))
    bad = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"selftest {'PASS' if not bad else 'FAIL'} {len(cases)-len(bad)}/{len(cases)}")
    return 0 if not bad else 1


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv == ["check"]:
        code, msg = check(); print(msg); return code
    if argv == ["line"]:
        code, msg = line(); print(msg); return code
    q, err = load()
    if err:
        print(err); return 1
    if len(argv) >= 5 and argv[0] == "open":
        _, iid, title, choice, path = argv[:5]
        opts = dict(zip(argv[5::2], argv[6::2]))
        sha = opts.get("--sha256")
        if not sha:
            cand = path if os.path.isabs(path) else os.path.join(PLANS, path)
            if not os.path.isfile(cand):
                print(f"REFUSED artifact {path} not found and no --sha256 given -- shown bytes unpinned")
                return 1
            sha = sha_of(cand)
        at = opts.get("--at", now_iso())
        item = {"id": iid, "title": title, "choice": choice,
                "artifact": {"path": path, "sha256": sha,
                             "shown_at": opts.get("--shown-at", at)},
                "opened_at": at}
        err = open_item(q, item)
    elif len(argv) >= 2 and argv[0] in ("answer", "withdraw"):
        opts = dict(zip(argv[2::2], argv[3::2]))
        err = close_item(q, argv[1], opts.get("--at", now_iso()),
                         "answered" if argv[0] == "answer" else "withdrawn")
    else:
        print(__doc__); return 2
    if err:
        print("REFUSED " + err); return 1
    save(q)
    code, msg = line(); print(msg); return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
