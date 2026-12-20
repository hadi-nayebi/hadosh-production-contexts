#!/usr/bin/env python3
"""Recompute review_line/STATUS.json from verdict files + video_build review_queue + PDF watch list.

Counts are review-line verdict files only (hidden_files/review_line/verdicts/*.json);
verdicts recorded elsewhere (e.g. plans/context/video_build/verdicts U1/U2 scene/unit SR)
are not double-counted here. "Unreviewed" = a reviewable queue request with no
verdict covering it. Coverage is judged by content timestamps (the verdict's
reviewed_est/item_ready_est against the request's Prepared/Filed/Written stamp
or a dated re-review/fix-round marker), never by file mtimes alone: a queue
file touched after its verdict (SCENE-U8-S1-ENTRY-CARRY, PASS 88 reviewed
10:33, queue mtime 10:35, 2026-12-20) does not resurrect as unreviewed, and
a request prepared after an older verdict for the same job (UNIT-U8 picture
request 10:22 vs container FAIL 05:12) still counts. Queue files whose head
is marked BLOCKED-ON-… / "Do not review yet" / "Not a review request" are
reported separately as blocked, never in unreviewed/oldest-unreviewed
(2026-12-20: 4 blocked + 1 spec note + entry-carry read as a false 89-min
review stall and strategy was moved on that number).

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
EST = datetime.timezone(datetime.timedelta(hours=-5))
def est(ts):
    return datetime.datetime.fromtimestamp(ts, EST).strftime("%Y-%m-%d %H:%M")
def parse_est_ts(value, ref_ts=None):
    """Epoch for a verdict timestamp: 'YYYY-MM-DD HH:MM', 'YYYY-MM-DD', or
    bare 'HH:MM' (dated by ref_ts, the verdict file mtime). None if absent."""
    s = str(value or "").strip()
    try:
        return datetime.datetime.strptime(s[:16], "%Y-%m-%d %H:%M").replace(tzinfo=EST).timestamp()
    except ValueError:
        pass
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        # Date-only stamp (BEAT-B079.4-R2 reviewed_est): midnight would
        # predate the request it judged; take the file mtime's time of day
        # when it falls on that date.
        if ref_ts and est(ref_ts)[:10] == s:
            return ref_ts
        return datetime.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=EST).timestamp()
    m = re.fullmatch(r"(\d{2}):(\d{2})", s)
    if m and ref_ts:
        d = datetime.datetime.fromtimestamp(ref_ts, EST)
        return d.replace(hour=int(m.group(1)), minute=int(m.group(2)),
                         second=0, microsecond=0).timestamp()
    return None
def _stamp_ts(date_s, time_s):
    return datetime.datetime.strptime(f"{date_s} {time_s}", "%Y-%m-%d %H:%M").replace(tzinfo=EST).timestamp()
def queue_marker(text):
    """(kind, marker) if a queue file's head says it is not reviewable yet:
    title '… — BLOCKED-ON-BEATS' (SCENE-U8-S3/S4, UNIT-U8, SCENE-U8-S2),
    '**Do not review yet.**' in the head, or 'Not a review request yet'
    (SEAM-U8-U9-EXIT spec note). Head only (first 12 lines): a 'blocked'
    mention deep in a real request (SCENE-U5 line 73) is not a marker."""
    lines = [l for l in (text or "").splitlines()[:12]]
    title = next((l for l in lines if l.strip()), "")
    m = re.search(r"\bBLOCKED(?:-ON-[A-Za-z0-9_.\-]+)?\b", title)
    if m:
        return ("blocked", m.group(0))
    for line in lines:
        if re.search(r"(?i)\bdo not review yet\b", line):
            return ("blocked", "Do not review yet")
        if re.search(r"(?i)\bnot a review request\b", line):
            return ("not-a-review-request", "Not a review request")
    return None
def queue_request_ts(text):
    """When the request was filed, from its head stamp ('Prepared/Filed/
    Written YYYY-MM-DD ~HH:MM EST'), or None. This is what separates a new
    request after an old verdict (UNIT-U8 10:22 > FAIL 05:12) from a mere
    later touch of an already-reviewed request."""
    m = re.search(r"(?i)\b(?:prepared|filed|written)\s+(\d{4}-\d{2}-\d{2})\s+~?(\d{2}:\d{2})",
                  "\n".join((text or "").splitlines()[:15]))
    return _stamp_ts(m.group(1), m.group(2)) if m else None
def queue_rerequest_ts(text):
    """Latest dated re-review/fix-round marker in the request, or None:
    a fix round appended after a FAIL re-opens the item even though the
    original filing predates the verdict (BEAT-B079.6 'FIX ROUND
    2026-12-20 ~05:00 EST')."""
    out = None
    for line in (text or "").splitlines():
        if not re.search(r"(?i)\b(re-?review|fix round|re-?request)\b", line):
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})\s+~?(\d{2}:\d{2})", line)
        if m:
            ts = _stamp_ts(m.group(1), m.group(2))
            out = ts if out is None else max(out, ts)
    return out
