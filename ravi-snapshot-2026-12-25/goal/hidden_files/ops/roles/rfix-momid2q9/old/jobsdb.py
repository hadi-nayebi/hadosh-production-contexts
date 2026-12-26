#!/usr/bin/env python3
"""Locked, atomic access to the job register jobs.json (JOBS-LOCK, Dec 24 2026).

Why: two workers saved jobs.json at the same moment (23:49) and corrupted it.
Method: POSIX advisory lock (fcntl.flock) on a sidecar lock file serialises
read-modify-write; the write goes to a temp file in the same directory, is
fsync'd, then os.replace()s the original (atomic rename on POSIX), so readers
never see a half-written file. Standard pattern: Python docs fcntl.flock,
os.replace ("the renaming will be an atomic operation (POSIX requirement)").

Python:
    import jobsdb
    jobsdb.update(lambda d: ...mutate d in place or return new d...)
    d = jobsdb.read()            # shared lock, consistent snapshot
CLI:
    python3 jobsdb.py set JOB key=value [key=value ...]   (value parsed as JSON if it parses, else string)
    python3 jobsdb.py add-json FILE   (FILE: one job dict, a list of jobs, or {"jobs":[...],"requests":[...]};
                                      an existing id is updated (merged), a new id appended)
    python3 jobsdb.py check
"""
import fcntl, json, os, sys, tempfile, time

OPS = os.path.dirname(os.path.abspath(__file__))
PATH = os.environ.get("JOBSDB_PATH", os.path.join(OPS, "jobs.json"))
LOCK_WAIT = float(os.environ.get("JOBSDB_LOCK_WAIT", "30"))


class LockTimeout(RuntimeError):
    pass


