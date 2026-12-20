#!/usr/bin/env python3
"""Recompute review_line/STATUS.json from verdict files + video_build review_queue + PDF watch list.

Counts are review-line verdict files only (hidden_files/review_line/verdicts/*.json);
verdicts recorded elsewhere (e.g. plans/context/video_build/verdicts U1/U2 scene/unit SR)
are not double-counted here. "Unreviewed" = queue request newer than its verdict file
(re-review owed) or no verdict at all.

Owner: whoever writes a verdict runs this in the same run (REVIEWER_BRIEF.md).
Backstop: assets_line/refresh_loop.sh reruns it every ~3 min (added 2026-12-19
23:37 EST after STATUS went 134 min stale — review_line was the one line the
loop did not refresh, and the loop itself died in the ~23:10 VM restart).
Also snapshots vb_status U1-U7, plans verdict files, and jobs-engine
instances waiting review (local instance files; demand_stat fresh-git is the
sprint authority).
"""
import json, os, glob, time, datetime, re, collections, subprocess, fcntl
R = os.path.dirname(os.path.abspath(__file__))
VB = os.path.join(os.path.dirname(R), "video_build")
_lock = open(os.path.join(R, ".review_status.lock"), "w"); fcntl.flock(_lock, fcntl.LOCK_EX)
now = time.time()
def est(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone(datetime.timedelta(hours=-5))).strftime("%Y-%m-%d %H:%M")
verdicts = {}
for f in glob.glob(os.path.join(R, "verdicts", "*.json")):
    try:
        v = json.load(open(f)); verdicts[v.get("job") or os.path.basename(f)[:-5]] = (v, os.path.getmtime(f))
    except Exception:
        pass
queue = {}
for f in glob.glob(os.path.join(VB, "review_queue", "*.md")):
    b = os.path.basename(f)
    if ".RAVI-FAIL" in b or ".NOEMA" in b: continue
    queue[b[:-3]] = os.path.getmtime(f)
unreviewed = {j: t for j, t in queue.items() if j not in verdicts or verdicts[j][1] < t}
reviewers = []
try:
    reviewers = json.load(open(os.path.join(R, "reviewers.json")))
except Exception:
    pass
vals = [v for v, _ in verdicts.values()]
# per-unit: unit from video_build job record, else parse job id
job_unit = {}
for f in glob.glob(os.path.join(VB, "jobs", "*.json")):
    try:
        j = json.load(open(f))
        if j.get("job") and j.get("unit"):
            job_unit[j["job"]] = j["unit"]
    except Exception:
        pass
def unit_of(job):
    if job in job_unit:
        return job_unit[job]
    m = re.search(r"(?:SCENE|UNIT|PDF|SEAM)-U0?(\d+)(?:-U0?(\d+))?", job or "")
    if m:
        return f"U{int(m.group(1))}" + (f"-U{int(m.group(2))}" if m.group(2) else "")
    if job == "SCENE-CONTAINER":
        return "U1-U7"
    return "other"
per_unit = collections.defaultdict(lambda: {"queued": 0, "reviewed": 0, "pass": 0, "fail": 0, "unreviewed": 0})
for job, (v, _t) in verdicts.items():
    u = per_unit[unit_of(job)]
    u["reviewed"] += 1
    if v.get("verdict") == "PASS":
        u["pass"] += 1
    elif v.get("verdict") == "FAIL":
        u["fail"] += 1
for job in queue:
    per_unit[unit_of(job)]["queued"] += 1
for job in unreviewed:
    per_unit[unit_of(job)]["unreviewed"] += 1
def unit_key(u):
    m = re.match(r"U(\d+)", u)
    return (0, int(m.group(1)), u) if m else (1, 0, u)
oldest = min(unreviewed.items(), key=lambda kv: kv[1]) if unreviewed else None
routed = []
for f in sorted(glob.glob(os.path.join(VB, "jobs", "FIX-*.json"))):
    try:
        j = json.load(open(f))
    except Exception:
        continue
    if j.get("routed_by") == "review_line_refresh_20261219":
        routed.append({"job": j.get("job"), "status": j.get("status"), "worker": j.get("worker")})
def vb_snapshot():
    try:
        out = subprocess.run(["python3", os.path.expanduser(
            "~/workspace/section-zero/video_build/vb_status.py")],
            capture_output=True, text=True, timeout=90).stdout
        d = json.loads(out)
        return {"units": d,
                "beats_passed": sum(u["beats_reviewed_pass"] for u in d.values()),
                "beats_total": sum(u["beats_total"] for u in d.values())}
    except Exception as e:
        return {"error": str(e)[:200]}