def verdict_covers(reviewed_ts, ready_ts, request_ts, queue_mtime, rerequest_ts):
    """Does a verdict cover this queue request? Content timestamps only;
    queue_mtime is the last resort when neither side carries a stamp.
    A dated re-review marker after the verdict re-opens the item; a
    request filed after the verdict is a new request; otherwise a verdict
    that judged the ready item covers it however often the queue file is
    touched afterwards (entry-carry PASS 88)."""
    if reviewed_ts is None:
        return False
    if rerequest_ts is not None and reviewed_ts < rerequest_ts - 300:
        return False
    if request_ts is not None:
        return reviewed_ts >= request_ts - 300
    if ready_ts is not None:
        return reviewed_ts >= ready_ts - 300
    return reviewed_ts >= queue_mtime - 300
def classify_queue(queue, queue_info, verdicts, plans_done, queue_verdicts):
    """(unreviewed, blocked): job -> waiting-since epoch. Blocked/spec-note
    items are never unreviewed; age runs from a dated re-request marker if
    present, else the queue file mtime (filing time of a fresh request)."""
    unreviewed, blocked = {}, {}
    for job, mtime in queue.items():
        info = queue_info.get(job) or {}
        if info.get("marker"):
            blocked[job] = mtime
            continue
        covered = job in plans_done
        if not covered and job in verdicts:
            v, v_mtime = verdicts[job]
            covered = verdict_covers(
                parse_est_ts(v.get("reviewed_est"), v_mtime) or v_mtime,
                parse_est_ts(v.get("item_ready_est"), v_mtime),
                info.get("request_ts"), mtime, info.get("rerequest_ts"))
        if not covered and job in queue_verdicts:
            covered = verdict_covers(queue_verdicts[job][1], None,
                                     info.get("request_ts"), mtime,
                                     info.get("rerequest_ts"))
        if not covered:
            unreviewed[job] = info.get("rerequest_ts") or mtime
    return unreviewed, blocked
def verdict_ts(v, mtime):
    """When a verdict was reviewed, by its content stamp, mtime fallback."""
    return parse_est_ts(v.get("reviewed_est"), mtime) or mtime
verdicts = {}
for f in glob.glob(os.path.join(R, "verdicts", "*.json")):
    try:
        v = json.load(open(f))
        job = v.get("job") or os.path.basename(f)[:-5]
        # One job can carry several verdict files (BEAT-B079.4 FAIL 05:46 +
        # BEAT-B079.4-R2 PASS): the latest reviewed wins, never glob order.
        if job not in verdicts or verdict_ts(v, os.path.getmtime(f)) >= verdict_ts(*verdicts[job]):
            verdicts[job] = (v, os.path.getmtime(f))
    except Exception:
        pass