def _lock(path, exclusive):
    fd = os.open(path + ".lock", os.O_RDWR | os.O_CREAT, 0o660)
    mode = (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB
    deadline = time.monotonic() + LOCK_WAIT
    while True:  # bounded: gives up at LOCK_WAIT seconds
        try:
            fcntl.flock(fd, mode)
            return fd
        except BlockingIOError:
            if time.monotonic() >= deadline:
                os.close(fd)
                raise LockTimeout(f"jobsdb: lock on {path}.lock not acquired in {LOCK_WAIT:.0f} s")
            time.sleep(0.05)


def _unlock(fd):
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


# Fixed status vocabulary (AUDIT-FIXES-1, Dec 25 2026, audit item B3/#9).
# scheduled = waits only on dependencies, inside focus; held = out of focus or
# waiting its unit's turn (reason in `hold`); running = live worker or
# worker "ravi-slot" + log; code-done = built, awaiting right-way review;
# done = finished and (for build jobs) reviewed right way; superseded = replaced.
STATUSES = ("scheduled", "held", "running", "code-done", "done", "superseded",
            "waiting_blender_admission")
SKILL_ROOT = "~/workspace/custom-skills/"


def normalize(d):
    """Map legacy status spellings and relative skill paths on every write.
    'held: <reason>' -> held + hold=<reason>; 'applied' -> code-done (or done
    when a right-way verdict is recorded); 'custom-skills/x' -> full path."""
    for j in d.get("jobs", []):
        st = j.get("status")
        if isinstance(st, str) and st.startswith("held:"):
            j.setdefault("prev_status", st)
            j["status"] = "held"
            j.setdefault("hold", st.split(":", 1)[1].strip())
        elif st == "applied":
            j.setdefault("prev_status", st)
            v = str(j.get("method_verdict") or "").lower()
            j["status"] = "done" if v.startswith("right") else "code-done"
        sk = j.get("skills")
        if isinstance(sk, str):
            sk = [x.strip() for x in sk.split(",") if x.strip()]
        if isinstance(sk, list):
            out = []
            for x in sk:
                x = str(x)
                if x.startswith("custom-skills/"):
                    x = "~/workspace/" + x
                elif x.startswith("/home/hatch/"):
                    x = "~/" + x[len("/home/hatch/"):]
                elif x.startswith("workspace/custom-skills/"):
                    x = "~/" + x
                elif not x.startswith(("~", "/")) and "/" not in x:
                    x = SKILL_ROOT + x + "/SKILL.md"
                elif not x.startswith(("~", "/")) and os.path.isfile(os.path.expanduser("~/workspace/" + x)):
                    x = "~/workspace/" + x
                out.append(x)
            j["skills"] = out
        dep = j.get("depends_on")
        if isinstance(dep, str):
            j["depends_on"] = [x.strip() for x in dep.split(",") if x.strip()]
        # One estimate field (OPS-RULES-0155, Dec 25 2026): est_min. Legacy
        # estimate_min is migrated on every write, then rejected by validate().
        if "estimate_min" in j:
            legacy = j.pop("estimate_min")
            if j.get("est_min") in (None, ""):
                j["est_min"] = legacy
    _copy_review_verdicts(d)
    return d


def _reviewed_ids(j):
    r = j.get("reviews")
    if isinstance(r, str):
        r = [x.strip() for x in r.split(",") if x.strip()]
    return [x for x in (r or []) if isinstance(x, str)]


def _copy_review_verdicts(d):
    """A review job that names `reviews` writes its method_verdict onto each
    reviewed job in the same write (dashboard lesson Dec 25 01:53: a verdict
    left on the review job alone reads unreviewed). Never overwrites a
    verdict recorded by a different review."""
    byid = {j.get("id"): j for j in d.get("jobs", [])}
    for j in d.get("jobs", []):
        v = j.get("method_verdict")
        if j.get("type") != "review" or not v:
            continue
        for rid in _reviewed_ids(j):
            t = byid.get(rid)
            if t is None or t is j:
                continue
            if t.get("method_verdict") and t.get("reviewed_by") not in (None, j["id"]):
                continue
            t["method_verdict"] = v
            t["reviewed_by"] = j["id"]


def skill_problems(d):
    bad = []
    for j in d["jobs"]:
        for x in j.get("skills") or []:
            if not os.path.isfile(os.path.expanduser(x)):
                bad.append(f"{j['id']}: {x}")
    return bad


def validate(d):
    if not isinstance(d, dict):
        raise ValueError("register must be a JSON object")
    for k in ("requests", "jobs"):
        if not isinstance(d.get(k), list):
            raise ValueError(f"register missing list '{k}'")
    seen = set()
    for i, j in enumerate(d["jobs"]):
        if not isinstance(j, dict) or not j.get("id"):
            raise ValueError(f"job #{i} has no id")
        if j["id"] in seen:
            raise ValueError(f"duplicate job id {j['id']}")
        seen.add(j["id"])
        if j.get("status") not in STATUSES:
            raise ValueError(f"job {j['id']}: status {j.get('status')!r} not in {STATUSES}")
        if "estimate_min" in j:
            raise ValueError(f"job {j['id']}: use est_min, not estimate_min")
        if j.get("status") == "held" and not (j.get("hold") or j.get("held_reason")):
            raise ValueError(f"job {j['id']}: held without a hold reason")
    for i, r in enumerate(d["requests"]):
        if not isinstance(r, dict) or not r.get("id"):
            raise ValueError(f"request #{i} has no id")
    json.dumps(d)  # serialisable
    return d


def read(path=PATH):
    fd = _lock(path, exclusive=False)
    try:
        with open(path) as f:
            return json.load(f)
    finally:
        _unlock(fd)


def update(fn, path=PATH):
    """Lock, read, apply fn(d) (mutate in place or return a new dict), validate, atomic write."""
    fd = _lock(path, exclusive=True)
    try:
        with open(path) as f:
            d = json.load(f)
        out = fn(d)
        d = out if out is not None else d
        normalize(d)
        validate(d)
        dirn = os.path.dirname(path) or "."
        tmp = tempfile.NamedTemporaryFile("w", dir=dirn, prefix=".jobs.", suffix=".tmp", delete=False)
        try:
            json.dump(d, tmp, indent=1, ensure_ascii=False)
            tmp.write("\n")
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            try:
                os.chmod(tmp.name, os.stat(path).st_mode & 0o777)
            except OSError:
                pass
            os.replace(tmp.name, path)
        except BaseException:
            tmp.close()
            if os.path.exists(tmp.name):
                os.unlink(tmp.name)
            raise
        return d
    finally:
        _unlock(fd)


def _val(s):
    try:
        return json.loads(s)
    except ValueError:
        return s


def set_fields(job_id, fields, path=PATH):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == job_id:
                j.update(fields)
                return
        raise KeyError(f"no job {job_id}")
    return update(fn, path)


def add_json(obj, path=PATH):
    if isinstance(obj, dict) and ("jobs" in obj or "requests" in obj):
        jobs, reqs = obj.get("jobs", []), obj.get("requests", [])
    elif isinstance(obj, list):
        jobs, reqs = obj, []
    else:
        jobs, reqs = [obj], []

    def merge(lst, items):
        idx = {x["id"]: x for x in lst}
        for it in items:
            if it["id"] in idx:
                idx[it["id"]].update(it)
            else:
                lst.append(it)
                idx[it["id"]] = it

    def fn(d):
        merge(d["jobs"], jobs)
        merge(d["requests"], reqs)
    return update(fn, path)


def main(argv):
    if len(argv) >= 3 and argv[1] == "set":
        fields = {}
        for kv in argv[3:]:
            k, _, v = kv.partition("=")
            fields[k] = _val(v)
        set_fields(argv[2], fields)
        print(f"jobsdb: {argv[2]} updated: {', '.join(fields)}")
    elif len(argv) == 3 and argv[1] == "add-json":
        with open(argv[2]) as f:
            add_json(json.load(f))
        print("jobsdb: merged", argv[2])
    elif len(argv) == 2 and argv[1] == "check":
        d = validate(read())
        bad = skill_problems(d)
        if bad:
            print("jobsdb: FAIL skill paths missing:\n  " + "\n  ".join(bad[:40]))
            return 1
        print(f"jobsdb: OK {len(d['jobs'])} jobs, {len(d['requests'])} requests")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
