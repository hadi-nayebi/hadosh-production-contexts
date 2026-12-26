"""Read past dashboard states. Main source after 01:13 EST Dec 23: git history of this folder
(git log / git show <commit>:plan.json, workers.json, asks-ledger.md, history.jsonl).
Before git: runs/*.json archives, then reconstruction from block/worker start/finish times."""
import json, os, glob, subprocess, re, datetime as dt
from dashstyle import TZ

OPS = os.path.dirname(os.path.abspath(__file__))


def _git(*args):
    try:
        return subprocess.run(["git", "-C", OPS, *args], capture_output=True, text=True, check=True).stdout
    except Exception:
        return ""


def commits(path=None):
    """[(commit_time, sha)] oldest first, optionally only commits touching `path`."""
    out = _git("log", "--reverse", "--format=%H %ct", *(["--", path] if path else []))
    res = []
    for line in out.splitlines():
        sha, t = line.split()
        res.append((int(t), sha))
    return res


def show(sha, path):
    return _git("show", f"{sha}:{path}")


def file_at(path, t):
    """Content of `path` at the last commit at or before t (None if no commit yet)."""
    best = None
    for ct, sha in commits(path):
        if ct <= t:
            best = sha
    return show(best, path) if best else None


def json_at(path, t):
    s = file_at(path, t)
    try:
        return json.loads(s) if s else None
    except Exception:
        return None


def git_start():
    c = commits()
    return c[0][0] if c else None


def run_files():
    out = []
    for p in sorted(glob.glob(os.path.join(OPS, "runs", "run-*.json"))):
        try:
            r = json.load(open(p))
            out.append((r["t"], r, p))
        except Exception:
            pass
    return out


def run_at(t):
    best = None
    for rt, r, p in run_files():
        if rt <= t:
            best = r
    return best


def parse_ledger_text(text):
    """Same parsing as dashboard.load_ledger, but from text."""
    from dashstyle import LEDGER_KEY
    rows = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 5 or not cells[0].isdigit():
            continue
        st = cells[3].strip().strip("*").lower()
        if st in ("waiting", "waiting on hadi", "waiting-on-hadi"):
            st = "waiting-on-hadi"
        if st not in LEDGER_KEY:
            st = "debt" if "debt" in st else st
        rows.append(dict(n=int(cells[0]), asked=cells[1], ask=cells[2],
                         status=LEDGER_KEY.get(st, LEDGER_KEY["debt"])[0], evidence=cells[4]))
    return rows


def asked_epoch(asked, year=2026):
    """'Dec 23 00:49' or 'Dec 23 00:12/00:16' -> epoch (EST)."""
    m = re.match(r"([A-Z][a-z]{2}) (\d+) (\d{1,2}):(\d{2})", asked or "")
    if not m:
        return None
    d = dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {year} {m.group(3)}:{m.group(4)}", "%b %d %Y %H:%M")
    return int(d.replace(tzinfo=TZ).timestamp())


def load_history():
    hist = []
    for line in open(os.path.join(OPS, "history.jsonl")):
        try:
            hist.append(json.loads(line))
        except Exception:
            pass
    return hist