queue = {}
queue_info = {}       # job -> {marker, request_ts, rerequest_ts} from file head/content
queue_verdicts = {}   # job -> (verdict, mtime): VERDICT files in the queue folder
def is_review_result(basename):
    """A review RESULT dropped in the queue folder, never unreviewed work:
    *.VERDICT*.md (A-1624), *-VERDICT.md (2026-12-20:
    BEAT-B079.3.SEAM-VERDICT.md, hyphen form, sat as unreviewed) and
    *-REVIEW.md / *.REVIEW.md (2026-12-20:
    BEAT-B079.1-B079.2.LAYERED-REVIEW.md, verdicts already in review_line,
    sat as oldest unreviewed 35.8m). Requests are <JOB>.md job ids."""
    stem = basename[:-3] if basename.endswith(".md") else basename
    return (".VERDICT" in basename or "-VERDICT" in stem
            or stem.endswith("-REVIEW") or stem.endswith(".REVIEW"))
for f in glob.glob(os.path.join(VB, "review_queue", "*.md")):
    b = os.path.basename(f)
    if ".RAVI-FAIL" in b or ".NOEMA" in b: continue
    if is_review_result(b) and ".VERDICT" not in b:
        continue
    if ".VERDICT" in b:
        # A verdict file is a review RESULT, never unreviewed work (A-1624:
        # BEAT-B079.3.VERDICT*.md sat as oldest unreviewed for 61 min).
        ms = list(re.finditer(r"^#\s*(BEAT-[A-Za-z0-9_.\-]+)\s+[—-][^\n]*\bVERDICT:\s*(PASS|FAIL)\b",
                              open(f, errors="ignore").read(), re.M))
        m = ms[-1] if ms else None  # appended rounds: last heading wins
        if m:
            job, t = m.group(1), os.path.getmtime(f)
            if job not in queue_verdicts or t > queue_verdicts[job][1]:
                queue_verdicts[job] = (m.group(2), t)
        continue
    queue[b[:-3]] = os.path.getmtime(f)
    try:
        _text = open(f, errors="ignore").read()
    except OSError:
        _text = ""
    queue_info[b[:-3]] = {"marker": queue_marker(_text),
                          "request_ts": queue_request_ts(_text),
                          "rerequest_ts": queue_rerequest_ts(_text)}
def parse_plans_verdict(text):
    """(verdict, reviewed_at_epoch, referenced queue jobs) from a plans verdict
    file, or None. Direct workers record verdicts there (U8-B079.1 PASS naming
    review_queue/BEAT-B079.1.md; U7-B079-R2 PASS naming fix: FIX-B079-ORBIT),
    so those queue entries are reviewed, not stale (sprint 01:33).
    Append-only multi-round files (U8-B079.6/U8-B082.4, 2026-12-20) start
    '# Verdict … — FAIL' and append '## Re-review round 4 … — PASS (date)' +
    '### Verdict: PASS': the LAST verdict heading and the last
    reviewed_at/heading date win, never the first (census bug, same day)."""
    heads = list(re.finditer(
        r"^#{1,3}\s+(?:Verdict\b|Re-review\b)[^\n]*?\b(PASS|FAIL)\b[^\n]*$",
        text, re.M))
    if not heads:
        return None
    mv = heads[-1]
    jobs = set(re.findall(r"review_queue/([A-Za-z0-9_.\-]+)\.md", text))
    jobs |= set(re.findall(r"(?m)^-\s*fix:\s*([A-Z][A-Z0-9_.\-]+)\s*$", text))
    jobs |= set(re.findall(r"did not build ([A-Z][A-Z0-9_.\-]+)[,)]", text))
    if not jobs:
        return None
    stamps = re.findall(r"reviewed_(?:at|est):\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", text)
    at = None
    if stamps:
        at = datetime.datetime.strptime(stamps[-1], "%Y-%m-%d %H:%M").replace(
            tzinfo=datetime.timezone(datetime.timedelta(hours=-5))).timestamp()
    for h in reversed(heads):  # appended round may date only its heading
        dm = re.search(r"(\d{4}-\d{2}-\d{2})\s+~?(\d{2}:\d{2})", h.group(0))
        if dm:
            hat = datetime.datetime.strptime(
                f"{dm.group(1)} {dm.group(2)}", "%Y-%m-%d %H:%M").replace(
                tzinfo=datetime.timezone(datetime.timedelta(hours=-5))).timestamp()
            at = max(at or 0, hat)
            break
    return mv.group(1), at, jobs