def plans_verdicts():
    d = os.path.expanduser(
        "~/workspace/section-zero/polish/plans/context/video_build/verdicts")
    fs = glob.glob(os.path.join(d, "*.md"))
    newest = max(fs, key=os.path.getmtime) if fs else None
    return {"files": len(fs),
            "newest": os.path.basename(newest) if newest else None,
            "newest_est": est(os.path.getmtime(newest)) if newest else None,
            "source": "local mirror of muse/sz-jobs plans/context/video_build/verdicts"}

def jobs_waiting_review():
    d = os.path.expanduser("~/workspace/section-zero/polish/plans/job_instances")
    waiting = []
    for f in glob.glob(os.path.join(d, "*.md")):
        try:
            head = open(f, errors="ignore").read(65536)
        except Exception:
            continue
        m = re.search(r"^lifecycle:\s*(SUBMITTED|IN_REVIEW)\s*$", head, re.M)
        if m:
            side = re.search(r"^side:\s*(\S+)", head, re.M)
            waiting.append({"instance": os.path.basename(f)[:-3],
                            "lifecycle": m.group(1),
                            "side": side.group(1) if side else None,
                            "age_min": round((now - os.path.getmtime(f)) / 60, 1)})
    return {"count": len(waiting), "instances": sorted(
                waiting, key=lambda w: -w["age_min"]),
            "source": "local plans/job_instances (demand_stat fresh-git is sprint authority)"}

def unreviewed_detail():
    """Queue requests with no review-line verdict; note plans verdicts naming
    the job (direct workers record there now, e.g. FIX-B079-ORBIT -> U7-B079-R2)."""
    d = os.path.expanduser(
        "~/workspace/section-zero/polish/plans/context/video_build/verdicts")
    out = []
    for job in sorted(unreviewed):
        mentions = []
        for f in glob.glob(os.path.join(d, "*.md")):
            try:
                if job in open(f, errors="ignore").read():
                    mentions.append(os.path.basename(f))
            except Exception:
                pass
        out.append({"job": job, "queue_est": est(unreviewed[job]),
                    "age_min": round((now - unreviewed[job]) / 60, 1),
                    "plans_verdict_mentions": sorted(mentions)})
    return out

st = {
    "updated_est": est(now),
    "reviewers_running": [r for r in reviewers if r.get("state", "running") == "running"],
    "items_in_queue": len(queue),
    "items_reviewed": len(vals),
    "pass": sum(1 for v in vals if v.get("verdict") == "PASS"),
    "fail": sum(1 for v in vals if v.get("verdict") == "FAIL"),
    "fallback_count": sum(1 for v in vals if v.get("reviewed_by_fallback")),
    "by_level": {l: sum(1 for v in vals if v.get("level") == l) for l in ("beat", "scene", "unit", "pdf", "fix")},
    "per_unit": {u: per_unit[u] for u in sorted(per_unit, key=unit_key)},
    "unreviewed_count": len(unreviewed),
    "unreviewed": sorted(unreviewed),
    "unreviewed_detail": unreviewed_detail(),
    "oldest_unreviewed": ({"job": oldest[0], "queue_est": est(oldest[1]),
                           "age_min": round((now - oldest[1]) / 60, 1),
                           "prior_verdict": verdicts[oldest[0]][0].get("verdict") if oldest[0] in verdicts else None}
                          if oldest else None),
    "oldest_unreviewed_min": round((now - min(unreviewed.values())) / 60, 1) if unreviewed else 0,
    "routed_fixes": routed,
    "vb_status": vb_snapshot(),
    "plans_verdicts": plans_verdicts(),
    "jobs_waiting_review": jobs_waiting_review(),
    "refresh": {"owner": "verdict writer runs review_status.py same run (REVIEWER_BRIEF.md)",
                "backstop": "assets_line/refresh_loop.sh every ~3 min (flock singleton + heartbeat)"},
    "fails": [{"job": v.get("job"), "reviewer": v.get("reviewer"),
               "why": (v.get("problems") or [{}])[0].get("what", "")} for v in vals if v.get("verdict") == "FAIL"],
}
tmp = os.path.join(R, "STATUS.json.tmp")
json.dump(st, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(R, "STATUS.json"))
print(json.dumps({k: st[k] for k in ("items_in_queue", "items_reviewed", "pass", "fail", "fallback_count", "oldest_unreviewed_min")}))