def plans_verdict_covers(at, file_mtime, queue_t):
    """Does a plans verdict cover a queue request? Undated verdicts fall back
    to the verdict file's mtime; at=None used to count as reviewed forever,
    masking fix-round re-review requests newer than the verdict
    (BEAT-B079.6/B082.4 fix round 3, 2026-12-20 06:44 EST)."""
    when = at if at is not None else file_mtime
    return when >= queue_t - 300

def plans_reviewed(queue):
    """Queue jobs a plans verdict covers, by content timestamps (verdict
    reviewed_at/heading date vs the request's filed stamp / dated
    re-review marker); file mtimes only when neither side is stamped, so
    touching a queue file after its verdict cannot resurrect it."""
    d = os.path.expanduser(
        "~/workspace/section-zero/polish/plans/context/video_build/verdicts")
    out = {}
    for f in glob.glob(os.path.join(d, "*.md")):
        try:
            parsed = parse_plans_verdict(open(f, errors="ignore").read())
        except Exception:
            parsed = None
        if not parsed:
            continue
        verdict, at, jobs = parsed
        for job in jobs:
            info = queue_info.get(job) or {}
            if job in queue and verdict_covers(
                    at if at is not None else os.path.getmtime(f), None,
                    info.get("request_ts"), queue[job], info.get("rerequest_ts")):
                out[job] = {"verdict": verdict, "file": os.path.basename(f),
                            "reviewed_est": est(at if at is not None else os.path.getmtime(f))}
    return out


_plans_done = plans_reviewed(queue)
unreviewed, blocked = classify_queue(queue, queue_info, verdicts, _plans_done, queue_verdicts)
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
per_unit = collections.defaultdict(lambda: {"queued": 0, "reviewed": 0, "pass": 0, "fail": 0, "unreviewed": 0, "blocked": 0})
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
for job in blocked:
    per_unit[unit_of(job)]["blocked"] += 1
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
    "blocked_count": len(blocked),
    "blocked": sorted(blocked),
    "blocked_detail": [{"job": j, "kind": queue_info[j]["marker"][0],
                         "marker": queue_info[j]["marker"][1],
                         "queue_est": est(blocked[j]),
                         "age_min": round((now - blocked[j]) / 60, 1)}
                        for j in sorted(blocked)],
    "oldest_unreviewed": ({"job": oldest[0], "queue_est": est(oldest[1]),
                           "age_min": round((now - oldest[1]) / 60, 1),
                           "prior_verdict": verdicts[oldest[0]][0].get("verdict") if oldest[0] in verdicts else None}
                          if oldest else None),
    "oldest_unreviewed_min": round((now - min(unreviewed.values())) / 60, 1) if unreviewed else 0,
    "routed_fixes": routed,
    "plans_reviewed_queue": _plans_done,
    "queue_verdicts": {j: {"verdict": v, "reviewed_est": est(t)} for j, (v, t) in sorted(queue_verdicts.items())},
    "vb_status": vb_snapshot(),
    "plans_verdicts": plans_verdicts(),
    "jobs_waiting_review": jobs_waiting_review(),
    "refresh": {"owner": "verdict writer runs review_status.py same run (REVIEWER_BRIEF.md)",
                "backstop": "assets_line/refresh_loop.sh every ~3 min (flock singleton + heartbeat)"},
    "fails": [{"job": v.get("job"), "reviewer": v.get("reviewer"),
               "why": (v.get("problems") or [{}])[0].get("what", "")} for v in vals if v.get("verdict") == "FAIL"],
}
if "--selftest" in __import__("sys").argv:
    p1 = parse_plans_verdict("# Verdict U8-B079.1 \u2014 PASS\n- reviewed_at: 2026-12-20 00:31 EST\n"
                             "- seal; review request `review_queue/BEAT-B079.1.md`\n## Verdict: PASS\n")
    assert p1[0] == "PASS" and p1[2] == {"BEAT-B079.1"}, p1
    p2 = parse_plans_verdict("# Verdict U7-B079-R2 \u2014 PASS\n- fix: FIX-B079-ORBIT\n"
                             "- reviewed_at: 2026-12-19 22:24 EST\n## Verdict: PASS\n")
    assert p2[2] == {"FIX-B079-ORBIT"}, p2
    assert parse_plans_verdict("# notes, no verdict\nreview_queue/BEAT-X.md") is None
    # Planted 2026-12-20: append-only multi-round plans file, last heading wins.
    p3 = parse_plans_verdict(
        "# Verdict U8-B079.6 — FAIL\n## Verdict: FAIL\n"
        "- seal `review_queue/BEAT-B079.6.md`\n"
        "## Re-review round 4 after fix round 3 — PASS (2026-12-20 ~06:55 EST)\n"
        "### Verdict: PASS\n")
    assert p3[0] == "PASS" and p3[2] == {"BEAT-B079.6"}, p3
    assert est(p3[1]) == "2026-12-20 06:55", p3  # heading date, not first/no date
    p4 = parse_plans_verdict(
        "# Verdict U8-B079.6 — PASS\n- reviewed_at: 2026-12-20 01:00 EST\n"
        "- seal `review_queue/BEAT-B079.6.md`\n"
        "## Re-review round 2 — FAIL (2026-12-20 ~02:00 EST)\n### Verdict: FAIL\n")
    assert p4[0] == "FAIL" and est(p4[1]) == "2026-12-20 02:00", p4
    assert "BEAT-B079.3.VERDICT" not in queue and "BEAT-B079.3.VERDICT-R2" not in queue, sorted(queue)
    assert queue_verdicts.get("BEAT-B079.3", (None,))[0] == "PASS", queue_verdicts  # R2 PASS over R1 FAIL
    assert "BEAT-B079.3" not in unreviewed, sorted(unreviewed)
    # Planted: layered-review result file is not unreviewed work; requests are.
    assert is_review_result("BEAT-B079.1-B079.2.LAYERED-REVIEW.md")
    assert is_review_result("BEAT-B079.3.VERDICT-R2.md")
    assert is_review_result("BEAT-B079.3.SEAM-VERDICT.md")
    assert "BEAT-B079.3.SEAM-VERDICT" not in queue, sorted(queue)
    assert "BEAT-B079.3.SEAM-VERDICT" not in unreviewed, sorted(unreviewed)
    assert not is_review_result("BEAT-B079.6.md")
    assert not is_review_result("U4-FIX-0450.md")
    assert "BEAT-B079.1-B079.2.LAYERED-REVIEW" not in queue, sorted(queue)
    assert "BEAT-B079.1-B079.2.LAYERED-REVIEW" not in unreviewed, sorted(unreviewed)
    # Planted: undated plans verdict older than a fix-round request does not cover it.
    assert not plans_verdict_covers(None, 1000, 2000)
    assert plans_verdict_covers(None, 2000, 1000)
    assert not plans_verdict_covers(1000, 9999, 2000)
    # Planted 2026-12-20: blocked/spec-note heads are not unreviewed work
    # (SCENE-U8-S3/S4, UNIT-U8, SCENE-U8-S2, SEAM-U8-U9-EXIT read as an
    # 89-min review stall); a 'blocked' mention deep in a request is not.
    assert queue_marker("# SCENE-U8-S3 — scene review request — BLOCKED-ON-BEATS\n\n**Do not review yet.**") == ("blocked", "BLOCKED-ON-BEATS")
    assert queue_marker("# UNIT-U8 — unit review request\n\n**Do not review yet.** 0/4 passed.")[0] == "blocked"
    assert queue_marker("# SEAM U8→U9 exit — spec note\n\nNot a review request yet — unlanded.")[0] == "not-a-review-request"
    assert queue_marker("# Review request SCENE-U5\n" + "\n" * 20 + "B056 still says blocked") is None
    assert queue_marker("# BEAT-B079.6 — review request\n\nJudge it.") is None
    for _j in ("SCENE-U8-S2", "SCENE-U8-S3", "SCENE-U8-S4", "UNIT-U8", "SEAM-U8-U9-EXIT"):
        if _j in queue:
            assert _j in blocked and _j not in unreviewed, (_j, sorted(unreviewed), sorted(blocked))
    # Planted: entry-carry — queue mtime (10:35) after verdict file mtime
    # (10:32) still counts reviewed, by reviewed_est/item_ready_est content.
    _t0 = _stamp_ts("2026-12-20", "10:00")
    _q = {"ENTRY": _t0 + 35 * 60, "GENUINE": _t0, "BLOCKED1": _t0 - 7200,
          "SPEC": _t0 - 7200, "NEWREQ": _t0 + 22 * 60, "FIXROUND": _t0 + 3600}
    _qi = {"ENTRY": {"marker": None, "request_ts": None, "rerequest_ts": None},
           "GENUINE": {"marker": None, "request_ts": None, "rerequest_ts": None},
           "BLOCKED1": {"marker": queue_marker("# X — BLOCKED-ON-BEATS\n\n**Do not review yet.**"),
                        "request_ts": _t0 - 7200, "rerequest_ts": None},
           "SPEC": {"marker": queue_marker("# SEAM — spec note\n\nNot a review request yet."),
                    "request_ts": None, "rerequest_ts": None},
           "NEWREQ": {"marker": None,
                      "request_ts": queue_request_ts("# UNIT-U8\n\nPrepared 2026-12-20 ~10:22 EST by x."),
                      "rerequest_ts": None},
           "FIXROUND": {"marker": None, "request_ts": _t0 - 86400,
                        "rerequest_ts": queue_rerequest_ts("FIX ROUND 2026-12-20 ~10:30 EST (verdict FAIL): fixed")}}
    _vd = {"ENTRY": ({"verdict": "PASS", "item_ready_est": "2026-12-20 10:26",
                      "reviewed_est": "2026-12-20 10:33"}, _t0 + 32 * 60),
           "NEWREQ": ({"verdict": "FAIL", "item_ready_est": "2026-12-20 04:05",
                       "reviewed_est": "2026-12-20 05:12"}, _t0 - 5 * 3600),
           "FIXROUND": ({"verdict": "FAIL", "item_ready_est": "2026-12-19 20:00",
                         "reviewed_est": "2026-12-19 21:00"}, _t0 - 13 * 3600)}
    _un, _bl = classify_queue(_q, _qi, _vd, {}, {})
    assert "ENTRY" not in _un, _un                      # touch after verdict != unreviewed
    assert _bl == {"BLOCKED1": _t0 - 7200, "SPEC": _t0 - 7200}, _bl
    assert _un["GENUINE"] == _t0, _un                   # genuine item, age from filing
    assert round(((_t0 + 3600) - _un["GENUINE"]) / 60, 1) == 60.0
    assert "NEWREQ" in _un, _un                         # filed after old verdict = new request
    assert _un["FIXROUND"] == _t0 + 30 * 60, _un        # dated fix round re-opens, age from marker
    if "SCENE-U8-S1-ENTRY-CARRY" in queue:
        assert "SCENE-U8-S1-ENTRY-CARRY" not in unreviewed, sorted(unreviewed)
    # Planted: date-only reviewed_est (BEAT-B079.4-R2) is not midnight, and
    # the latest of two verdict files for one job wins over glob order.
    assert parse_est_ts("2026-12-20", _t0 + 9 * 3600) == _t0 + 9 * 3600
    assert verdict_ts({"reviewed_est": "2026-12-20"}, _t0 + 9 * 3600) > \
        verdict_ts({"reviewed_est": "2026-12-20 05:46"}, _t0)
    if "BEAT-B079.4" in queue:
        assert "BEAT-B079.4" not in unreviewed, sorted(unreviewed)
    print("review_status selftest OK (incl. A-1624 verdict files, LAYERED-REVIEW result, "
          "undated plans verdict, blocked/spec-note heads, entry-carry touch, genuine age)")
    raise SystemExit(0)
tmp = os.path.join(R, "STATUS.json.tmp")
json.dump(st, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(R, "STATUS.json"))
print(json.dumps({k: st[k] for k in ("items_in_queue", "items_reviewed", "pass", "fail", "fallback_count", "unreviewed_count", "blocked_count", "oldest_unreviewed_min")}))
